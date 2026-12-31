"""Cached multilingual lesson narration with provider-derived source-aligned word timing."""
from __future__ import annotations
import asyncio, hashlib, json, math, os, re, tempfile, threading, unicodedata, urllib.request, wave, io
from pathlib import Path

from .speech_plan import build_speech_plan

class VoiceEngine:
    """Generate Bengali/English audio and preserve provider word timestamps."""
    SYMBOLS={"=":" সমান ","+":" যোগ ","×":" গুণ ","÷":" ভাগ ","−":" বিয়োগ ","²":" বর্গ "}
    ENGLISH_SYMBOLS={"=":" equals ","+":" plus ","×":" times ","÷":" divided by ","−":" minus ","²":" squared "}
    PRONUNCIATION={"বিয়োগ":"বিয়োগ","বিয়োগ":"বিয়োগ"}
    def __init__(self, cache_dir="cache/audio", timeout=45):
        self.cache_dir=Path(cache_dir).expanduser()
        self.cache_dir.mkdir(parents=True,exist_ok=True)
        self.timeout=max(1,int(timeout))
        self.voices={"bengali":"bn-BD-NabanitaNeural","english":"en-US-AriaNeural"}
        self.rate,self.pitch,self.volume="+0%","+0Hz","+0%"
        self.last_error=None
        self.last_provider=None
        self.last_model=None
        self._guard=threading.Lock()
        self._key_locks={}
        self._piper_lock=threading.Lock()
        self._piper_voice=None
    @staticmethod
    def _replace_with_source_spans(text, spans, old, new):
        if not old:
            return text, spans
        output, mapped = [], []
        cursor = 0
        while cursor < len(text):
            if text.startswith(old, cursor):
                source_start = spans[cursor][0]
                source_end = spans[cursor + len(old) - 1][1]
                output.append(new)
                mapped.extend([(source_start, source_end)] * len(new))
                cursor += len(old)
            else:
                output.append(text[cursor])
                mapped.append(spans[cursor])
                cursor += 1
        return "".join(output), mapped

    def _prepare_text_with_source_spans(self, source, source_offset=0, lang="bengali"):
        clean = str(source or "")
        spans = [(source_offset + index, source_offset + index + 1) for index in range(len(clean))]
        language = str(lang or "bengali").strip().lower()
        is_bengali = any(token in language for token in ("bn", "bengali", "bangla", "বাংলা"))
        replacements = self.SYMBOLS if is_bengali else self.ENGLISH_SYMBOLS
        for old, new in replacements.items():
            clean, spans = self._replace_with_source_spans(clean, spans, old, new)
        if is_bengali:
            for old, new in self.PRONUNCIATION.items():
                clean, spans = self._replace_with_source_spans(clean, spans, old, new)
        return clean, spans

    @classmethod
    def _map_prepared_word_boundaries(cls, prepared_text, source_spans, boundaries, source_text=None):
        mapped, prepared_complete = cls._map_word_boundaries(prepared_text, boundaries)
        for item in mapped:
            start, end = item.get("source_start"), item.get("source_end")
            if (isinstance(start, int) and not isinstance(start, bool) and
                isinstance(end, int) and not isinstance(end, bool) and
                0 <= start < end <= len(source_spans)):
                item["source_start"] = source_spans[start][0]
                item["source_end"] = source_spans[end - 1][1]
            else:
                item["source_start"] = None
                item["source_end"] = None

        if source_text is None:
            return mapped, prepared_complete
        original_tokens = list(re.finditer(r"\S+", str(source_text)))
        complete = bool(original_tokens) and all(
            any(item["source_start"] == token.start() and item["source_end"] == token.end()
                for item in mapped)
            for token in original_tokens
        )
        return mapped, complete

    def prepare_text(self,text,lang="bengali"):
        clean = str(text or "").strip()
        return self._prepare_text_with_source_spans(clean, lang=lang)[0]
    def _lock_for(self,key):
        with self._guard:
            lock=self._key_locks.get(key)
            if lock is None:
                lock=threading.Lock()
                self._key_locks[key]=lock
            return lock
    def _language_voice(self,lang):
        language=str(lang or "bengali").strip().lower()
        return self.voices["bengali" if any(x in language for x in ("bn","bengali","bangla","বাংলা")) else "english"]
    def _generate(self,text,voice,destination):
        import edge_tts
        async def save():
            communicator=edge_tts.Communicate(text=text,voice=voice,rate=self.rate,pitch=self.pitch,volume=self.volume)
            await communicator.save(str(destination))
        asyncio.run(save())
    def _generate_with_alignment(self,text,voice,destination):
        """Write MP3 bytes and collect Edge-TTS WordBoundary offsets (100 ns ticks)."""
        import edge_tts
        async def stream():
            communicator=edge_tts.Communicate(text=text,voice=voice,rate=self.rate,pitch=self.pitch,
                                              volume=self.volume,boundary="WordBoundary")
            boundaries=[]
            with Path(destination).open("wb") as audio_file:
                async for chunk in communicator.stream():
                    if chunk.get("type")=="audio":
                        audio_file.write(chunk.get("data",b""))
                    elif chunk.get("type")=="WordBoundary":
                        offset,duration,word=chunk.get("offset"),chunk.get("duration"),chunk.get("text")
                        if (isinstance(offset,(int,float)) and math.isfinite(offset) and offset>=0
                            and isinstance(duration,(int,float)) and math.isfinite(duration) and duration>=0
                            and isinstance(word,str) and word.strip()):
                            boundaries.append({"text":word,"offset":int(offset),"duration":int(duration)})
            if not boundaries: raise RuntimeError("voice_provider_returned_no_word_boundaries")
            return boundaries
        return asyncio.run(stream())
    @staticmethod
    def _split_narration_chunks(text, max_chars=600):
        parts = re.findall(r"\S+\s*", str(text or ""))
        chunks = []
        current = ""
        for part in parts:
            if current and len(current) + len(part) > max_chars:
                chunks.append(current)
                current = ""
            current += part
        if current:
            chunks.append(current)
        return chunks

    def _generate_chunked_piper_with_alignment(self, text, destination):
        """Use the preferred Bengali Piper model in bounded pieces, then join one MP3 track."""
        import lameenc
        import miniaudio

        chunks = self._split_narration_chunks(
            text, max_chars=max(250, int(os.getenv("PIPER_CHUNK_CHARS", "350")))
        )
        if not chunks:
            raise RuntimeError("empty_voice_chunks")
        encoder = None
        sample_rate = None
        channels = None
        elapsed_frames = 0
        boundaries = []
        output = bytearray()

        for index, chunk in enumerate(chunks):
            chunk_path, chunk_boundaries, _ = self._generate_piper_with_alignment(chunk)
            decoded = miniaudio.decode_file(
                str(chunk_path), output_format=miniaudio.SampleFormat.SIGNED16
            )
            if encoder is None:
                sample_rate = decoded.sample_rate
                channels = decoded.nchannels
                encoder = lameenc.Encoder()
                encoder.set_bit_rate(96)
                encoder.set_in_sample_rate(sample_rate)
                encoder.set_channels(channels)
                encoder.set_quality(5)
            elif decoded.sample_rate != sample_rate or decoded.nchannels != channels:
                raise RuntimeError("voice_chunk_audio_format_mismatch")

            samples = decoded.samples
            output.extend(encoder.encode(samples.tobytes()))
            base_ticks = int(elapsed_frames * 10_000_000 / sample_rate)
            for item in chunk_boundaries:
                event = dict(item)
                event.pop("source_start", None)
                event.pop("source_end", None)
                event["offset"] = int(event["offset"]) + base_ticks
                boundaries.append(event)

            frames = len(samples) // channels
            elapsed_frames += frames
            if index < len(chunks) - 1:
                pause_frames = int(sample_rate * 0.22)
                output.extend(encoder.encode(bytes(pause_frames * channels * 2)))
                elapsed_frames += pause_frames

        if encoder is None:
            raise RuntimeError("voice_encoder_not_initialized")
        output.extend(encoder.flush())
        if not output:
            raise RuntimeError("voice_chunked_audio_empty")
        Path(destination).write_bytes(output)
        return boundaries

    def _generate_chunked_edge_with_alignment(self, text, voice, destination):
        """Synthesize short Edge-TTS chunks, join PCM once, and preserve global word times."""
        import lameenc
        import miniaudio

        chunks = self._split_narration_chunks(
            text, max_chars=max(250, int(os.getenv("EDGE_TTS_CHUNK_CHARS", "600")))
        )
        if not chunks:
            raise RuntimeError("empty_voice_chunks")
        encoder = None
        sample_rate = None
        channels = None
        elapsed_frames = 0
        boundaries = []
        output = bytearray()

        with tempfile.TemporaryDirectory(prefix="mindloom-voice-chunks-", dir=str(self.cache_dir)) as temp_dir:
            for index, chunk in enumerate(chunks):
                chunk_path = Path(temp_dir) / f"chunk-{index:03d}.mp3"
                chunk_boundaries = self._generate_with_alignment(chunk, voice, chunk_path)
                decoded = miniaudio.decode_file(
                    str(chunk_path), output_format=miniaudio.SampleFormat.SIGNED16
                )
                if encoder is None:
                    sample_rate = decoded.sample_rate
                    channels = decoded.nchannels
                    encoder = lameenc.Encoder()
                    encoder.set_bit_rate(96)
                    encoder.set_in_sample_rate(sample_rate)
                    encoder.set_channels(channels)
                    encoder.set_quality(5)
                elif decoded.sample_rate != sample_rate or decoded.nchannels != channels:
                    raise RuntimeError("voice_chunk_audio_format_mismatch")

                samples = decoded.samples
                output.extend(encoder.encode(samples.tobytes()))
                base_ticks = int(elapsed_frames * 10_000_000 / sample_rate)
                for item in chunk_boundaries:
                    event = dict(item)
                    event["offset"] = int(event["offset"]) + base_ticks
                    boundaries.append(event)

                frames = len(samples) // channels
                elapsed_frames += frames
                if index < len(chunks) - 1:
                    pause_frames = int(sample_rate * 0.18)
                    output.extend(encoder.encode(bytes(pause_frames * channels * 2)))
                    elapsed_frames += pause_frames

        if encoder is None:
            raise RuntimeError("voice_encoder_not_initialized")
        output.extend(encoder.flush())
        if not output:
            raise RuntimeError("voice_chunked_audio_empty")
        Path(destination).write_bytes(output)
        return boundaries

    @staticmethod
    def _normalise_word(value):
        normalized = unicodedata.normalize("NFKC", str(value or "")).casefold()
        return "".join(
            character for character in normalized
            if character == "_" or unicodedata.category(character)[0] in {"L", "N", "M"}
        )
    @classmethod
    def _map_word_boundaries(cls,source_text,boundaries):
        """Map provider word events to exact source spans; never invent missing spans."""
        tokens=list(re.finditer(r"\S+",source_text,flags=re.UNICODE))
        cursor=0; mapped=[]; matched=set()
        for boundary in boundaries:
            word=cls._normalise_word(boundary.get("text","")); found=None
            if word:
                for index in range(cursor,len(tokens)):
                    if cls._normalise_word(tokens[index].group())==word:
                        found=index; break
            item=dict(boundary)
            if found is None: item.update({"source_start":None,"source_end":None})
            else:
                token=tokens[found]
                item.update({"source_start":token.start(),"source_end":token.end()})
                matched.add(found); cursor=found+1
            mapped.append(item)
        return mapped,len(matched)==len(tokens) and bool(tokens)
    def _load_piper_voice(self):
        """Load the official Bangladesh Bengali Piper model, downloading it once per warm instance."""
        if self._piper_voice is not None:
            return self._piper_voice
        with self._piper_lock:
            if self._piper_voice is not None:
                return self._piper_voice
            from piper_tts import PiperVoice
            model_dir=self.cache_dir/"models"
            model_dir.mkdir(parents=True,exist_ok=True)
            model_path=model_dir/"bn_BD-google-medium.onnx"
            config_path=Path(str(model_path)+".json")
            assets=(
                (model_path,os.getenv("PIPER_MODEL_URL","https://huggingface.co/rhasspy/piper-voices/resolve/main/bn/bn_BD/google/medium/bn_BD-google-medium.onnx")),
                (config_path,os.getenv("PIPER_CONFIG_URL","https://huggingface.co/rhasspy/piper-voices/resolve/main/bn/bn_BD/google/medium/bn_BD-google-medium.onnx.json")),
            )
            for destination,url in assets:
                if destination.is_file() and destination.stat().st_size>1024:
                    continue
                temporary=destination.with_suffix(destination.suffix+".part")
                try:
                    request=urllib.request.Request(url,headers={"User-Agent":"MindLoom/1.0"})
                    with urllib.request.urlopen(request,timeout=60) as response, temporary.open("wb") as output:
                        total=0
                        while True:
                            chunk=response.read(1024*1024)
                            if not chunk:
                                break
                            total+=len(chunk)
                            if total>200*1024*1024:
                                raise RuntimeError("piper_model_download_too_large")
                            output.write(chunk)
                    if total<1024:
                        raise RuntimeError("piper_model_download_empty")
                    os.replace(temporary,destination)
                finally:
                    try: temporary.unlink(missing_ok=True)
                    except OSError: pass
            self._piper_voice=PiperVoice.load(str(model_path),include_alignments=True)
            return self._piper_voice

    @staticmethod
    def _piper_sentence_boundaries(voice,text,alignments,sample_rate,source_offset,time_offset):
        """Map Piper's phoneme sample alignments to source words without timing by character count."""
        tokens=list(re.finditer(r"\S+",text,flags=re.UNICODE))
        rows=[]; sample_cursor=0
        for item in alignments or []:
            phoneme=str(getattr(item,"phoneme","") or "")
            samples=getattr(item,"num_samples",0)
            try: samples=max(0,int(samples))
            except (TypeError,ValueError,OverflowError): samples=0
            start=sample_cursor; sample_cursor+=samples
            if phoneme and phoneme not in {"\x00","\x01","\x02"} and not phoneme.isspace():
                rows.append((phoneme,start,sample_cursor))
        cursor=0; mapped=[]
        for token in tokens:
            word=token.group().strip(".,!?;:।()[]{}\\\"'“”‘’")
            if not word:
                continue
            try:
                phonemes=[p for group in voice.phonemize(word) for p in group
                          if p and not p.isspace() and p not in {"\x00","\x01","\x02"}]
            except Exception:
                phonemes=[]
            if not phonemes:
                continue
            found=None
            for index in range(cursor,len(rows)-len(phonemes)+1):
                if [row[0] for row in rows[index:index+len(phonemes)]]==phonemes:
                    found=index
                    break
            if found is None:
                continue
            first,last=rows[found],rows[found+len(phonemes)-1]
            mapped.append({
                "text":token.group(),
                "offset":int((time_offset+first[1]/sample_rate)*10_000_000),
                "duration":int(max(0,last[2]-first[1])/sample_rate*10_000_000),
                "source_start":source_offset+token.start(),
                "source_end":source_offset+token.end(),
            })
            cursor=found+len(phonemes)
        return mapped,len(mapped)==len(tokens) and bool(tokens)

    def _generate_piper_with_alignment(self,source):
        """Synthesize Bengali with Piper and retain phoneme-derived word timestamps."""
        import lameenc
        from piper_tts import SynthesisConfig
        voice=self._load_piper_voice()
        speaker=int(os.getenv("PIPER_SPEAKER_ID","0"))
        length_scale=float(os.getenv("PIPER_LENGTH_SCALE","1.12"))
        syn_config=SynthesisConfig(
            speaker_id=speaker,length_scale=length_scale,
            noise_scale=0.667,noise_w_scale=0.333,
            normalize_audio=True,
        )
        identity="\0".join((source,"piper-bn_BD-google-medium-v1",str(speaker),str(length_scale)))
        key=hashlib.sha256(identity.encode("utf-8")).hexdigest()
        target=self.cache_dir/(key+".mp3"); meta=self.cache_dir/(key+".json")
        if target.is_file() and target.stat().st_size>0 and meta.is_file():
            try:
                stored=json.loads(meta.read_text(encoding="utf-8"))
                self.last_provider="piper"
                self.last_model="bn_BD-google-medium"
                return target,stored["boundaries"],bool(stored["complete"])
            except (OSError,ValueError,KeyError,TypeError):
                pass
        sentence_spans=list(re.finditer(r"[^.!?।]+[.!?।]*",source,flags=re.UNICODE))
        chunks=list(voice.synthesize(source,syn_config=syn_config,include_alignments=True))
        if not chunks:
            raise RuntimeError("piper_provider_returned_empty_audio")
        encoder=lameenc.Encoder()
        sample_rate=int(chunks[0].sample_rate)
        encoder.set_in_sample_rate(sample_rate)
        encoder.set_channels(1)
        encoder.set_bit_rate(96)
        encoder.set_quality(2)
        mp3_parts=[]; boundaries=[]; elapsed=0.0; complete=(len(chunks)==len(sentence_spans))
        for index,chunk in enumerate(chunks):
            pcm=chunk.audio_int16_bytes
            if not pcm:
                continue
            mp3_parts.append(encoder.encode(pcm))
            sentence=sentence_spans[index] if index<len(sentence_spans) else None
            if sentence is not None and getattr(chunk,"phoneme_alignments",None):
                local,matched=self._piper_sentence_boundaries(
                    voice,sentence.group(),chunk.phoneme_alignments,
                    sample_rate,sentence.start(),elapsed,
                )
                boundaries.extend(local)
                complete=complete and matched
            else:
                complete=False
            elapsed+=len(pcm)/(2*sample_rate)
            if index<len(chunks)-1:
                silence=bytes(int(sample_rate*0.16)*2)
                mp3_parts.append(encoder.encode(silence))
                elapsed+=0.16
        mp3_parts.append(encoder.flush())
        audio=b"".join(part for part in mp3_parts if part)
        if not audio:
            raise RuntimeError("piper_provider_returned_empty_audio")
        fd,temp_name=tempfile.mkstemp(prefix=key+".",suffix=".mp3.part",dir=str(self.cache_dir))
        temporary=Path(temp_name)
        try:
            with os.fdopen(fd,"wb") as output:
                output.write(audio)
            os.replace(temporary,target)
            meta.write_text(json.dumps({"boundaries":boundaries,"complete":complete},ensure_ascii=False),encoding="utf-8")
        finally:
            try: temporary.unlink(missing_ok=True)
            except OSError: pass
        self.last_provider="piper"
        self.last_model="bn_BD-google-medium"
        return target,boundaries,complete

    @staticmethod
    def gemini_tts_settings(lang):
        """Return bounded, environment-configurable Gemini TTS settings."""
        language = str(lang or "bengali").strip().lower()
        is_bengali = any(token in language for token in ("bn", "bengali", "bangla", "বাংলা"))
        model = os.getenv("MINDLOOM_GEMINI_TTS_MODEL", "gemini-3.8-flash-tts").strip()
        if model not in {"gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"}:
            model = "gemini-3.8-flash-tts"
        voice = os.getenv("MINDLOOM_GEMINI_TTS_VOICE", "Kore").strip()[:80] or "Kore"
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "global").strip().lower()
        if location not in {"global", "us", "eu"}:
            location = "global"
        default_style = (
            "Speak in natural Bangladeshi Bengali as a skilled, patient classroom teacher. "
            "Use a warm, clear, confident voice, measured moderately-slow pace, crisp consonants, "
            "natural sentence pauses, and gentle emphasis on important ideas. Do not sound theatrical."
            if is_bengali else
            "Speak as a skilled, patient classroom teacher. Use a warm, clear, confident voice, "
            "measured pace, crisp pronunciation, natural pauses, and gentle emphasis on important ideas."
        )
        style = os.getenv("MINDLOOM_GEMINI_TTS_STYLE", default_style).strip()[:1200] or default_style
        return model, voice, location, style

    def _generate_gemini_tts(self, text, lang):
        """Serialize same-text requests so concurrent lesson jobs do not duplicate cloud synthesis."""
        model, voice, location, style = self.gemini_tts_settings(lang)
        identity = "\0".join((text, lang, model, voice, location, style))
        key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
        with self._lock_for(key):
            return self._generate_gemini_tts_cached(text, lang)

    def _generate_gemini_tts_cached(self, text, lang):
        """Generate expressive WAV audio with Gemini 3.8 TTS; provider supplies no word timestamps."""
        project = os.getenv("GOOGLE_CLOUD_PROJECT", "").strip()
        if not project:
            raise RuntimeError("gemini_tts_google_cloud_project_missing")
        model, voice, location, style = self.gemini_tts_settings(lang)
        identity = "\0".join((text, lang, model, voice, location, style))
        key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
        target = self.cache_dir / (key + ".wav")
        if target.is_file() and target.stat().st_size >= 44:
            try:
                with wave.open(str(target), "rb") as cached:
                    if (cached.getnchannels() == 1 and cached.getsampwidth() == 2
                            and cached.getframerate() in (24000, 48000) and cached.getnframes() > 0):
                        self.last_provider = "google-gemini-tts"
                        self.last_model = model
                        self.last_error = None
                        return target, [], False
            except (wave.Error, OSError, EOFError):
                pass

        from google import genai
        client = genai.Client(enterprise=True, project=project, location=location)
        response = client.models.generate_content(
            model=model,
            contents=[{
                "role": "user",
                "parts": [{"text": text, "speech_metadata": {"style": style}}],
            }],
            config={
                "response_modalities": ["AUDIO"],
                "speech_config": {"voice_config": {"voice": voice}},
            },
        )
        candidates = getattr(response, "candidates", None) or []
        parts = getattr(getattr(candidates[0], "content", None), "parts", None) if candidates else None
        audio = next(
            (part.inline_data.data for part in (parts or [])
             if getattr(part, "inline_data", None) and getattr(part.inline_data, "data", None)),
            None,
        )
        if not isinstance(audio, bytes) or len(audio) < 44:
            raise RuntimeError("gemini_tts_returned_empty_audio")
        try:
            with wave.open(io.BytesIO(audio), "rb") as wav:
                if wav.getnchannels() != 1 or wav.getsampwidth() != 2 or wav.getframerate() not in (24000, 48000):
                    raise RuntimeError("gemini_tts_unexpected_wav_format")
                if wav.getnframes() <= 0:
                    raise RuntimeError("gemini_tts_empty_wav")
        except (wave.Error, EOFError) as exc:
            raise RuntimeError("gemini_tts_invalid_wav") from exc

        fd, temporary_name = tempfile.mkstemp(
            prefix=key + ".", suffix=".wav.part", dir=str(self.cache_dir)
        )
        temporary = Path(temporary_name)
        try:
            with os.fdopen(fd, "wb") as output:
                output.write(audio)
            os.replace(temporary, target)
        finally:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
        self.last_provider = "google-gemini-tts"
        self.last_model = model
        self.last_error = None
        return target, [], False

    def generate_voice_with_alignment(self,text:str,lang:str="bengali"):
        """Return (audio_path, mapped_word_boundaries, alignment_complete), or None."""
        raw_source = str(text or "")
        source_offset = len(raw_source) - len(raw_source.lstrip())
        source = raw_source.strip()
        clean, source_spans = self._prepare_text_with_source_spans(source, source_offset, lang)
        default_language = "bn-BD" if any(
            token in str(lang or "").strip().lower()
            for token in ("bn", "bengali", "bangla", "বাংলা")
        ) else "en"
        speech_plan = build_speech_plan(
            raw_source,
            spoken_text=clean,
            source_map=source_spans,
            default_language=default_language,
        )
        self.last_provider=None
        self.last_model=None
        if not clean: self.last_error="empty_text"; return None
        if os.getenv("MINDLOOM_VOICE_PROVIDER", "").strip().lower() == "gemini":
            try:
                return self._generate_gemini_tts(clean, lang)
            except Exception as exc:
                # Keep the existing Piper/Edge providers as a safe fallback.
                self.last_error=f"Gemini TTS {type(exc).__name__}: {str(exc)[:180]}"
        is_bengali = any(x in str(lang or "").lower() for x in ("bn","bengali","bangla","বাংলা"))
        piper_max_chars = max(200, int(os.getenv("PIPER_MAX_TEXT_CHARS", "900")))
        piper_fallback = None
        if is_bengali and len(clean) <= piper_max_chars:
            try:
                result = self._generate_piper_with_alignment(clean)
                if not result:
                    raise RuntimeError("piper_provider_returned_empty_result")
                audio_path, raw_boundaries, provider_complete = result
                mapped, mapped_complete = self._map_prepared_word_boundaries(
                    clean, speech_plan.source_map, raw_boundaries, raw_source
                )
                complete = bool(provider_complete and mapped_complete)
                if complete:
                    self.last_error = None
                    self.last_provider = "piper"
                    self.last_model = "bn_BD-google-medium"
                    return audio_path, mapped, True
                # Keep the fast local audio as a safe fallback, but try Edge TTS
                # before accepting estimated board timing for a lesson.
                piper_fallback = (audio_path, mapped, False)
                self.last_error = "piper_alignment_incomplete; trying_edge_tts_for_exact_boundaries"
            except Exception as exc:
                self.last_error = f"Piper {type(exc).__name__}: {str(exc)[:200]}"
        elif is_bengali:
            # Long lessons use chunked Edge TTS directly: the local Piper path
            # is retained for short passages only when its word alignment is complete.
            self.last_error = "piper_skipped_for_long_narration"

        voice = self._language_voice(lang)
        use_chunked_edge = len(clean) > piper_max_chars
        edge_generator = (
            self._generate_chunked_edge_with_alignment if use_chunked_edge
            else self._generate_with_alignment
        )
        generator_version = (
            "edge-tts-chunked-v2" if use_chunked_edge
            else "edge-tts-word-boundary-v2"
        )
        identity="\0".join((clean,voice,self.rate,self.pitch,self.volume,generator_version))
        key=hashlib.sha256(identity.encode("utf-8")).hexdigest()
        target=self.cache_dir/(key+".mp3"); meta_target=self.cache_dir/(key+".json")
        with self._lock_for(key):
            temporary=None; meta_temporary=None; thread=None
            try:
                raw=None
                if target.is_file() and target.stat().st_size>0 and meta_target.is_file():
                    try: raw=json.loads(meta_target.read_text(encoding="utf-8"))
                    except (OSError,ValueError,TypeError): raw=None
                if not isinstance(raw,list) or not raw:
                    fd,tmp_name=tempfile.mkstemp(prefix=key+".",suffix=".part",dir=str(self.cache_dir))
                    os.close(fd); temporary=Path(tmp_name)
                    results=[]; errors=[]; timed_out=threading.Event()
                    def worker():
                        try:
                            results.append(edge_generator(clean, voice, temporary))
                        except Exception as exc:
                            errors.append(exc)
                        finally:
                            if timed_out.is_set():
                                try: temporary.unlink(missing_ok=True)
                                except OSError: pass
                    thread=threading.Thread(target=worker,name="mindloom-edge-tts-aligned",daemon=True)
                    thread.start()
                    if use_chunked_edge:
                        configured_chunk_chars = os.getenv("EDGE_TTS_CHUNK_CHARS", "600")
                        chunk_size = max(250, int(configured_chunk_chars))
                        chunk_count = len(self._split_narration_chunks(clean, max_chars=chunk_size))
                    else:
                        chunk_count = 1
                    generation_timeout = min(300, max(self.timeout, self.timeout * min(chunk_count, 6)))
                    thread.join(generation_timeout)
                    if thread.is_alive():
                        timed_out.set()
                        if piper_fallback:
                            self.last_provider = "piper"
                            self.last_model = "bn_BD-google-medium"
                            self.last_error = "edge_tts_timeout_after_incomplete_piper_alignment"
                            return piper_fallback
                        self.last_error = "voice_generation_timeout"
                        return None
                    if errors:
                        if piper_fallback:
                            self.last_provider = "piper"
                            self.last_model = "bn_BD-google-medium"
                            self.last_error = "edge_tts_fallback_failed_after_incomplete_piper_alignment"
                            return piper_fallback
                        raise RuntimeError(f"{type(errors[0]).__name__}: {str(errors[0])[:200]}")
                    if not results or not temporary.is_file() or temporary.stat().st_size==0:
                        raise RuntimeError("voice_provider_returned_empty_audio")
                    raw=results[0]
                    fd,meta_name=tempfile.mkstemp(prefix=key+".",suffix=".json.part",dir=str(self.cache_dir))
                    meta_temporary=Path(meta_name)
                    with os.fdopen(fd,"w",encoding="utf-8") as stream_file:
                        json.dump(raw,stream_file,ensure_ascii=False)
                    os.replace(temporary,target); temporary=None
                    os.replace(meta_temporary,meta_target); meta_temporary=None
                mapped, complete = self._map_prepared_word_boundaries(
                    clean, speech_plan.source_map, raw, raw_source
                )
                self.last_provider = "edge-tts"
                self.last_model = voice
                self.last_error = None if complete else "edge_tts_alignment_incomplete"
                return target, mapped, complete
            except Exception as exc:
                if piper_fallback:
                    self.last_provider = "piper"
                    self.last_model = "bn_BD-google-medium"
                    self.last_error = f"edge_tts_fallback_failed_after_incomplete_piper_alignment: {type(exc).__name__}"
                    return piper_fallback
                self.last_error=f"{type(exc).__name__}: {str(exc)[:240]}"
                return None
            finally:
                if thread is None or not thread.is_alive():
                    for candidate in (temporary,meta_temporary):
                        if candidate is not None:
                            try: candidate.unlink(missing_ok=True)
                            except OSError: pass
    def generate_voice(self,text:str,lang:str="bengali")->Path|None:
        clean=self.prepare_text(text, lang)
        if not clean: self.last_error="empty_text"; return None
        voice=self._language_voice(lang)
        key=hashlib.sha256("\0".join((clean,voice,self.rate,self.pitch,self.volume,"edge-tts-v1")).encode("utf-8")).hexdigest()
        target=self.cache_dir/(key+".mp3")
        with self._lock_for(key):
            try:
                if target.is_file() and target.stat().st_size>0: self.last_error=None; return target
                fd,tmp_name=tempfile.mkstemp(prefix=key+".",suffix=".part",dir=str(self.cache_dir))
                os.close(fd); temporary=Path(tmp_name); errors=[]; timed_out=threading.Event()
                def worker():
                    try: self._generate(clean,voice,temporary)
                    except Exception as exc: errors.append(exc)
                    finally:
                        if timed_out.is_set():
                            try: temporary.unlink(missing_ok=True)
                            except OSError: pass
                thread=threading.Thread(target=worker,name="mindloom-edge-tts",daemon=True)
                thread.start(); thread.join(self.timeout)
                if thread.is_alive():
                    timed_out.set(); self.last_error="voice_generation_timeout"; return None
                if errors: raise RuntimeError(f"{type(errors[0]).__name__}: {str(errors[0])[:200]}")
                if not temporary.is_file() or temporary.stat().st_size==0: raise RuntimeError("voice_provider_returned_empty_audio")
                os.replace(temporary,target); self.last_error=None; return target
            except Exception as exc:
                self.last_error=f"{type(exc).__name__}: {str(exc)[:240]}"; return None
            finally:
                if "thread" not in locals() or not thread.is_alive():
                    if "temporary" in locals():
                        try: temporary.unlink(missing_ok=True)
                        except OSError: pass
