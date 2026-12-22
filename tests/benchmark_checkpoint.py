"""Safe checkpoint and provider-limit helpers for the live lesson benchmark.

Checkpoint data is evaluation output only. It is not learner history or curriculum.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path


def case_id(subject: str, round_number: int, question: str, level: str, language: str) -> str:
    identity = {
        "subject": subject,
        "round": int(round_number),
        "question": question,
        "level": level,
        "language": language,
    }
    encoded = json.dumps(identity, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def atomic_write_json(path: str | Path, payload: dict) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=destination.name + ".", suffix=".tmp", dir=str(destination.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def load_checkpoint(path: str | Path | None) -> dict:
    if not path:
        return {"checkpoint_version": 1, "cases": {}}
    source = Path(path)
    if not source.exists():
        return {"checkpoint_version": 1, "cases": {}}
    with source.open("r", encoding="utf-8") as stream:
        data = json.load(stream)
    if isinstance(data, dict) and isinstance(data.get("cases"), dict):
        return data
    # Import a previous benchmark report. Only mechanically valid cases are reusable.
    reusable = {}
    for case in data.get("cases", []) if isinstance(data, dict) else []:
        if not isinstance(case, dict):
            continue
        identifier = case.get("case_id") or case_id(
            case.get("subject", ""), case.get("round", 0), case.get("question", ""),
            case.get("level", "beginner"), case.get("language", "English")
        )
        if case.get("teaching_sequence_contract_valid") is True:
            reusable[identifier] = case
    return {"checkpoint_version": 1, "cases": reusable}


def reusable_cases(checkpoint: dict) -> dict:
    cases = checkpoint.get("cases", {}) if isinstance(checkpoint, dict) else {}
    return {
        key: value for key, value in cases.items()
        if isinstance(value, dict) and value.get("teaching_sequence_contract_valid") is True
    }


