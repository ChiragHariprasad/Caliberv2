#!/usr/bin/env python3
"""
f1_live.py - live Formula 1 timing feed, printed as JSON lines.

Source : F1's own live-timing stream (SignalR) at livetiming.formula1.com.
         Free, no API key, no login. Unofficial - not affiliated with F1.
Output : one JSON object per line on stdout. Status/log text goes to stderr,
         so you can pipe stdout anywhere (file, jq, ...).

    pip install websockets
    python f1_live.py

It connects to whatever session is live right now (practice / quali / race).
First you get a "snapshot" of the current state of every stream, then
"update" lines as things change.
"""
import argparse
import asyncio
import base64
import json
import os
import sys
import urllib.parse
import urllib.request
import zlib
from datetime import datetime, timezone

try:
    from websockets.asyncio.client import connect as ws_connect  # websockets >= 13
    HDR_KW = "additional_headers"
except ImportError:
    try:
        from websockets import connect as ws_connect  # older websockets
        HDR_KW = "extra_headers"
    except ImportError:
        sys.exit("Missing dependency. Run:  pip install websockets")

RS = "\x1e"                      # SignalR Core record separator
UA = "BestHTTP"                  # F1's server expects this User-Agent
HUB = '[{"name":"Streaming"}]'

# Streams F1 sends to everyone, no login needed.
PUBLIC_STREAMS = [
    "Heartbeat", "SessionInfo", "SessionStatus", "TrackStatus", "LapCount",
    "ExtrapolatedClock", "WeatherData", "DriverList", "TimingData",
    "TimingAppData", "TopThree", "RaceControlMessages",
]
# F1 only sends these to F1 TV Pro subscribers (opt-in via --telemetry).
TELEMETRY_STREAMS = ["CarData.z", "Position.z"]


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- negotiate --
class Endpoint:
    def __init__(self, host, plain):
        self.http = ("http" if plain else "https") + "://" + host
        self.ws = ("ws" if plain else "wss") + "://" + host


def _http(url, method="GET"):
    req = urllib.request.Request(
        url, method=method, data=b"" if method == "POST" else None,
        headers={"User-Agent": UA},
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        body = r.read().decode("utf-8-sig")
        cookies = r.headers.get_all("Set-Cookie") or []
    cookie = "; ".join(c.split(";", 1)[0] for c in cookies)
    return json.loads(body), cookie


def negotiate(ep, mode):
    """Returns (websocket_url, cookie_header)."""
    if mode == "core":
        j, cookie = _http(f"{ep.http}/signalrcore/negotiate?negotiateVersion=1", "POST")
        token = j.get("connectionToken") or j["connectionId"]
        return f"{ep.ws}/signalrcore?id={urllib.parse.quote(token)}", cookie
    q = urllib.parse.urlencode({"connectionData": HUB, "clientProtocol": "1.5"})
    j, cookie = _http(f"{ep.http}/signalr/negotiate?{q}")
    q = urllib.parse.urlencode({
        "clientProtocol": "1.5", "transport": "webSockets",
        "connectionToken": j["ConnectionToken"], "connectionData": HUB,
    })
    return f"{ep.ws}/signalr/connect?{q}", cookie


# ------------------------------------------------------------------- output --
class Output:
    def __init__(self, pretty=False, path=None, skip_heartbeat=False):
        self.pretty = pretty
        self.skip_hb = skip_heartbeat
        self.file = open(path, "a", encoding="utf-8") if path else None
        self.rx = 0      # raw frames received (used to decide protocol fallback)

    def emit(self, kind, stream, data, ts=None):
        if stream == "Heartbeat" and self.skip_hb:
            return
        if stream.endswith(".z") and isinstance(data, str):   # base64 + raw deflate
            try:
                data = json.loads(zlib.decompress(base64.b64decode(data.strip('"')), -15))
            except Exception:
                pass
        rec = {
            "recv_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "kind": kind, "stream": stream, "ts": ts, "data": data,
        }
        line = json.dumps(rec, indent=2 if self.pretty else None)
        print(line, flush=True)
        if self.file:
            self.file.write(line + "\n")
            self.file.flush()

    def snapshot(self, result):
        if isinstance(result, dict):
            for stream, data in result.items():
                self.emit("snapshot", stream, data)


# ----------------------------------------------------------------- protocol --
def handle_core(raw, out):
    for part in raw.split(RS):
        if not part.strip():
            continue
        m = json.loads(part)
        t = m.get("type")
        if t == 1 and m.get("target") == "feed":
            a = m.get("arguments", [])
            if len(a) >= 2:
                out.emit("update", a[0], a[1], a[2] if len(a) > 2 else None)
        elif t == 3 and str(m.get("invocationId")) == "1":
            if m.get("error"):
                raise RuntimeError(f"subscribe failed: {m['error']}")
            out.snapshot(m.get("result"))
        elif t == 7:
            raise ConnectionError(f"server closed the stream: {m.get('error', 'no reason')}")


def handle_legacy(raw, out):
    if not raw.strip():
        return
    m = json.loads(raw)
    if "E" in m:
        raise RuntimeError(f"server error: {m['E']}")
    if "R" in m and str(m.get("I")) == "1":
        out.snapshot(m["R"])
    for h in m.get("M", []):
        if h.get("M") == "feed":
            a = h.get("A", [])
            if len(a) >= 2:
                out.emit("update", a[0], a[1], a[2] if len(a) > 2 else None)


async def keepalive(ws, mode, sub_msg):
    ticks, n = 0, 1
    while True:
        await asyncio.sleep(15)
        ticks += 1
        if mode == "core":
            await ws.send('{"type":6}' + RS)          # SignalR ping
        if ticks % 20 == 0:                            # re-subscribe every ~5 min (idle timeout)
            n += 1
            await ws.send(sub_msg(n))


async def run_session(ep, mode, streams, out):
    url, cookie = await asyncio.to_thread(negotiate, ep, mode)
    headers = {"Accept-Encoding": "gzip,identity"}
    if cookie:
        headers["Cookie"] = cookie
    log(f"connecting ({mode} protocol)...")
    async with ws_connect(
        url, user_agent_header=UA, ping_interval=None, max_size=None,
        open_timeout=20, **{HDR_KW: headers},
    ) as ws:
        if mode == "core":
            await ws.send(json.dumps({"protocol": "json", "version": 1}) + RS)
            hs = await asyncio.wait_for(ws.recv(), 15)
            if '"error"' in hs:
                raise RuntimeError(f"handshake rejected: {hs.strip(RS)}")

        def sub_msg(n):
            if mode == "core":
                return json.dumps({"type": 1, "invocationId": str(n),
                                   "target": "Subscribe", "arguments": [streams]}) + RS
            return json.dumps({"H": "Streaming", "M": "Subscribe", "A": [streams], "I": n})

        await ws.send(sub_msg(1))
        log(f"connected, subscribed to {len(streams)} streams. Ctrl+C to stop.")
        keeper = asyncio.create_task(keepalive(ws, mode, sub_msg))
        handler = handle_core if mode == "core" else handle_legacy
        try:
            async for raw in ws:
                out.rx += 1
                handler(raw, out)
        finally:
            keeper.cancel()


async def stream_forever(args, out):
    ep = Endpoint(args.host, args.plain)
    streams = [s.strip() for s in args.streams.split(",")] if args.streams else list(PUBLIC_STREAMS)
    if args.telemetry:
        streams += [s for s in TELEMETRY_STREAMS if s not in streams]
    modes = ["core", "legacy"] if args.protocol == "auto" else [args.protocol]
    i, delay = 0, 3
    while True:
        mode = modes[i % len(modes)]
        before = out.rx
        try:
            await run_session(ep, mode, streams, out)
            log("connection closed by server")
        except (asyncio.CancelledError, KeyboardInterrupt):
            raise
        except Exception as e:
            log(f"{mode}: {type(e).__name__}: {e}")
        if out.rx > before:
            delay = 3                 # it worked for a while: keep same protocol
        else:
            i += 1                    # never got data: try the other protocol
        log(f"reconnecting in {delay}s")
        await asyncio.sleep(delay)
        delay = min(delay * 2, 30)


def main():
    ap = argparse.ArgumentParser(description="Live F1 timing feed as JSON lines.")
    ap.add_argument("--streams", help="comma-separated stream names (default: all free ones)")
    ap.add_argument("--telemetry", action="store_true",
                    help="also request CarData.z / Position.z (F1 normally only sends these to F1 TV Pro)")
    ap.add_argument("--pretty", action="store_true", help="indented JSON instead of one line each")
    ap.add_argument("--out", metavar="FILE", help="also append the JSON lines to FILE")
    ap.add_argument("--no-heartbeat", action="store_true", help="hide Heartbeat lines")
    ap.add_argument("--seconds", type=float, help="stop after N seconds")
    ap.add_argument("--protocol", choices=["auto", "core", "legacy"], default="auto")
    ap.add_argument("--host", default="livetiming.formula1.com", help=argparse.SUPPRESS)
    ap.add_argument("--plain", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()

    out = Output(args.pretty, args.out, args.no_heartbeat)
    try:
        asyncio.run(asyncio.wait_for(stream_forever(args, out), args.seconds))
    except (KeyboardInterrupt, asyncio.TimeoutError):
        pass
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


if __name__ == "__main__":
    main()
