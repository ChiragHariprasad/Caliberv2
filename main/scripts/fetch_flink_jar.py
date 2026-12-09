"""Download the Flink Kafka SQL connector JAR that docker-compose.kafka.yml mounts (not committed).

Usage (repo root): python main/scripts/fetch_flink_jar.py

Source: Maven Central (free). The file is checked against a pinned SHA-256, which was cross-checked
against the SHA-1 Maven Central publishes for this artifact (8c674039fa373bc13483226f93eeecc46472e56a).
Does nothing if a file with the right checksum is already in place.
"""
from __future__ import annotations

import hashlib
import sys
import urllib.request
from pathlib import Path

NAME = "flink-sql-connector-kafka-3.1.0-1.18.jar"
URL = f"https://repo1.maven.org/maven2/org/apache/flink/flink-sql-connector-kafka/3.1.0-1.18/{NAME}"
SHA256 = "ad001ada5a43aca44341790a1e28135c808034be2e6b6b47e0394ad8d4d2bf0b"
DEST = Path(__file__).resolve().parents[1] / "docker" / "flink" / "lib" / NAME


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if DEST.exists() and _sha256(DEST) == SHA256:
        print(f"OK: {DEST} already present (sha256 verified)")
        return 0
    DEST.parent.mkdir(parents=True, exist_ok=True)
    tmp = DEST.with_suffix(".part")
    print(f"Downloading {URL}")
    req = urllib.request.Request(URL, headers={"User-Agent": "calibre-setup"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        tmp.write_bytes(resp.read())
    got = _sha256(tmp)
    if got != SHA256:
        tmp.unlink(missing_ok=True)
        print(f"FAILED: checksum mismatch ({got})", file=sys.stderr)
        return 1
    tmp.replace(DEST)
    print(f"OK: {DEST} (sha256 verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
