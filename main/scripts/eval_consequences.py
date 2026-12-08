"""Consequence evaluation with the runtime code (Phase 5, CH-16, CH-18).

Usage (repo root):
    python main/scripts/eval_consequences.py                       # deterministic, every window
    python main/scripts/eval_consequences.py --llm-sample 6        # + LLM ablation on 6 sampled windows

What runs: the real in-process pipeline (MEMORY transport) replays each capture; for every SC / VSC /
red-flag deployment the replay is stopped just after agent 04 has emitted its pit-window findings for
the running drivers. Those findings ARE the predictions (no parallel harness). The agents-v2 graph is
then run on the same state for the ablation.

Ground truth, from the same capture (real OpenF1 / FastF1 data):
- "pitted": the driver had a PIT_ENTRY between the deployment and the end of that neutralisation
  (next green / ending / end of race).
- actual pit-loss saving of a stop: (green pit loss the runtime used) - (measured loss of that stop =
  in-lap + out-lap - median of non-pitting cars over the same two laps).

Metrics:
- favourable-vs-actual: prediction "favourable" = PIT_NOW (deterministic rule: saving interval > 0);
  precision / recall against "pitted"; Brier score of p = P(saving > 0) = Phi(net / sigma).
- interval coverage and width of the pit-loss saving interval for drivers who actually pitted.
- affected-driver recall: share of drivers who pitted that the system evaluated at all.
- baselines: always-pit; tyre-age rule (pit if stint age >= 15 laps).
- 95% bootstrap CIs, resampling windows (2,000 resamples, seed 7).
Writes reports/eval/consequences.json and reports/eval/consequences.md.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import random
import statistics
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "main" / "backend"), str(ROOT / "main" / "sia_core_v3"), str(ROOT / "main")]

CAPTURES = ["f1-2021-abu-dhabi", "f1-2021-saudi-arabia", "f1-2021-belgium", "f1-2023-australia", "f1-2023-austria",
            "f1-2023-las-vegas", "f1-2023-silverstone-race", "f1-2024-united-states", "f1-2026-suzuka-race"]
DEPLOY = {"VSC_DEPLOYED": "VSC", "SAFETY_CAR_DEPLOYED": "SC", "RED_FLAG": "RED"}
END = {"VSC_ENDING", "VSC_ENDED", "SAFETY_CAR_ENDING", "SAFETY_CAR_ENDED", "TRACK_STATUS_GREEN", "GREEN_FLAG"}
AGE_RULE_LAPS = 15


def _phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def load_rows(capture: str) -> list[dict[str, Any]]:
    with (ROOT / "captures" / capture / "envelopes.jsonl").open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def windows_of(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    has_pit_feed = any(r["event_type"] == "PIT_ENTRY" for r in rows)
    for i, r in enumerate(rows):
        mode = DEPLOY.get(r["event_type"])
        if not mode:
            continue
        t0 = r["time"]["session_elapsed_ms"]
        t1 = next((x["time"]["session_elapsed_ms"] for x in rows[i + 1:] if x["event_type"] in END
                   or (x["event_type"] in DEPLOY and x["event_type"] != r["event_type"])), rows[-1]["time"]["session_elapsed_ms"])
        pitted = {x["subject"]["driver_number"] for x in rows if x["event_type"] == "PIT_ENTRY" and t0 <= x["time"]["session_elapsed_ms"] < t1}
        out.append({"index": i, "mode": mode, "t0": t0, "t1": t1, "pitted": sorted(pitted) if has_pit_feed else None})
    return out


def pit_findings_for_event(findings: list[Any], event_id: str) -> dict[int, Any]:
    return {f.subject.driver_number: f for f in findings
            if f.subject.driver_number is not None and f.finding_type == "PIT_WINDOW_OPPORTUNITY"
            and (f.trigger_event_id or "").startswith(event_id)}

def actual_stop_saving(rows: list[dict[str, Any]], driver: int, after_ms: int, before_ms: int, green_loss: float | None) -> float | None:
    """green loss - (in-lap + out-lap - field median of non-pitting cars on the same two laps)."""
    if green_loss is None:
        return None
    entry = next((r for r in rows if r["event_type"] == "PIT_ENTRY" and r["subject"]["driver_number"] == driver
                  and after_ms <= r["time"]["session_elapsed_ms"] <= before_ms), None)
    if entry is None or not isinstance(entry["payload"].get("lap"), int):
        return None
    in_lap = entry["payload"]["lap"]
    laps: dict[tuple[int, int], float] = {}
    pit_drivers_laps = {(r["subject"]["driver_number"], r["payload"].get("lap")) for r in rows
                        if r["event_type"] in ("PIT_ENTRY", "PIT_EXIT")}
    for r in rows:
        if r["event_type"] == "LAP_COMPLETED" and r["payload"].get("lap") in (in_lap, in_lap + 1):
            t = r["payload"].get("lap_time_seconds")
            if isinstance(t, (int, float)):
                laps[(r["subject"]["driver_number"], r["payload"]["lap"])] = float(t)
    mine = [laps.get((driver, in_lap)), laps.get((driver, in_lap + 1))]
    if None in mine:
        return None
    field = [laps[(d, in_lap)] + laps[(d, in_lap + 1)] for d in {d for d, _ in laps}
             if (d, in_lap) in laps and (d, in_lap + 1) in laps and d != driver
             and (d, in_lap) not in pit_drivers_laps and (d, in_lap + 1) not in pit_drivers_laps]
    if len(field) < 3:
        return None
    return round(green_loss - (sum(mine) - statistics.median(field)), 3)


def _scores(pairs: list[tuple[bool, bool]]) -> dict[str, Any]:
    tp = sum(p and a for p, a in pairs)
    fp = sum(p and not a for p, a in pairs)
    fn = sum((not p) and a for p, a in pairs)
    return {"tp": tp, "fp": fp, "fn": fn, "n": len(pairs),
            "precision": tp / (tp + fp) if tp + fp else None, "recall": tp / (tp + fn) if tp + fn else None}


def interval_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    measured = [r for r in rows if all(r.get(k) is not None for k in ("low", "high", "actual_saving_sec"))]
    return {"n_stops_measured": len(measured),
            "coverage": round(sum(r["low"] <= r["actual_saving_sec"] <= r["high"] for r in measured) / len(measured), 3) if measured else None,
            "median_width_sec": round(statistics.median(r["high"] - r["low"] for r in measured), 2) if measured else None}


def metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def score(key: str, probability) -> dict[str, Any]:
        result = _scores([(r[key], r["pitted"]) for r in rows])
        values = [(probability(r), r["pitted"]) for r in rows]
        values = [(p, y) for p, y in values if p is not None]
        result["brier"] = round(sum((p - float(y)) ** 2 for p, y in values) / len(values), 4) if values else None
        return result
    return {"system": score("pred_pit", lambda r: r.get("p_favourable")),
            "baseline_tyre_age_rule": score("age_rule_pit", lambda r: float(r["age_rule_pit"]))}


def verified_variant(variant: str, output: dict[str, Any]) -> bool:
    if variant == "deterministic":
        return True
    if output.get("proposal_source") != "LLM":
        return False
    return variant == "llm_no_skeptic" or (variant == "llm+skeptic" and output.get("review_source") == "DETERMINISTIC+LLM")

def _bootstrap(by_window: list[list[Any]], stat, n: int = 2000, seed: int = 7) -> list[float] | None:
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        sample = [x for _ in by_window for x in by_window[rng.randrange(len(by_window))]]
        v = stat(sample)
        if v is not None:
            vals.append(v)
    if not vals:
        return None
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 3), round(vals[int(0.975 * len(vals)) - 1], 3)]


async def evaluate(llm_sample: int, llm_seed: int) -> dict[str, Any]:
    os.environ.setdefault("PULSE_TRANSPORT_MODE", "MEMORY")
    os.environ.setdefault("PULSE_SIA_WAL_PATH", "")
    from fastapi.testclient import TestClient

    from pulse.agents_v2.graph import deterministic_recommendation
    from pulse.agents_v2.state import DriverRow
    from pulse.main import create_app

    records: list[dict[str, Any]] = []   # one per (window, driver)
    window_meta: list[dict[str, Any]] = []
    ablation: list[dict[str, Any]] = []
    rng = random.Random(llm_seed)

    with TestClient(create_app()) as client:
        from pulse.replay.controller import get_replay_controller
        from pulse.state.store import get_state_store

        rc, store = get_replay_controller(), get_state_store()
        runner = store.agents_v2
        runner.enabled = False  # the eval drives the graph itself, at the window's state

        rows_of = {cap: load_rows(cap) for cap in CAPTURES}
        all_windows = [(cap, w) for cap in CAPTURES for w in windows_of(rows_of[cap])]
        llm_windows = set(rng.sample(range(len(all_windows)), min(llm_sample, len(all_windows)))) if llm_sample else set()

        for wi, (cap, w) in enumerate(all_windows):
            rows = rows_of[cap]

            async def go(cap=cap, w=w):
                if rc.session_id != cap:
                    await rc.switch_session(cap)
                # stop just after agent 04 answered the deployment (same event time)
                stop = w["index"] + 1
                while stop < len(rc.envelopes) and (rc.envelopes[stop].time.session_elapsed_ms or 0) <= w["t0"]:
                    stop += 1
                await rc.seek(target_index=stop)
            client.portal.call(go)
            trig_ev = rows[w["index"]]["event_id"]
            pit = pit_findings_for_event(store.findings, trig_ev)
            meta = {"capture": cap, "mode": w["mode"], "t0_ms": w["t0"], "pitted": w["pitted"], "evaluated": sorted(pit),
                    "llm": wi in llm_windows}
            window_meta.append(meta)
            win_records = []
            for dn, f in sorted(pit.items()) if w["pitted"] is not None else []:
                r = f.result
                unc = r.get("uncertainty_sec")
                pds = r.get("pit_delta_saving_sec")
                net = r.get("net_time_saving_sec")
                tools = {"simulate_pit": {"net_saving_sec": net, "uncertainty_sec": unc,
                                          "net_saving_low_sec": round(net - unc, 2) if None not in (net, unc) else None,
                                          "net_saving_high_sec": round(net + unc, 2) if None not in (net, unc) else None}}
                rec = deterministic_recommendation(DriverRow(driver_number=dn, tools=tools, pit_finding_id=f.finding_id,
                                                             assessment_id=None, assessment_status=None))
                actual = actual_stop_saving(rows, dn, w["t0"], w["t1"], r.get("green_pit_loss_sec")) if dn in w["pitted"] else None
                win_records.append({
                    "capture": cap, "mode": w["mode"], "driver": dn, "pitted": dn in w["pitted"],
                    "pred_pit": rec.option == "PIT_NOW",
                    "p_favourable": _phi(net / unc) if isinstance(net, (int, float)) and isinstance(unc, (int, float)) and unc > 0 else None,
                    "age_rule_pit": isinstance(r.get("stint_age_current"), int) and r["stint_age_current"] >= AGE_RULE_LAPS,
                    "pit_delta_saving_sec": pds, "uncertainty_sec": unc, "low": rec.net_delta_low_sec, "high": rec.net_delta_high_sec,
                    "actual_saving_sec": actual,
                })
            records.append(win_records)

            if wi in llm_windows and pit and w["pitted"] is not None:
                for variant, kw in (("deterministic", dict(use_llm=False)), ("llm+skeptic", dict(use_llm=True, use_skeptic=True)),
                                    ("llm_no_skeptic", dict(use_llm=True, use_skeptic=False))):
                    trig = runner._trigger(f"{w['mode']}_DEPLOYED", next(iter(pit.values())), rc.session_id, pit,
                                           runner.tyre.session_current_lap.get(rc.session_id))

                    async def run(trig=trig, kw=kw):
                        return await runner.run(trig, w["mode"], offline=False, require_approval=False, **kw)
                    out = client.portal.call(run)
                    decided = {d["driver_number"]: d for d in out.get("decisions", [])}
                    ablation.append({"window": wi, "capture": cap, "mode": w["mode"], "variant": variant,
                                     "proposal_source": out.get("proposal_source"), "review_source": out.get("review_source"),
                                     "verified": verified_variant(variant, out),
                                     "pairs": [(decided.get(d, {}).get("option") == "PIT_NOW" and decided.get(d, {}).get("status") != "HELD",
                                                d in w["pitted"]) for d in sorted(pit)],
                                     "llm_calls": out.get("llm_calls", []), "output_hash": out.get("output_hash")})
        llm_status = runner.llm.status() if runner.llm is not None else None

    flat = [r for w in records for r in w]
    with_pred = [r for r in flat if r["p_favourable"] is not None]
    brier = lambda rs: (sum((r["p_favourable"] - (1.0 if r["pitted"] else 0.0)) ** 2 for r in rs if r["p_favourable"] is not None)
                        / sum(1 for r in rs if r["p_favourable"] is not None)) if any(r["p_favourable"] is not None for r in rs) else None
    interval = interval_metrics(flat)
    pitted_total = sum(len(m["pitted"] or []) for m in window_meta)
    pitted_seen = sum(len(set(m["pitted"] or []) & set(m["evaluated"])) for m in window_meta)

    def prf(key: str):
        return lambda rs: _scores([(r[key], r["pitted"]) for r in rs])

    result = {
        "windows_available": len(window_meta),
        "windows_by_mode": {m: sum(1 for x in window_meta if x["mode"] == m) for m in ("VSC", "SC", "RED")},
        "windows_with_predictions": sum(1 for x in window_meta if x["evaluated"]),
        "driver_decisions": len(flat),
        "drivers_who_pitted": pitted_total,
        "system": {**_scores([(r["pred_pit"], r["pitted"]) for r in flat]),
                   "precision_ci95": _bootstrap(records, lambda rs: prf("pred_pit")(rs)["precision"]),
                   "recall_ci95": _bootstrap(records, lambda rs: prf("pred_pit")(rs)["recall"]),
                   "brier": round(brier(with_pred), 4) if with_pred else None,
                   "brier_ci95": _bootstrap(records, brier)},
        "baseline_always_pit": {**_scores([(True, r["pitted"]) for r in flat]),
                                "brier": round(brier([{**r, "p_favourable": 1.0} for r in with_pred]), 4) if with_pred else None},
        "baseline_tyre_age_rule": {**metrics(flat)["baseline_tyre_age_rule"], "rule": f"pit if stint age >= {AGE_RULE_LAPS} laps"},
        "interval": {**interval, "note": "net saving interval versus measured stop saving"},
        "affected_driver_recall": round(pitted_seen / pitted_total, 3) if pitted_total else None,
        "windows": window_meta,
        "ablation": ablation,
        "ablation_summary": {v: _scores([p for a in ablation if a["variant"] == v and a["verified"] for p in a["pairs"]])
                             for v in ("deterministic", "llm+skeptic", "llm_no_skeptic")},
        "llm_status": llm_status,
    }
    return result


def write_reports(res: dict[str, Any]) -> None:
    out = ROOT / "reports" / "eval"
    out.mkdir(parents=True, exist_ok=True)
    (out / "consequences.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8", newline="\n")
    s, a, t = res["system"], res["baseline_always_pit"], res["baseline_tyre_age_rule"]
    fmt = lambda x: "n/a" if x is None else (f"{x:.3f}" if isinstance(x, float) else str(x))
    md = [
        "# Consequence evaluation (runtime code, real races)", "",
        f"Windows: {res['windows_available']} ({res['windows_by_mode']}); with predictions: {res['windows_with_predictions']}; "
        f"driver decisions: {res['driver_decisions']}; drivers who pitted in a window: {res['drivers_who_pitted']}.", "",
        "| Predictor | Precision | Recall | Brier |", "|---|---|---|---|",
        f"| System (PIT_NOW when the saving interval is > 0) | {fmt(s['precision'])} {s['precision_ci95']} | {fmt(s['recall'])} {s['recall_ci95']} | {fmt(s['brier'])} {s['brier_ci95']} |",
        f"| Always pit | {fmt(a['precision'])} | {fmt(a['recall'])} | {fmt(a['brier'])} |",
        f"| Tyre-age rule ({t['rule']}) | {fmt(t['precision'])} | {fmt(t['recall'])} | {fmt(t['brier'])} |", "",
        f"Interval coverage of the pit-loss saving: {fmt(res['interval']['coverage'])} on {res['interval']['n_stops_measured']} measured stops "
        f"(median width {fmt(res['interval']['median_width_sec'])} s).", "",
        f"Affected-driver recall: {fmt(res['affected_driver_recall'])}.", "",
        "## Ablation (sampled windows)", "", "| Variant | Precision | Recall | Decisions |", "|---|---|---|---|",
    ]
    for v, sc in res["ablation_summary"].items():
        md.append(f"| {v} | {fmt(sc['precision'])} | {fmt(sc['recall'])} | {sc['n']} |")
    md += ["", "LLM-evaluated windows: " + ", ".join(f"{w['capture']} {w['mode']} @{w['t0_ms'] // 1000}s" for w in res["windows"] if w["llm"])]
    (out / "consequences.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm-sample", type=int, default=0)
    ap.add_argument("--llm-seed", type=int, default=11)
    a = ap.parse_args()
    res = asyncio.run(evaluate(a.llm_sample, a.llm_seed))
    write_reports(res)
    print(json.dumps({k: v for k, v in res.items() if k not in ("windows", "ablation")}, indent=2, default=str))
