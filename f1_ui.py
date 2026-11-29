#!/usr/bin/env python3
"""
f1_ui.py - tiny local web dashboard for the live F1 feed.

Put this file in the SAME folder as f1_live.py, then:

    python f1_ui.py

It opens http://127.0.0.1:8000 in your browser. No extra dependencies beyond
f1_live.py's (websockets). It keeps a merged, always-current copy of every F1
stream and pushes changes to the page, so the page shows the full live state
instead of raw deltas. Ctrl+C to stop.
"""
import argparse
import asyncio
import base64
import json
import queue
import sys
import threading
import time
import webbrowser
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

try:
    import f1_live
except ImportError:
    sys.exit("f1_ui.py needs f1_live.py in the same folder.")


# ------------------------------------------------------------- state merge --
def merge(dst, patch):
    """Apply an F1 delta to the current state.
    F1 sends lists as {"0": {...}, "3": {...}} (index -> partial item)."""
    if not isinstance(patch, dict):
        return patch
    if isinstance(dst, list):
        for k, v in patch.items():
            if not str(k).isdigit():
                continue
            i = int(k)
            while len(dst) <= i:
                dst.append({})
            dst[i] = merge(dst[i], v)
        return dst
    if not isinstance(dst, dict):
        dst = {}
    for k, v in patch.items():
        if k == "_deleted":
            continue
        dst[k] = merge(dst.get(k), v) if isinstance(v, dict) else v
    return dst


class Hub:
    def __init__(self):
        self.lock = threading.Lock()
        self.state = {}
        self.dirty = set()
        self.clients = set()
        self.last = 0.0
        self.out = None

    def apply(self, kind, stream, data):
        with self.lock:
            if kind == "snapshot":
                self.state[stream] = data
            else:
                self.state[stream] = merge(self.state.get(stream), data)
            self.dirty.add(stream)
            self.last = time.time()

    def _meta(self):
        return {"age": (time.time() - self.last) if self.last else None,
                "rx": self.out.rx if self.out else 0}

    def add_client(self):
        q = queue.Queue(maxsize=200)
        with self.lock:
            q.put(json.dumps({**self.state, "_meta": self._meta()}))
            self.clients.add(q)
        return q

    def remove_client(self, q):
        with self.lock:
            self.clients.discard(q)

    def flush(self, force_meta):
        with self.lock:
            if not self.dirty and not force_meta:
                return
            payload = {s: self.state[s] for s in self.dirty}
            payload["_meta"] = self._meta()
            self.dirty.clear()
            msg = json.dumps(payload)
            for q in list(self.clients):
                try:
                    q.put_nowait(msg)
                except queue.Full:
                    self.clients.discard(q)


class UIOutput(f1_live.Output):
    """Same interface as f1_live.Output, but feeds the Hub instead of stdout."""

    def __init__(self, hub):
        super().__init__()
        self.hub = hub

    def emit(self, kind, stream, data, ts=None):
        if stream.endswith(".z") and isinstance(data, str):
            try:
                data = json.loads(zlib.decompress(base64.b64decode(data.strip('"')), -15))
            except Exception:
                pass
        self.hub.apply(kind, stream, data)


async def broadcaster(hub):
    n = 0
    while True:
        await asyncio.sleep(0.25)
        n += 1
        hub.flush(force_meta=(n % 4 == 0))


# --------------------------------------------------------------------- http --
class Handler(BaseHTTPRequestHandler):
    hub = None

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/":
            body = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif path == "/events":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            q = self.hub.add_client()
            try:
                while True:
                    try:
                        msg = q.get(timeout=15)
                        self.wfile.write(f"data: {msg}\n\n".encode("utf-8"))
                    except queue.Empty:
                        self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
            except OSError:
                pass
            finally:
                self.hub.remove_client(q)
        else:
            self.send_error(404)


# ---------------------------------------------------------------------- page --
PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>F1 Live</title>
<style>
:root{--bg:#0e1013;--fg:#d8dce2;--dim:#7d8590;--line:#222831;--hov:#161b22;--g:#2ecc71;--y:#f5c518;--p:#b86bff;--r:#ff5252;--b:#4da3ff}
@media (prefers-color-scheme:light){:root{--bg:#f6f7f9;--fg:#1b1f24;--dim:#6b7280;--line:#dde1e6;--hov:#eceff3;--g:#139a4b;--y:#b58900;--p:#8a3ffc;--r:#d62828;--b:#1f6fd1}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:13px/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
header{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:9px 14px;display:flex;flex-wrap:wrap;gap:4px 18px;align-items:center}
header b#title{font-size:15px}
.dim{color:var(--dim)} .g{color:var(--g)} .y{color:var(--y)} .r{color:var(--r)} .b{color:var(--b)} .pu{color:var(--p)}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--dim);margin-right:6px}
.dot.g{background:var(--g)} .dot.y{background:var(--y)} .dot.r{background:var(--r)}
.pill{border:1px solid var(--line);border-radius:10px;padding:0 8px}
.pill.g{border-color:var(--g)} .pill.y{border-color:var(--y)} .pill.r{border-color:var(--r)}
main{padding:10px 14px 40px}
.wrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;white-space:nowrap}
th{color:var(--dim);font-weight:400;text-align:left;padding:4px 8px;border-bottom:1px solid var(--line)}
td{padding:3px 8px;border-bottom:1px solid var(--line)}
tr:hover td{background:var(--hov)}
.num{text-align:right;font-variant-numeric:tabular-nums} th.num{text-align:right}
td.drv{border-left:3px solid #777}
.sg{display:inline-flex;gap:1px;margin-right:6px}
.sg i{display:block;width:5px;height:9px;border-radius:1px}
.ty{font-weight:700;margin-right:5px} .ty small{font-weight:400;color:var(--dim);margin-left:1px}
h3{margin:22px 0 6px;font-size:12px;font-weight:400;color:var(--dim);text-transform:uppercase;letter-spacing:.08em}
.rcm{padding:2px 0;border-bottom:1px solid var(--line)}
details{margin:2px 0} summary{cursor:pointer;color:var(--dim)} summary:hover{color:var(--fg)}
pre{margin:4px 0 8px;padding:8px;background:var(--hov);overflow:auto;max-height:340px;font-size:11px}
</style></head><body>
<header>
  <span><span id="dot" class="dot"></span><b id="title">F1 Live</b></span>
  <span id="circ" class="dim"></span>
  <span id="pSess" class="pill dim"></span>
  <span id="pTrack" class="pill dim"></span>
  <span id="lap"></span>
  <span id="clock"></span>
  <span id="wx" class="dim"></span>
  <span id="conn" class="dim"></span>
</header>
<main>
  <div class="wrap"><table>
    <thead><tr>
      <th class="num">Pos</th><th>Driver</th><th class="num">Gap</th><th class="num">Int</th>
      <th class="num">Last</th><th class="num">Best</th>
      <th class="num">S1</th><th class="num">S2</th><th class="num">S3</th><th>Mini</th>
      <th>Tyres</th><th class="num">Pits</th><th class="num">Laps</th><th>Speeds</th><th></th>
    </tr></thead>
    <tbody id="tb"></tbody>
  </table></div>
  <h3>Race control</h3><div id="rc"></div>
  <h3>All streams (raw, live)</h3><div id="raw"></div>
</main>
<script>
const S={};let meta=null,off=false,dirty=true;
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const seq=x=>{if(!x)return[];if(Array.isArray(x))return x;const a=[];for(const k of Object.keys(x)){const i=Number(k);if(Number.isInteger(i)&&i>=0)a[i]=x[k]}return Array.from({length:a.length},(_,i)=>a[i])};
const secs=t=>{if(!t)return 1e9;const p=String(t).split(':').map(Number);const v=p.length>1?p[0]*60+p[1]:p[0];return isNaN(v)?1e9:v};
const utc=s=>{if(!s)return null;const d=new Date(/Z|[+-]\d\d:?\d\d$/.test(s)?s:s+'Z');return isNaN(d)?null:d};
const TY={SOFT:['S','#ff4d4d'],MEDIUM:['M','#f5c518'],HARD:['H','#cfd3d8'],INTERMEDIATE:['I','#2ecc71'],WET:['W','#4da3ff']};
const SEG={2048:'#f5c518',2049:'#2ecc71',2051:'#b86bff',2064:'#4da3ff'};
const TRACK={1:['CLEAR','g'],2:['YELLOW','y'],4:['SAFETY CAR','y'],5:['RED FLAG','r'],6:['VSC','y'],7:['VSC ENDING','y']};

const es=new EventSource('/events');
es.onopen=()=>{off=false};
es.onerror=()=>{off=true};
es.onmessage=e=>{const m=JSON.parse(e.data);if(m._meta){meta=m._meta;meta.at=Date.now()}delete m._meta;Object.assign(S,m);dirty=true};

function header(){
  const si=S.SessionInfo||{},m=si.Meeting||{};
  $('title').textContent=[m.Name||m.OfficialName,si.Name].filter(Boolean).join(' · ')||'Waiting for session…';
  $('circ').textContent=[(m.Circuit||{}).ShortName,(m.Country||{}).Name].filter(Boolean).join(', ');
  const ss=(S.SessionStatus||{}).Status;
  const p=$('pSess');p.textContent=ss||'—';p.className='pill '+(ss==='Started'?'g':ss==='Finished'||ss==='Finalised'||ss==='Ends'?'y':'dim');
  const t=(S.TrackStatus||{}).Status,tr=TRACK[t]||[(S.TrackStatus||{}).Message||'—','dim'];
  const pt=$('pTrack');pt.textContent=tr[0];pt.className='pill '+tr[1];
  const lc=S.LapCount||{};
  $('lap').textContent=lc.CurrentLap!=null?'Lap '+lc.CurrentLap+(lc.TotalLaps?' / '+lc.TotalLaps:''):'';
  const w=S.WeatherData||{};
  $('wx').textContent=w.AirTemp!=null?`Air ${w.AirTemp}° · Track ${w.TrackTemp}° · Hum ${w.Humidity}% · Wind ${w.WindSpeed} m/s · ${w.Rainfall==='1'||w.Rainfall===1?'RAIN':'dry'}`:'';
}
function clock(){
  const c=S.ExtrapolatedClock;if(!c||!c.Remaining){$('clock').textContent='';return}
  const p=c.Remaining.split(':').map(Number);let s=p[0]*3600+p[1]*60+(p[2]||0);
  const u=utc(c.Utc);if(c.Extrapolating&&u)s-=Math.max(0,(Date.now()-u)/1000);
  s=Math.max(0,Math.round(s));
  const f=n=>String(n).padStart(2,'0');
  $('clock').textContent=`${f(Math.floor(s/3600))}:${f(Math.floor(s%3600/60))}:${f(s%60)} left`;
}
function conn(){
  const d=$('dot'),c=$('conn');
  if(off||!meta){d.className='dot r';c.textContent=off?'page lost the local server':'connecting…';return}
  const age=meta.age==null?null:meta.age+(Date.now()-meta.at)/1000;
  if(age==null){d.className='dot y';c.textContent='waiting for F1 data…'}
  else if(age<20){d.className='dot g';c.textContent='live · '+meta.rx+' frames'}
  else{d.className='dot y';c.textContent='no data for '+Math.round(age)+'s'}
}
function rows(){
  const T=(S.TimingData||{}).Lines||{},D=S.DriverList||{},A=(S.TimingAppData||{}).Lines||{};
  return Object.keys(T).filter(n=>T[n]&&typeof T[n]==='object').map(n=>({n,L:T[n],d:D[n]||{},a:A[n]||{}}))
    .sort((x,y)=>(parseInt(x.L.Position)||99)-(parseInt(y.L.Position)||99)||(x.L.Line||0)-(y.L.Line||0));
}
function row(r,best){
  const {n,L,d,a}=r,sc=L.Sectors||{};
  const st=seq(a.Stints);
  const tyres=st.map((s,i)=>{s=s||{};const t=TY[s.Compound]||['?','#888'];
    return `<span class="ty" style="color:${t[1]}" title="${esc(s.Compound)}">${t[0]}${i===st.length-1&&s.TotalLaps!=null?'<small>'+s.TotalLaps+'</small>':''}</span>`}).join('');
  const sec=[0,1,2].map(i=>{const s=sc[i];return `<td class="num ${s?(s.OverallFastest?'pu':s.PersonalFastest?'g':''):''}">${esc(s&&s.Value)}</td>`}).join('');
  const mini=[0,1,2].map(i=>'<span class="sg">'+seq(sc[i]&&sc[i].Segments).map(g=>`<i style="background:${SEG[g&&g.Status]||'#2a2f36'}"></i>`).join('')+'</span>').join('');
  const ll=L.LastLapTime||{},bl=L.BestLapTime||{},iv=L.IntervalToPositionAhead||{},sp=L.Speeds||{};
  const spd=['I1','I2','FL','ST'].map(k=>sp[k]&&sp[k].Value?k+' '+sp[k].Value:'').filter(Boolean).join(' · ');
  const flags=[L.Retired?'<b class="r">OUT</b>':'',L.InPit?'<b class="b">PIT</b>':'',L.PitOut?'<b class="b">PIT OUT</b>':'',L.Stopped?'<b class="r">STOP</b>':''].filter(Boolean).join(' ');
  const pits=L.NumberOfPitStops!=null?L.NumberOfPitStops:Math.max(0,st.length-1);
  return `<tr><td class="num">${esc(L.Position)}</td>
  <td class="drv" style="border-left-color:#${esc(d.TeamColour||'777')}" title="${esc(d.FullName)} · ${esc(d.TeamName)}"><b>${esc(d.Tla||n)}</b> <span class="dim">${esc(n)}</span></td>
  <td class="num">${esc(L.GapToLeader||L.TimeDiffToFastest)}</td><td class="num ${iv.Catching?'y':''}">${esc(iv.Value||L.TimeDiffToPositionAhead)}</td>
  <td class="num ${ll.OverallFastest?'pu':ll.PersonalFastest?'g':''}">${esc(ll.Value)}</td>
  <td class="num ${bl.Value&&secs(bl.Value)===best?'pu':''}">${esc(bl.Value)}</td>
  ${sec}<td>${mini}</td><td>${tyres}</td><td class="num">${pits}</td><td class="num">${esc(L.NumberOfLaps)}</td>
  <td class="dim">${esc(spd)}</td><td>${flags}</td></tr>`;
}
function rc(){
  const m=seq((S.RaceControlMessages||{}).Messages).filter(Boolean).slice(-15).reverse();
  $('rc').innerHTML=m.map(x=>{
    const t=utc(x.Utc),f=(x.Flag||'').toUpperCase(),cls=/RED/.test(f)?'r':/YELLOW/.test(f)?'y':/GREEN|CLEAR/.test(f)?'g':'';
    return `<div class="rcm"><span class="dim">${t?t.toLocaleTimeString([],{hour12:false}):''}${x.Lap!=null?' L'+x.Lap:''}</span> <b class="${cls}">${esc(x.Flag||x.Category)}</b> ${esc(x.Message)}</div>`}).join('')||'<div class="dim">No messages yet</div>';
}
function raw(){
  const box=$('raw');
  for(const k of Object.keys(S).sort()){
    let d=box.querySelector(`details[data-s="${k}"]`);
    if(!d){d=document.createElement('details');d.dataset.s=k;d.innerHTML='<summary></summary><pre></pre>';d.firstChild.textContent=k;box.appendChild(d)}
    if(d.open)d.lastChild.textContent=JSON.stringify(S[k],null,1);
  }
}
$('raw').addEventListener('toggle',e=>{const d=e.target;if(d.open&&d.dataset.s)d.lastChild.textContent=JSON.stringify(S[d.dataset.s],null,1)},true);
function render(){
  header();
  const rs=rows(),best=Math.min(...rs.map(r=>secs((r.L.BestLapTime||{}).Value)));
  $('tb').innerHTML=rs.length?rs.map(r=>row(r,best)).join(''):'<tr><td colspan="15" class="dim" style="padding:18px">Waiting for timing data…</td></tr>';
  rc();raw();
}
setInterval(()=>{clock();conn();if(dirty){dirty=false;render()}},250);
</script></body></html>
"""


def main():
    ap = argparse.ArgumentParser(description="Local web dashboard for the live F1 feed.")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-browser", action="store_true", help="don't open the browser automatically")
    ap.add_argument("--protocol", choices=["auto", "core", "legacy"], default="auto")
    ap.add_argument("--streams", help="comma-separated stream names (default: all free ones)")
    ap.add_argument("--host", default="livetiming.formula1.com", help=argparse.SUPPRESS)
    ap.add_argument("--plain", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()

    hub = Hub()
    out = UIOutput(hub)
    hub.out = out
    Handler.hub = hub

    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{a.port}"
    f1_live.log(f"dashboard at {url}  (Ctrl+C to stop)")
    if not a.no_browser:
        webbrowser.open(url)

    args = SimpleNamespace(host=a.host, plain=a.plain, streams=a.streams,
                           telemetry=False, protocol=a.protocol)

    async def runner():
        await asyncio.gather(f1_live.stream_forever(args, out), broadcaster(hub))

    try:
        asyncio.run(runner())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
