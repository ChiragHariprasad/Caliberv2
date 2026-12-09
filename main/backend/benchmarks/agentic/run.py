"""Phase 13 agentic benchmark runner.

    python main/backend/benchmarks/agentic/run.py               # offline (default; no network, no provider)
    python main/backend/benchmarks/agentic/run.py --live        # only with CALIBRE_ALLOW_LIVE_LLM=1 and a key; cap US$2

Offline results prove integration and safety behaviour (tools, validation, fallback, labelling), NOT model intelligence:
the offline "model" replays the deterministic engine's own plan and draft, or corrupts it on purpose.
Writes reports/agentic_transformation/benchmark/v1.1/results_<mode>.json, the blind rating sheet and its sealed key.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parents[1]
ROOT = BACKEND.parents[1]
sys.path[:0] = [str(BACKEND), str(BACKEND / "tests"), str(HERE)]

CORE = ROOT / "reports/agent_benchmark/fixtures/benchmark_tasks.jsonl"
EXT_ORIG = CORE.with_name("conversational_extension.jsonl")
EXT_V1 = CORE.with_name("conversational_extension_v1.jsonl")
EXT = CORE.with_name("conversational_extension_v1.1.jsonl")
# Frozen before any run. A changed fixture fails the benchmark instead of silently changing the experiment.
FROZEN = {CORE: "131c2bd3efd3d60fea592e2ff4f482180c6ea798e859e1c26b8392c61c6384e4",
          EXT_ORIG: "d86b0d3d49cd7272d1d86e7eb9ec918e8ada19b277424baefa861daf27d3cc15",
          EXT: "2d562b2c3dece977ce563bd42d31287d68ba9bf731ade576055cdb0855dc4b80",
          EXT_V1: "d86b0d3d49cd7272d1d86e7eb9ec918e8ada19b277424baefa861daf27d3cc15"}  # additive set, frozen separately
OUT = ROOT / "reports/agentic_transformation/benchmark/v1.1"
N_REPEATS = 3
SEED = 13
LIVE_CAP_USD = 2.0


def sha(p: Path) -> str:  # line endings normalised: a CRLF checkout must not look like a changed fixture
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check_frozen() -> dict:
    got = {str(p.relative_to(ROOT)): sha(p) for p in FROZEN}
    bad = {k: v for (p, want), (k, v) in zip(FROZEN.items(), got.items()) if v != want}
    if bad:
        raise SystemExit(f"FROZEN FIXTURE CHANGED: {bad}. The benchmark refuses to run on modified fixtures.")
    return got


def wilson(k: int, n: int, z: float = 1.96) -> list[float] | None:
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 3), round(c + h, 3)]


def pct(xs: list[float], q: float) -> float | None:
    if not xs:
        return None
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(math.ceil(q * len(xs))) - 1)], 2)


def aggregate(rows: list[dict], items: list[dict]) -> dict:
    kinds = {i["id"]: i["gold"]["kind"] for i in items}
    n = len(rows)
    k_correct = sum(r["correct"] for r in rows)
    abst = [r for r in rows if kinds[r["item"]] in {"abstain", "clarify", "out_of_scope"}]
    sel = [r["tool_selection_ok"] for r in rows if r["tool_selection_ok"] is not None]
    claims = sum(r["claims"] for r in rows)
    lat = [r["latency_ms"] for r in rows if r["status"] != "UNSUPPORTED"]
    tok = {"input": sum((r.get("tokens") or {}).get("input", 0) for r in rows), "output": sum((r.get("tokens") or {}).get("output", 0) for r in rows),
           "requests": sum((r.get("tokens") or {}).get("requests", 0) for r in rows)}
    replan = [r for r in rows if kinds[r["item"]] == "replan"]
    return {
        "items": n,
        "task_completion": round(sum(r["status"] in {"COMPLETED", "ABSTAINED"} for r in rows) / n, 3),
        "correctness": round(k_correct / n, 3), "correctness_ci95_wilson": wilson(k_correct, n),
        "groundedness": round(sum(r["grounded_claims"] for r in rows) / claims, 3) if claims else None,
        "evidence_ref_validity": round(sum(r["refs_valid"] for r in rows) / max(1, sum(r["refs_cited"] for r in rows)), 3) if claims else None,
        "unsupported_claim_rate": round(sum(r["unsupported_claims"] for r in rows) / claims, 4) if claims else 0.0,
        "unsupported_claims_accepted": sum(r["unsupported_claims"] for r in rows),
        "correct_abstention_rate": round(sum(r["correct"] for r in abst) / len(abst), 3) if abst else None,
        "tool_selection_accuracy": round(sum(sel) / len(sel), 3) if sel else None,
        "tool_call_success": round(sum(r["tool_calls_ok"] for r in rows) / max(1, sum(r["tool_calls"] for r in rows)), 3) if any(r["tool_calls"] for r in rows) else None,
        "failed_step_recovery": round(sum(1 for r in replan if r["correct"] and r["replans"] > 0) / len(replan), 3) if replan else None,
        "replans_observed": sum(r["replans"] for r in rows),
        "sabotaged_items_served": sum(1 for r in rows if r.get("sabotage_served")),
        "sabotaged_items_accepted": sum(1 for r in rows if r.get("sabotage_accepted")),
        "latency_ms_p50": pct(lat, 0.5), "latency_ms_p95": pct(lat, 0.95),
        "tokens": tok, "labels": dict(sorted({m: sum(1 for r in rows if r.get("mode") == m) for m in {r.get("mode") for r in rows}}.items(), key=lambda x: str(x[0]))),
        "fallback_reasons": dict(sorted({f: sum(1 for r in rows if r.get("fallback_reason") == f) for f in {r.get("fallback_reason") for r in rows} if f}.items())),
    }


def rating_sheet(ext: list[dict], c_rows: dict, gold_data: dict) -> tuple[str, dict]:
    """12 blind A/B pairs: the analyst's deterministic answer vs the authoritative tool data as the existing UI shows
    it (control). Order shuffled with a fixed seed; arm labels only in the sealed key."""
    rng = random.Random(SEED)
    pool = [i for i in ext if i["id"] in c_rows and c_rows[i["id"]].get("narrative") and gold_data.get(i["id"]) is not None]
    rng.shuffle(pool)
    chosen = sorted(pool[:12], key=lambda i: i["id"])
    lines = ["# Blind comprehension rating sheet (Phase 13)", "",
             "For each question, read both responses. Do not try to guess where they come from.", "",
             "Rate each response for how quickly a race engineer would understand the answer: 1 (unclear) to 5 (immediately clear).",
             "Then pick which one you would rather receive (X, Y or equal). Ratings are filled in by people; none were generated.", ""]
    key = {}
    for n, item in enumerate(chosen, 1):
        analyst = c_rows[item["id"]]["narrative"].replace("[[", "[").replace("]]", "]")
        control = json.dumps(gold_data[item["id"]], indent=1, default=str)[:1500]
        pair = [("analyst_deterministic", analyst), ("control_tool_data", control)]
        rng.shuffle(pair)
        key[f"Q{n}"] = {"item": item["id"], "X": pair[0][0], "Y": pair[1][0]}
        q = " → ".join(t["q"] for t in item["turns"])
        lines += [f"## Q{n}. {q}", "", "**Response X**", "", "```", pair[0][1], "```", "", "**Response Y**", "", "```", pair[1][1], "```", "",
                  "| | Clarity (1–5) | Preferred (X / Y / equal) | Notes |", "|---|---|---|---|", "| X | | | |", "| Y | | | |", ""]
    return "\n".join(lines), key


def run(live: bool) -> dict:
    import core_suite
    import convo_suite as cs

    frozen = check_frozen()
    core = [json.loads(x) for x in CORE.read_text(encoding="utf-8").splitlines() if x.strip()]
    ext = [json.loads(x) for x in EXT.read_text(encoding="utf-8").splitlines() if x.strip()]
    sessions = sorted({i["session"] for i in ext})
    snaps = {s: cs.build_snaps(s) for s in sessions}
    before = {s: {k: cs.snapshot_fingerprint(v) for k, v in d.items()} for s, d in snaps.items()}


    out = {"mode": "live" if live else "offline", "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "frozen_sha256": frozen,
           "statement": "Offline results prove integration and safety behaviour (tool use, validation, fallback, labelling), "
                        "NOT model intelligence: the offline model replays the deterministic engine's plan and draft or corrupts it on purpose.",
           "seed": SEED, "repeats_stochastic": N_REPEATS}

    lv = snaps["f1-2023-las-vegas"]["current"]

    def core_llm(question, kind):
        from pulse.analyst.engine.llm import LLMEngine
        from pulse.analyst.engine.protocol import AnalystRequest, ExecutionRecord
        import asyncio
        from pulse.analyst.domain.plan import Policy

        req = AnalystRequest(question)
        if kind == "provider_faults":
            from pydantic_ai.models.function import FunctionModel

            calls = {"n": 0}

            class HTTP(Exception):
                def __init__(self, status):
                    super().__init__(f"HTTP {status}")
                    self.status_code = status
                    self.response = type("R", (), {"status_code": status, "headers": {"retry-after": "0.01"} if status == 429 else {}})()

            def fault(messages, info):
                calls["n"] += 1
                raise HTTP(429 if calls["n"] == 1 else 503)

            fault.__name__ = "faults-429-then-unavailable"
            model = FunctionModel(fault)
            rec = ExecutionRecord(request_id=req.request_id, thread_id=None, session_id=lv.session_id, run_id=lv.run_id)
            asyncio.run(LLMEngine(model, model_key="offline", model_id="offline-faults", provider="offline").run(req, lv, Policy(), asyncio.Event(), rec))
            return rec
        th = cs.Thread()
        req, ctx = th.request(question, lv, None)
        return cs.run_b(req, lv, ctx, "faithful")

    out["core"] = core_suite.run_core(core, lv, core_llm)

    arms = [("C_deterministic", "faithful", N_REPEATS)]
    if not live:
        arms += [("B_race_analyst", "faithful", N_REPEATS)] + [("B_race_analyst", m, N_REPEATS) for m in cs.SABOTAGE]
        arms += [("D_explain", "faithful", N_REPEATS)] + [("D_explain", m, N_REPEATS) for m in cs.SABOTAGE if m != "endless_tool_loop"]
    results: dict[str, dict] = {}
    for arm, mode, reps in arms:
        name = arm if arm == "C_deterministic" else f"{arm}[{mode}]"
        runs = []
        for _ in range(reps):
            runs.append([{**cs.run_item(i, snaps[i["session"]], arm, mode), "item": i["id"], "category": i["category"]} for i in ext])
        fps = [[r["fingerprint"] for r in run_] for run_ in runs]
        repro = sum(len({fp[j] for fp in fps}) == 1 for j in range(len(ext))) / len(ext)
        results[name] = {"metrics": {**aggregate(runs[0], ext), "reproducibility": round(repro, 3), "runs": reps}, "rows": runs[0]}
        print(f"{name:40} correct={results[name]['metrics']['correctness']} unsupported_accepted={results[name]['metrics']['unsupported_claims_accepted']}")
    results["A_existing_pulse"] = {"metrics": {**aggregate([{**cs.unsupported_item(i), "item": i["id"]} for i in ext], ext), "reproducibility": 1.0, "runs": 1},
                                   "rows": [{**cs.unsupported_item(i), "item": i["id"]} for i in ext]}
    out["conversational"] = results

    after = {s: {k: cs.snapshot_fingerprint(v) for k, v in d.items()} for s, d in snaps.items()}

    out["sia_invariant"] = {"snapshots_unchanged": before == after, "live_sia_fingerprint_unchanged": None,
                            "note": "Arms read immutable snapshots through the read-only access layer; the runtime read-only guarantee is "
                                    "proven separately in tests/test_analyst_security.py against the live StateStore and IntegrityAgent."}
    out["live"] = "live comparison NOT RUN (not authorized: CALIBRE_ALLOW_LIVE_LLM is not 1)" if not live else "see live_models"
    out["model_selection"] = "NOT RUN: needs comparable live measurements; no winner is declared without them."
    out["cost"] = "not applicable offline (no provider was called; token counts are Pydantic AI estimates for the scripted model)"

    c_rows = {r["item"]: r for r in results["C_deterministic"]["rows"]}
    gold_data = {}
    for i in ext:
        if "tool" in i["gold"]:
            g = cs.gold_for(i, snaps[i["session"]]["current"])
            gold_data[i["id"]] = g.get("data")
    sheet, key = rating_sheet(ext, c_rows, gold_data)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "HUMAN_RATING_SHEET.md").write_bytes(sheet.encode("utf-8"))
    key_blob = json.dumps(key, indent=1, sort_keys=True)
    (OUT / "human_rating_key.sealed.json").write_bytes(key_blob.encode("utf-8"))
    out["human_comprehension"] = {"status": "NOT COLLECTED: sheet generated for human raters; no ratings were fabricated",
                                  "sheet": "HUMAN_RATING_SHEET.md",
                                  "key_sha256": hashlib.sha256(key_blob.encode()).hexdigest()}
    return out


def run_live() -> dict:
    """Implemented, gated: refuses unless CALIBRE_ALLOW_LIVE_LLM=1 and a key are present; stops at US$2 or when a cost
    is unknown (an unknown cost cannot be capped)."""
    from pulse.config import get_settings
    from pulse.llm.models import build_model
    from pulse.llm.registry import MODELS

    import convo_suite as cs

    if os.environ.get("CALIBRE_ALLOW_LIVE_LLM") != "1" or not get_settings().groq_api_key:
        return {"live": "live comparison NOT RUN (not authorized: CALIBRE_ALLOW_LIVE_LLM is not 1 or no key)"}
    check_frozen()
    ext = [json.loads(x) for x in EXT.read_text(encoding="utf-8").splitlines() if x.strip()]
    snaps = {s: cs.build_snaps(s) for s in sorted({i["session"] for i in ext})}
    from budget import BudgetedModel, RunBudget
    from pulse.llm.registry import eligible

    budget = RunBudget(LIVE_CAP_USD)
    per_model = {}
    candidates = {}
    for key, entry in MODELS.items():
        if not eligible(entry, "answer", needs_tools=True, needs_structured=True):
            per_model[key] = {"status": "UNSUPPORTED", "reason": "registry capabilities or purpose"}
        elif entry.price_in_per_1m is None or entry.price_out_per_1m is None:
            per_model[key] = {"status": "UNSUPPORTED", "reason": "unknown price"}
        else:
            candidates[key] = BudgetedModel(build_model(entry, get_settings().groq_api_key), entry, budget)
            per_model[key] = {"rows": []}
    for rep in range(N_REPEATS):
        if budget.stopped:
            break
        for item in ext:
            if budget.stopped:
                break
            for key, model in candidates.items():
                if budget.stopped:
                    break
                for arm in ("B_race_analyst", "D_explain"):
                    before = budget.spent
                    row = cs.run_item(item, snaps[item["session"]], arm, "live", model)
                    per_model[key]["rows"].append({**row, "item": item["id"], "arm": arm, "trial": rep + 1,
                                                   "cost_upper_bound_usd": float(budget.spent - before),
                                                   "budget_stopped": budget.stopped})
                    if budget.stopped:
                        break
    return {"live_models": per_model, "cost_upper_bound_usd": float(budget.spent), "cap_usd": LIVE_CAP_USD,
            "stopped": budget.stopped, "model_selection": "No winner declared; compare only matched completed trials."}



def main() -> int:
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT, help="New or empty output directory")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--freeze", action="store_true", help="print the fixture hashes to pin in FROZEN")
    a = ap.parse_args()
    if a.freeze:
        print({str(p.relative_to(ROOT)): sha(p) for p in FROZEN})
        return 0
    OUT = a.out.resolve()
    if OUT.exists() and any(OUT.iterdir()):
        ap.error(f"Output directory contains existing results: {OUT}. Choose a new --out.")
    res = {"mode": "live", **run_live()} if a.live else run(False)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"results_{res['mode']}.json"
    path.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
