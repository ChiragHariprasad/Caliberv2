"""Playwright smoke for Ask PULSE (Phases 8.6 and 11). Starts its own backend (analyst on, MEMORY transport, temp WAL
and audit) and Vite dev server on spare ports, loads a Las Vegas replay, and drives the UI. No LLM, no network.

    python main/frontend/e2e/ask_pulse_smoke.py [--phase 8|11|11off] [--headed]

Screenshots go to reports/agentic_transformation/ui/. Exit code 0 only if every assertion held.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BACKEND, FRONTEND = ROOT / "main" / "backend", ROOT / "main" / "frontend"
SHOTS = Path(os.environ.get("PULSE_E2E_SHOTS") or ROOT / "reports" / "agentic_transformation" / "ui")  # reruns: point elsewhere
API_PORT, UI_PORT = 8765, 5199
API = f"http://127.0.0.1:{API_PORT}/api"


def _req(method: str, path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(API + path, data=data, method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=30) as resp:
        return json.loads(resp.read())


def _wait_http(url: str, seconds: float) -> None:
    end = time.time() + seconds
    while time.time() < end:
        try:
            urllib.request.urlopen(url, timeout=2)
            return
        except Exception:
            time.sleep(0.5)
    raise RuntimeError(f"{url} did not come up")


def start_servers(tmp: Path, analyst: bool = True) -> list[subprocess.Popen]:
    env = {**os.environ, "PULSE_TRANSPORT_MODE": "MEMORY", "PULSE_SIA_WAL_PATH": str(tmp / "wal.sqlite"),
           "PULSE_ANALYST_AUDIT_DIR": str(tmp / "audit"), "PULSE_ANALYST_ENABLED": "true" if analyst else "false",
           "PULSE_LLM_ENABLED": "false"}
    logs = (tmp / "api.log").open("w"), (tmp / "ui.log").open("w")  # never inherit our stdout: a child would hold the pipe
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "pulse.main:create_app", "--factory", "--host", "127.0.0.1",
                            "--port", str(API_PORT), "--log-level", "warning"], cwd=BACKEND, env=env, stdout=logs[0], stderr=subprocess.STDOUT)
    npx = shutil.which("npx") or "npx"
    # --host 127.0.0.1: "localhost" resolves to ::1 only on Windows
    ui = subprocess.Popen([npx, "vite", "--host", "127.0.0.1", "--port", str(UI_PORT), "--strictPort"], cwd=FRONTEND,
                          env={**os.environ, "PULSE_API_TARGET": f"http://127.0.0.1:{API_PORT}"}, shell=os.name == "nt",
                          stdout=logs[1], stderr=subprocess.STDOUT)
    try:
        _wait_http(f"{API}/health", 60)
        _wait_http(f"http://127.0.0.1:{UI_PORT}/", 60)
    except Exception:
        stop([api, ui])
        raise
    return [api, ui]


def stop(procs: list[subprocess.Popen]) -> None:
    for p in procs:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        else:
            p.terminate()


def load_replay(min_lap: int = 3) -> int:
    _req("POST", "/sessions/select", {"session_id": "f1-2023-las-vegas"})
    _req("POST", "/replay/start", {"speed": 20.0})
    lap = 0
    for _ in range(240):
        lap = _req("GET", "/session").get("lap") or 0
        if lap >= min_lap:
            break
        time.sleep(0.5)
    _req("POST", "/replay/pause")
    assert lap >= min_lap, f"replay reached only lap {lap}"
    return lap


def phase8(page, checks: list[str]) -> None:
    page.locator("header").get_by_role("button", name="Ask PULSE").first.click()
    page.get_by_role("button", name="Compare Verstappen and Norris pace").click()
    page.locator(".ask-cite").first.wait_for(timeout=20000)
    steps = page.locator(".ask-trace").first.text_content() or ""  # the trace collapses once finished
    assert "compare_driver_pace" in steps and "COMPLETED" in steps, steps
    checks.append("plan/tool trace shows compare_driver_pace and COMPLETED")
    assert page.locator(".ask-badge--mode-deterministic").count() >= 1
    checks.append("analysis-mode badge DETERMINISTIC rendered")
    assert page.locator("[class*='ask-badge--conf-']").count() >= 1
    checks.append("confidence label rendered")
    page.locator(".ask-cite").first.click()
    drawer = page.get_by_role("dialog", name="Evidence for c1")
    drawer.wait_for(timeout=5000)
    page.locator(".ask-evidence__ref dl").first.wait_for(timeout=10000)
    text = drawer.inner_text()
    assert "content_hash" in text and "source" in text, text
    checks.append("citation opens the evidence drawer with ref fields and provenance")
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot = SHOTS / "phase8_ask_pulse_smoke.png"
    page.screenshot(path=str(shot if not shot.exists() else SHOTS / "phase8_ask_pulse_smoke_rerun.png"), full_page=True)  # never overwrite


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", default="8")
    ap.add_argument("--headed", action="store_true")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright

    tmp = Path(tempfile.mkdtemp(prefix="ask-pulse-e2e-"))
    procs = start_servers(tmp, analyst=args.phase != "11off")
    checks: list[str] = []
    try:
        if args.phase != "11off":
            lap = load_replay()
            checks.append(f"replay loaded to lap {lap}")
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=not args.headed)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(f"http://127.0.0.1:{UI_PORT}/")
            if args.phase == "8":
                phase8(page, checks)
            elif args.phase == "11off":
                from ask_pulse_full import phase11_flag_off

                phase11_flag_off(page, checks, SHOTS)
            else:
                from ask_pulse_full import phase11  # Phase 11 scenario

                phase11(page, checks, SHOTS, _req)
            browser.close()
    finally:
        stop(procs)
    for c in checks:
        print("PASS", c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
