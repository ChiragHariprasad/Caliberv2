"""Evaluate the deployed pace interval on the 17 cached races. Run from the repository root."""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "main/backend"))

POLICIES = ((40, 19), (80, 19), (40, 29), (80, 29))


def replay(race, policy):
    from pulse.analytics.pace_and_tyre import RollingCleanAirPaceEstimator
    from pulse.contracts import CleanAirStatus

    est = RollingCleanAirPaceEstimator(calibration_window=policy[0], calibration_minimum=policy[1])
    rows = []
    for rec in race["records"]:
        sid, dn, lap = rec.session_id, rec.driver_number, rec.lap_number
        pred = est.predict_baseline(sid, dn, lap, rec.compound, rec.stint_id, rec.tyre_age)
        if not rec.is_pit and lap > 1 and pred.status == "STINT_ROLLING_CALIBRATED":
            lo, hi = pred.ci95_low_sec, pred.ci95_high_sec
            rows.append(dict(race=sid, driver=dn, lap=lap, compound=rec.compound,
                             age="early" if rec.tyre_age <= 10 else "late",
                             clean=rec.clean_air_status.value, neutral=rec.neutralised,
                             eligible=not rec.neutralised and rec.clean_air_status == CleanAirStatus.CLEAN_AIR_CONFIRMED,
                             group=pred.calibration_group, hit=lo <= rec.lap_sec <= hi, width=hi-lo,
                             loss=hi-lo + 40 * max(lo-rec.lap_sec, rec.lap_sec-hi, 0)))
        if not rec.is_pit:
            est.observe_lap(sid, dn, lap, rec.lap_sec, stint_id=rec.stint_id, compound=rec.compound,
                            total_laps=rec.total_laps, neutralised=rec.neutralised,
                            clean_air_status=rec.clean_air_status, prior_prediction=pred)
    return rows


def summarize(rows, bootstrap=False):
    if not rows:
        return {"n": 0}
    n = len(rows)
    p = sum(r["hit"] for r in rows)/n
    z = 1.96
    center = p + z*z/(2*n)
    delta = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    summary = dict(n=n, coverage=p, mean_width_sec=statistics.mean(r["width"] for r in rows),
                   wilson95=[(center-delta)/(1+z*z/n), (center+delta)/(1+z*z/n)])
    if bootstrap:
        groups = defaultdict(lambda: defaultdict(list))
        for r in rows:
            groups[r["race"]][r["driver"]].append(r["hit"])
        blocks = [[(sum(hits), len(hits)) for hits in drivers.values()] for drivers in groups.values()]
        rng = random.Random(1501)
        samples = []
        for _ in range(2000):
            draws = [v for drivers in rng.choices(blocks, k=len(blocks))
                     for v in rng.choices(drivers, k=len(drivers))]
            samples.append(sum(h for h, _ in draws)/sum(n for _, n in draws))
        samples.sort()
        summary["race_driver_cluster95"] = [samples[49], samples[1949]]
    return summary


def run():
    import fastf1

    from pulse.analytics.baseline_comparison import (
        ALL_EVAL_RACES, EDGE_CASE_RACES, evaluate_all_baselines_on_race, load_fastf1_causal_laps,
    )
    from pulse.analytics.generalization_phase_j import RACE_CALENDAR_ORDER, load_openf1_causal_laps

    fastf1.Cache.configure(cache_dir=str(ROOT/"data/fastf1_cache"))
    fastf1.Cache.offline_mode(True)
    races = [load_fastf1_causal_laps(ROOT/"data/fastf1_cache", year, gp) for year, gp in ALL_EVAL_RACES + EDGE_CASE_RACES]
    races.extend(load_openf1_causal_laps(p) for p in sorted((ROOT/"data/openf1_cache").glob("*.json")))
    races.sort(key=lambda r: (r.get("year", 2021), RACE_CALENDAR_ORDER.get(r["session_id"], 99)))
    by_race, losses, diagnostic = {}, {}, defaultdict(list)
    for race in races:
        sid = race["session_id"]
        by_race[sid] = table = {p: replay(race, p) for p in POLICIES}
        # Race is the unit of inner validation. Each candidate is a fully specified
        # online algorithm with no fitted cross-race state. Compare common support.
        aligned = [rows for rows in zip(*table.values(), strict=True) if rows[0]["eligible"] and all(r["group"] is not None for r in rows)]
        losses[sid] = {p: statistics.mean(rows[i]["loss"] for rows in aligned) for i,p in enumerate(POLICIES)} if aligned else {}
        old = evaluate_all_baselines_on_race(race, return_points=True)["points"]["revised_pulse"]
        prior = replay(race, (100000, 100000))
        matched = {(r["driver"],r["lap"]): r for r in prior if r["eligible"]}
        for pt in old:
            row = matched.get((pt.driver_number, pt.lap_number))
            if row is not None and pt.pred_sec is not None:
                diagnostic["live_before"].append(row)
                diagnostic["offline_revised"].append(dict(hit=pt.ci95_low_sec <= pt.actual_sec <= pt.ci95_high_sec,
                                                          width=pt.ci95_high_sec-pt.ci95_low_sec))
    def select(train):
        return min(POLICIES, key=lambda p: statistics.mean(losses[s][p] for s in train if losses[s])) if any(losses[s] for s in train) else POLICIES[0]
    folds, results = {}, {}
    ids = list(by_race)
    for mode in ("loro", "chronological"):
        chosen, rows = {}, []
        for i,sid in enumerate(ids):
            p = select([s for s in ids if s != sid] if mode=="loro" else ids[:i])
            chosen[sid] = p
            rows.extend(by_race[sid][p])
        folds[mode] = chosen
        eligible = [r for r in rows if r["eligible"]]
        issued = [r for r in rows if r["group"] is not None]
        results[mode] = {"eligible_rolling_predictions":len(eligible),
                         "calibrated":summarize([r for r in issued if r["eligible"]], True),
                         "subgroups":{}}
        for key in ("race","compound","age","clean","neutral","group"):
            subset = issued if key in ("clean","neutral") else [r for r in issued if r["eligible"]]
            keys = ids if key=="race" else sorted({r[key] for r in subset},key=str)
            results[mode]["subgroups"][key] = {str(k):summarize([r for r in subset if r[key]==k]) for k in keys}
    return dict(folds=folds, races=len(races), deployment_policy=select(ids),
                diagnosis={k:summarize(v) for k,v in diagnostic.items()}, results=results)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    payload = json.dumps(run(), indent=2)
    if args.out:
        args.out.write_bytes(payload.encode("utf-8"))
    else:
        print(payload)
