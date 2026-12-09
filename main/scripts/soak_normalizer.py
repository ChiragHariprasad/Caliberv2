"""250k event normalization soak using identical input for old and new backends."""
import argparse
from array import array
import gc
import json
from pathlib import Path
import sys
import time
import tracemalloc

import psutil

ROOT = Path(__file__).resolve().parents[2]


def run(backend):
    sys.path.insert(0, str(backend))
    from pulse.contracts import EventEnvelope
    from pulse.stream.normalizer import StreamNormalizer

    normalizer = StreamNormalizer()
    capture = ROOT / "captures/f1-2023-las-vegas/envelopes.jsonl"
    with capture.open(encoding="utf8") as fh:
        template = EventEnvelope.model_validate_json(next(fh))
    # Fixed-size preallocation prevents growing timing samples contaminating the RSS series.
    latency = array("Q", [0]) * (250000 + 2500 + 10)
    proc = psutil.Process()
    gc.collect()
    initial_rss_mb = round(proc.memory_info().rss / 1e6, 2)
    tracemalloc.start()
    report = {
        "initial_rss_mb": initial_rss_mb,
        "closed_rss_mb": [],
        "closed_traced_kb": [],
        "missed_duplicates": 0,
        "false_duplicates": 0,
        "expected_duplicates": 0,
    }
    n = 0
    start = time.perf_counter()

    def process(event, duplicate):
        nonlocal n
        tick = time.perf_counter_ns()
        _, reason = normalizer.process(event)
        latency[n] = time.perf_counter_ns() - tick
        n += 1
        found = reason == "DUPLICATE_EVENT"
        report["expected_duplicates"] += int(duplicate)
        report["missed_duplicates"] += int(duplicate and not found)
        report["false_duplicates"] += int(found and not duplicate)

    for s in range(10):
        session = f"session-{s}"
        event = template.model_copy(deep=True)
        event.run.session_instance_id = session
        event.run.run_id = f"{session}-run1"
        for i in range(25000):
            if s == 3 and i == 12500:  # fresh seek generation reconstructs earlier events
                if hasattr(normalizer, "close_session"):
                    normalizer.close_session(session)
                event.run.run_id = f"{session}-seek"
            event.event_id = f"{session}-event-{i % 12500 if s == 3 else i}"
            process(event, False)
            if i % 100 == 0:
                process(event, True)
        if hasattr(normalizer, "close_session"):
            normalizer.close_session(session)
        process(event, True)  # redelivery after close in the same run (must stay closed)
        gc.collect()
        report["closed_rss_mb"].append(round(proc.memory_info().rss / 1e6, 2))
        cur_b, _ = tracemalloc.get_traced_memory()
        report["closed_traced_kb"].append(round(cur_b / 1024, 1))
    _, peak_b = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    wall = time.perf_counter() - start
    ordered = sorted(latency[:n])
    report.update(events=n, duration_s=wall, throughput_per_s=n / wall, peak_traced_kb=round(peak_b / 1024, 1),
                  latency_us={f"p{p}": ordered[(n-1)*p//100]/1000 for p in (50,95,99)})
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", type=Path, default=ROOT / "main/backend")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.backend.resolve())
    args.out.write_text(json.dumps(result, indent=2), encoding="utf8")
    print(result)
