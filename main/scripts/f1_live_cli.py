#!/usr/bin/env python3
"""CLI entrypoint for live Formula 1 public SignalR JSONL streaming (wraps pulse.stream.live_timing)."""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "main" / "backend"))

from pulse.stream.live_timing import (  # noqa: E402
    PUBLIC_STREAMS,
    TELEMETRY_STREAMS,
    _decompress_z_payload,
    stream_signalr_forever,
)


def main() -> None:
    ap = argparse.ArgumentParser(description="Live F1 SignalR timing feed as JSON lines.")
    ap.add_argument("--streams", help="Comma-separated stream names (default: free public streams)")
    ap.add_argument("--telemetry", action="store_true", help="Opt-in CarData.z / Position.z streams (F1 TV Pro)")
    ap.add_argument("--pretty", action="store_true", help="Pretty-print JSON lines")
    ap.add_argument("--out", metavar="FILE", help="Append JSON lines to FILE")
    ap.add_argument("--no-heartbeat", action="store_true", help="Suppress Heartbeat frames")
    ap.add_argument("--seconds", type=float, help="Stop automatically after N seconds")
    ap.add_argument("--protocol", choices=["auto", "core", "legacy"], default="auto")
    ap.add_argument("--host", default="livetiming.formula1.com")
    ap.add_argument("--plain", action="store_true")
    args = ap.parse_args()

    streams = [s.strip() for s in args.streams.split(",")] if args.streams else list(PUBLIC_STREAMS)
    if args.telemetry:
        streams += [s for s in TELEMETRY_STREAMS if s not in streams]

    out_fh = open(args.out, "a", encoding="utf-8") if args.out else None

    async def on_frame(kind: str, stream: str, data: object, ts: str | None) -> None:
        if stream == "Heartbeat" and args.no_heartbeat:
            return
        decoded = _decompress_z_payload(stream, data)
        rec = {
            "recv_utc": datetime.now(UTC).isoformat(timespec="milliseconds"),
            "kind": kind,
            "stream": stream,
            "ts": ts,
            "data": decoded,
        }
        line = json.dumps(rec, indent=2 if args.pretty else None)
        print(line, flush=True)
        if out_fh:
            out_fh.write(line + "\n")
            out_fh.flush()

    coro = stream_signalr_forever(
        on_frame,
        host=args.host,
        plain=args.plain,
        streams=streams,
        protocol=args.protocol,
    )
    try:
        asyncio.run(asyncio.wait_for(coro, args.seconds))
    except (KeyboardInterrupt, asyncio.TimeoutError):
        pass
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    finally:
        if out_fh:
            out_fh.close()


if __name__ == "__main__":
    main()
