"""Run each TTS provider independently on identical, human-reviewed MindLoom narration.

This benchmark runner deliberately bypasses VoiceEngine's production fallback chain.
It never changes text per provider. Each provider receives the same sequence of
source-preserving chunks; provider failures are recorded as unavailable/error and
are never silently replaced by another synthesizer.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.metadata
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.engines.voice_engine import VoiceEngine
from benchmarks.voice.validate_corpus import validate_record

PROVIDERS = ("piper", "edge_tts", "gemini", "eleven_v4")
MAX_CHUNK_CHARS = 1800


def split_preserving_text(text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[dict]:
    """Split only at whitespace; concatenating chunks must reproduce source exactly."""
    parts = re.findall(r"\S+\s*", text, flags=re.UNICODE)
    chunks: list[dict] = []
    current = ""
    offset = 0
    for part in parts:
        if current and len(current) + len(part) > max_chars:
            chunks.append({"text": current, "source_start": offset, "source_end": offset + len(current)})
            offset += len(current)
            current = ""
        current += part
    if current:
        chunks.append({"text": current, "source_start": offset, "source_end": offset + len(current)})
    if "".join(item["text"] for item in chunks) != text:
        raise ValueError("chunking changed the original narration")
    if any(len(item["text"]) > max_chars for item in chunks):
        raise ValueError("a single unbroken token exceeds the provider-safe chunk size")
    return chunks


def load_reviewed_records(path: Path, allow_pending_smoke: bool = False) -> list[dict]:
    records: list[dict] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        record = json.loads(line)
        errors = validate_record(record, line_number)
        if errors:
            raise ValueError("; ".join(errors))
        status = record["review"]["status"]
        if status != "reviewed" and not (allow_pending_smoke and status == "pending"):
            raise ValueError(f"line {line_number}: record {record['id']} is not human-reviewed")
        records.append(record)
    if not records:
        raise ValueError("reviewed corpus is empty")
    return records


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _duration_seconds(path: Path) -> float | None:
    try:
        with wave.open(str(path), "rb") as wav:
            return wav.getnframes() / float(wav.getframerate())
    except (wave.Error, OSError, EOFError, ZeroDivisionError):
        ffprobe = shutil.which("ffprobe")
        if not ffprobe:
            return None
        try:
            result = subprocess.run(
                [ffprobe, "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
                check=True, capture_output=True, text=True, timeout=10,
            )
            duration = float(result.stdout.strip())
            return duration if duration > 0 else None
        except (OSError, subprocess.SubprocessError, ValueError):
            return None


def _eleven_v4(engine: VoiceEngine, text: str, destination: Path) -> dict:
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    voice_id = os.getenv("ELEVENLABS_VOICE_ID", "").strip()
    if not api_key or not voice_id:
        raise LookupError("missing_ELEVENLABS_API_KEY_or_ELEVENLABS_VOICE_ID")
    payload = {
        "inputs": [{"text": text, "voice_id": voice_id}],
        "model_id": "eleven_v4",
    }
    url = "https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?" + urlencode(
        {"output_format": "mp3_44100_128"}
    )
    request = Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "xi-api-key": api_key},
        method="POST",
    )
    try:
        with urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise RuntimeError(f"elevenlabs_http_{exc.code}") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"elevenlabs_transport_{type(exc).__name__}") from exc
    encoded = result.get("audio_base64") if isinstance(result, dict) else None
    if not isinstance(encoded, str) or not encoded:
        raise RuntimeError("elevenlabs_missing_audio")
    try:
        audio = base64.b64decode(encoded, validate=True)
    except (ValueError, base64.binascii.Error) as exc:
        raise RuntimeError("elevenlabs_invalid_audio_base64") from exc
    if len(audio) < 128:
        raise RuntimeError("elevenlabs_audio_too_small")
    destination.write_bytes(audio)
    alignment = result.get("alignment") if isinstance(result, dict) else None
    character_count = len(alignment.get("characters", [])) if isinstance(alignment, dict) else 0
    return {
        "model": "eleven_v4",
        "endpoint": "https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps",
        "client_version": "urllib-stdlib",
        "output_format": "mp3_44100_128",
        "voice_id": voice_id,
        "alignment_type": "character" if character_count else "none",
        "alignment_character_count": character_count,
        "alignment": alignment if isinstance(alignment, dict) else None,
    }


def synthesize_chunk(provider: str, engine: VoiceEngine, text: str, destination: Path) -> dict:
    if provider == "piper":
        audio_path, boundaries, complete = engine._generate_piper_with_alignment(text)
        shutil.copyfile(audio_path, destination)
        model_path = engine.cache_dir / "models" / "bn_BD-google-medium.onnx"
        model_digest = sha256_file(model_path)
        return {
            "model": "bn_BD-google-medium",
            "model_sha256": model_digest,
            "client_version": importlib.metadata.version("piper-tts"),
            "voice": os.getenv("PIPER_SPEAKER_ID", "0"),
            "length_scale": os.getenv("PIPER_LENGTH_SCALE", "1.12"),
            "alignment_type": "phoneme-derived-word",
            "alignment_complete": bool(complete),
            "boundaries": boundaries,
        }
    if provider == "edge_tts":
        voice = os.getenv("MINDLOOM_BENCHMARK_EDGE_VOICE", "bn-BD-NabanitaNeural")
        boundaries = engine._generate_with_alignment(text, voice, destination)
        if not destination.is_file() or destination.stat().st_size < 128:
            raise RuntimeError("edge_tts_missing_audio")
        return {
            "model": "edge-tts",
            "client_version": importlib.metadata.version("edge-tts"),
            "voice": voice,
            "rate": engine.rate,
            "pitch": engine.pitch,
            "volume": engine.volume,
            "alignment_type": "word-boundary",
            "alignment_complete": bool(boundaries),
            "boundaries": boundaries,
        }
    if provider == "gemini":
        if not os.getenv("GOOGLE_CLOUD_PROJECT", "").strip():
            raise LookupError("missing_GOOGLE_CLOUD_PROJECT")
        try:
            import google.auth
            google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
        except Exception as exc:
            raise LookupError("missing_google_application_default_credentials") from exc
        audio_path, boundaries, complete = engine._generate_gemini_tts(text, "bn-BD")
        shutil.copyfile(audio_path, destination)
        model, voice, location, style = engine.gemini_tts_settings("bn-BD")
        return {
            "model": model,
            "client_version": importlib.metadata.version("google-genai"),
            "voice": voice,
            "location": location,
            "style_sha256": hashlib.sha256(style.encode("utf-8")).hexdigest(),
            "alignment_type": "none",
            "alignment_complete": False,
            "boundaries": boundaries,
        }
    if provider == "eleven_v4":
        return _eleven_v4(engine, text, destination)
    raise ValueError(f"unsupported provider: {provider}")


def run_provider(provider: str, records: list[dict], output_dir: Path) -> dict:
    provider_dir = output_dir / provider
    provider_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = Path(tempfile.gettempdir()) / "mindloom-voice-benchmark-cache" / provider
    shutil.rmtree(cache_dir, ignore_errors=True)
    engine = VoiceEngine(cache_dir=cache_dir)
    started = time.monotonic()
    result = {
        "provider": provider,
        "status": "success",
        "started_at": datetime.now(timezone.utc).isoformat(),
        "samples": [],
    }
    try:
        for record in records:
            text = record["spoken_text"]
            chunks = split_preserving_text(text)
            sample_dir = provider_dir / record["id"]
            sample_dir.mkdir(parents=True, exist_ok=True)
            chunk_results = []
            for index, chunk in enumerate(chunks, 1):
                extension = "wav" if provider == "gemini" else "mp3"
                audio_path = sample_dir / f"chunk-{index:03d}.{extension}"
                chunk_started_at = datetime.now(timezone.utc).isoformat()
                chunk_started = time.monotonic()
                metadata = synthesize_chunk(provider, engine, chunk["text"], audio_path)
                if not audio_path.is_file() or audio_path.stat().st_size < 128:
                    raise RuntimeError("provider_returned_empty_audio")
                latency = round(time.monotonic() - chunk_started, 3)
                duration = _duration_seconds(audio_path)
                chunk_results.append({
                    "chunk_index": index,
                    "request_started_at": chunk_started_at,
                    "source_start": chunk["source_start"],
                    "source_end": chunk["source_end"],
                    "text_sha256": hashlib.sha256(chunk["text"].encode("utf-8")).hexdigest(),
                    "audio_file": str(audio_path.relative_to(output_dir)),
                    "audio_sha256": sha256_file(audio_path),
                    "audio_bytes": audio_path.stat().st_size,
                    "duration_seconds": duration,
                    "latency_seconds": latency,
                    "real_time_factor": round(latency / duration, 3) if duration else None,
                    **metadata,
                })
            result["samples"].append({
                "corpus_id": record["id"],
                "review_status": record["review"]["status"],
                "lesson_sha256": record["provenance"]["lesson_sha256"],
                "source_text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "source_chars": len(text),
                "chunks": chunk_results,
            })
        result["elapsed_seconds"] = round(time.monotonic() - started, 3)
    except LookupError as exc:
        result["status"] = "unavailable"
        result["reason"] = str(exc)
        result["elapsed_seconds"] = round(time.monotonic() - started, 3)
    except Exception as exc:
        result["status"] = "error"
        result["reason"] = f"{type(exc).__name__}: {str(exc)[:180]}"
        result["elapsed_seconds"] = round(time.monotonic() - started, 3)
    finally:
        result["finished_at"] = datetime.now(timezone.utc).isoformat()
        shutil.rmtree(cache_dir, ignore_errors=True)
    if result["status"] != "success":
        # Remove partial files so an unavailable provider cannot be mistaken for a complete result.
        shutil.rmtree(provider_dir, ignore_errors=True)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, required=True, help="Human-reviewed MindLoom-generated JSONL corpus")
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/voice-benchmark/provider-runs"))
    parser.add_argument("--providers", nargs="+", choices=PROVIDERS, default=list(PROVIDERS))
    parser.add_argument("--allow-pending-for-smoke-test", action="store_true",
                        help="Allow pending records for audio smoke tests only; manifest will forbid treating them as scored benchmark results.")
    args = parser.parse_args()
    records = load_reviewed_records(args.corpus, allow_pending_smoke=args.allow_pending_for_smoke_test)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "benchmark": "MindLoom Bengali-English TTS matched-text comparison",
        "corpus_sha256": hashlib.sha256(args.corpus.read_bytes()).hexdigest(),
        "corpus_records": len(records),
        "review_gate": (
            "unreviewed_smoke_only_not_for_scoring"
            if any(record["review"]["status"] != "reviewed" for record in records)
            else "human_reviewed"
        ),
        "text_policy": "identical source narration, whitespace-preserving 1800-character chunks; no provider-specific rewriting",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "providers": [],
    }
    for provider in args.providers:
        result = run_provider(provider, records, args.output_dir)
        manifest["providers"].append(result)
        print(f"{provider}: {result['status']} ({result.get('reason', 'completed')})")
    _write_json(args.output_dir / "manifest.json", manifest)
    print(f"manifest={args.output_dir / 'manifest.json'}")
    return 0 if any(item["status"] == "success" for item in manifest["providers"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
