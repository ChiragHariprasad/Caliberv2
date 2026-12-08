"""Content-addressed record store for LLM calls.

Key = sha256(canonical JSON of {model, messages, params, schema}). A record holds the request,
the raw response text, the parsed output, token usage, latency and when it was made. In replay /
seek / test mode the client reads only from here and never touches the network; in live mode it
reads here first, so identical inputs never spend quota twice.
"""
from __future__ import annotations

import hashlib
import json
import os
import threading
from pathlib import Path
from typing import Any


def canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def sha256(obj: Any) -> str:
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def request_key(model: str, messages: list[dict[str, Any]], params: dict[str, Any], schema: dict[str, Any] | None) -> str:
    return sha256({"model": model, "messages": messages, "params": params, "schema": schema})


class RecordStore:
    """One JSON file per record under `root` (gitignored: data/llm_records/)."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def _path(self, key: str) -> Path:
        return self.root / f"{key}.json"

    def get(self, key: str) -> dict[str, Any] | None:
        p = self._path(key)
        if not p.exists():
            return None
        return json.loads(p.read_text(encoding="utf-8"))

    def put(self, key: str, record: dict[str, Any]) -> None:
        tmp = self._path(key).with_suffix(".tmp")
        with self._lock:
            tmp.write_text(json.dumps(record, indent=2, sort_keys=True, default=str), encoding="utf-8", newline="\n")
            os.replace(tmp, self._path(key))

    def keys(self) -> list[str]:
        return sorted(p.stem for p in self.root.glob("*.json"))
