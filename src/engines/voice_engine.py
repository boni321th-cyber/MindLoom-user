"""Cached Edge-TTS narration with real word-boundary metadata."""
from __future__ import annotations
import asyncio, hashlib, json, math, os, re, tempfile, threading, unicodedata
from pathlib import Path

class VoiceEngine:
    """Generate Bengali/English audio and preserve provider word timestamps."""
    SYMBOLS={"=":" সমান ","+":" যোগ ","×":" গুণ ","÷":" ভাগ ","−":" বিয়োগ ","²":" বর্গ "}
    PRONUNCIATION={"বিয়োগ":"বিয়োগ","বিয়োগ":"বিয়োগ"}
    def __init__(self, cache_dir="cache/audio", timeout=45):
        self.cache_dir=Path(cache_dir).expanduser()
        self.cache_dir.mkdir(parents=True,exist_ok=True)
        self.timeout=max(1,int(timeout))
        self.voices={"bengali":"bn-BD-NabanitaNeural","english":"en-US-AriaNeural"}
        self.rate,self.pitch,self.volume="+0%","+0Hz","+0%"
        self.last_error=None
        self.last_error_code=None
        self.last_voice=None
        self._guard=threading.Lock()
        self._key_locks={}
    def prepare_text(self,text):
        clean=str(text or "").strip()
        for symbol,spoken in self.SYMBOLS.items(): clean=clean.replace(symbol,spoken)
        for old,new in self.PRONUNCIATION.items(): clean=clean.replace(old,new)
        return clean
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
    @staticmethod
    def _is_voice_not_found(error):
        message=str(error).lower()
        return "voice not found" in message or "unknown voice" in message or "voice id not found" in message
    @staticmethod
    def _error_code(error):
        message=str(error).lower()
        if VoiceEngine._is_voice_not_found(error): return "voice_not_found"
        if "timeout" in message or "timed out" in message: return "voice_generation_timeout"
        if "edge_tts" in message or "no module named" in message: return "voice_dependency_unavailable"
        if "wordboundary" in message or "word boundary" in message: return "voice_alignment_unavailable"
        return "voice_provider_unavailable"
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
    def _normalise_word(value):
        value=unicodedata.normalize("NFKC",str(value or "")).casefold()
        return re.sub(r"[^\w]+","",value,flags=re.UNICODE)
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
    def generate_voice_with_alignment(self,text:str,lang:str="bengali"):
        """Return (audio_path, mapped_word_boundaries, alignment_complete), or None."""
        source=str(text or "").strip(); clean=self.prepare_text(source)
        if not clean: self.last_error="empty_text"; self.last_error_code="empty_text"; return None
        voice=self._language_voice(lang)
        voice_candidates=[voice]
        if voice == "bn-BD-NabanitaNeural":
            voice_candidates.append("bn-BD-PradeepNeural")
        identity="\\0".join((clean,*voice_candidates,self.rate,self.pitch,self.volume,"edge-tts-word-boundary-v2"))
        key=hashlib.sha256(identity.encode("utf-8")).hexdigest()
        target=self.cache_dir/(key+".mp3"); meta_target=self.cache_dir/(key+".json")
        with self._lock_for(key):
            temporary=None; meta_temporary=None; thread=None
            try:
                raw=None
                actual_voice=voice
                if target.is_file() and target.stat().st_size>0 and meta_target.is_file():
                    try:
                        cached=json.loads(meta_target.read_text(encoding="utf-8"))
                        if isinstance(cached,dict) and isinstance(cached.get("boundaries"),list):
                            raw=cached["boundaries"]
                            actual_voice=cached.get("voice") or voice
                        elif isinstance(cached,list):
                            raw=cached
                    except (OSError,ValueError,TypeError): raw=None
                if not isinstance(raw,list) or not raw:
                    fd,tmp_name=tempfile.mkstemp(prefix=key+".",suffix=".part",dir=str(self.cache_dir))
                    os.close(fd); temporary=Path(tmp_name)
                    results=[]; errors=[]; used_voices=[]; timed_out=threading.Event()
                    def worker():
                        try:
                            for candidate in voice_candidates:
                                try:
                                    results.append(self._generate_with_alignment(clean,candidate,temporary))
                                    used_voices.append(candidate)
                                    return
                                except Exception as exc:
                                    if self._is_voice_not_found(exc) and candidate != voice_candidates[-1]:
                                        continue
                                    errors.append(exc)
                                    return
                        finally:
                            if timed_out.is_set():
                                try: temporary.unlink(missing_ok=True)
                                except OSError: pass
                    thread=threading.Thread(target=worker,name="mindloom-edge-tts-aligned",daemon=True)
                    thread.start(); thread.join(self.timeout)
                    if thread.is_alive():
                        timed_out.set(); self.last_error="voice_generation_timeout"; self.last_error_code="voice_generation_timeout"; return None
                    if errors: raise RuntimeError(f"{type(errors[0]).__name__}: {str(errors[0])[:200]}")
                    if not results or not temporary.is_file() or temporary.stat().st_size==0:
                        raise RuntimeError("voice_provider_returned_empty_audio")
                    raw=results[0]
                    actual_voice=used_voices[0] if used_voices else voice
                    fd,meta_name=tempfile.mkstemp(prefix=key+".",suffix=".json.part",dir=str(self.cache_dir))
                    meta_temporary=Path(meta_name)
                    with os.fdopen(fd,"w",encoding="utf-8") as stream_file:
                        json.dump({"voice":actual_voice,"boundaries":raw},stream_file,ensure_ascii=False)
                    os.replace(temporary,target); temporary=None
                    os.replace(meta_temporary,meta_target); meta_temporary=None
                mapped,complete=self._map_word_boundaries(source,raw)
                self.last_error=None
                self.last_error_code=None
                self.last_voice=actual_voice
                return target,mapped,complete
            except Exception as exc:
                self.last_error=f"{type(exc).__name__}: {str(exc)[:240]}"
                self.last_error_code=self._error_code(exc)
                return None
            finally:
                if thread is None or not thread.is_alive():
                    for candidate in (temporary,meta_temporary):
                        if candidate is not None:
                            try: candidate.unlink(missing_ok=True)
                            except OSError: pass
    def generate_voice(self,text:str,lang:str="bengali")->Path|None:
        clean=self.prepare_text(text)
        if not clean: self.last_error="empty_text"; return None
        voice=self._language_voice(lang)
        key=hashlib.sha256("\\0".join((clean,voice,self.rate,self.pitch,self.volume,"edge-tts-v1")).encode("utf-8")).hexdigest()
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
