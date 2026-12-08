# Agents v2 design (Phase 4)

**Rule:** LLMs propose and explain. Deterministic code and SIA decide what is trusted.

## What is LLM-backed and what is deterministic

| Component | Kind | Where |
|---|---|---|
| Race-control interpretation | Deterministic parser (`pulse/agents/event_control.py`). An LLM fallback schema (`RaceControlParse`) exists for unparseable free text but is **not wired in**: every message in the shipped captures is already classified by the parser. | `pulse/agents_v2/state.py` |
| Track state | Deterministic operator | `pulse/agents/track_state.py` |
| Pace / tyre / pit-loss model | Deterministic operator (`PaceTyreModel`, pit simulator), exposed as tools | `pulse/agents_v2/tools.py` |
| Consequence agent | **LLM-backed** (large model). Falls back to a deterministic rule. | `graph.py: consequence` |
| Skeptic / verifier | Deterministic checks, plus an optional **LLM** review (small model) that can only add HOLDs | `graph.py: skeptic` |
| Integrity (SIA) | Deterministic. It is the authority. | `pulse/integrity/` |
| Supervisor / gate | Deterministic. The LangGraph graph adds a human-approval interrupt. | `graph.py: gate, approval` |
| Explainer | **LLM-backed** (large model), grounded. Falls back to a template. | `graph.py: explain` |

The old agents 01–06 keep their names in the API, but the README now calls them "deterministic operators". Only the Consequence agent, the Skeptic's LLM review and the Explainer are LLM-backed.

## Graph

`collect` (calls the tools) → `consequence` → `skeptic` → `gate` → `explain` → `approval` (human interrupt) → end.

- **State** is `GraphState`, a Pydantic model. `llm_calls` and `node_log` accumulate across nodes.
- **Trace ID** is `agv2-{session}-{trigger event}-{trigger type}`. A run record links the trigger finding → the fusion assessment IDs → the LLM call record keys (content hashes in `data/llm_records/`) → the SIA decision IDs the tools returned.
- **Triggers:**
  - The pit-window findings agent 04 emits for every running driver at a VSC, SC or red flag. These are debounced into **one batched run**, with one call per LLM node for all drivers.
  - A slow pace outlier, rate-limited per driver and per session.
  - Runs are asyncio tasks, off the hot path.

## Guarantees

1. **Typed outputs.** Every LLM output is a Pydantic model sent as Groq strict `json_schema` (all fields required, no extra properties).
2. **Grounding.** `pulse/llm/grounding.py` rejects an output that cites an ID not in the run's evidence, or that contains a number (in a field or in free text) not found in that driver's tool results. Each driver is checked separately; a rejected driver falls back to the deterministic result, and the rejection is stored in `llm_calls`.
3. **No authority.**
   - Nothing in the graph sets CONFIRMED or changes an SIA verdict.
   - `Decision.assessment_status` is copied from fusion.
   - Any SIA state other than HEALTHY forces HOLD, whatever the LLM says.
   - The best status a recommendation can reach is OPERATOR_READY, and only after a human approves it (`POST /api/agents/v2/runs/{trace_id}/decision`, stored append-only in `data/agent_approvals.jsonl`).
4. **Numbers come from tools.** The tools return the interval bounds themselves, so the model copies them and never does arithmetic.
5. **Deterministic replay.**
   - Every call is stored under `sha256(model, messages, params, schema)` in `data/llm_records/`.
   - In replay mode (`PULSE_LLM_MODE=replay`), during seek reconstruction and during the Kafka startup rebuild, the client reads only from the store and never calls the network.
   - The same inputs give the same output hash (test: `test_replay_gives_the_same_output_hash_with_zero_network`).
6. **Free tier, never fatal.**
   - Limits are learned from Groq's `x-ratelimit-*` headers and `retry-after`; no quota number is hard-coded.
   - A 429, an exhausted budget, a timeout, an open circuit breaker or an invalid output raises `LLMUnavailable`. The graph then completes deterministically, and the run and `/api/health` show `degraded`.
   - The store is also a cache, so identical inputs never spend quota twice.

## Why LangGraph

- It gives an explicit graph with typed state.
- Its checkpointer supports the human-approval `interrupt`/resume.
- Deterministic and LLM nodes mix in one graph.
- It does not require a particular LLM SDK: our own small client calls Groq's OpenAI-compatible endpoint.

CrewAI and AutoGen were not used: their agent loops decide their own control flow, which is the opposite of "deterministic code decides".

Versions are pinned in `main/backend/requirements.lock`.

## Model choice (checked against Groq's docs on 2026-12-02)

Strict `json_schema` output is documented for `openai/gpt-oss-20b` and `openai/gpt-oss-120b` (production models). The `llama-3.x` models only offer JSON-object mode, which gives no schema guarantee. Groq does not allow tool calling together with structured output, so the graph calls the tools itself.

| Model | Used for |
|---|---|
| `openai/gpt-oss-120b` (`LLM_MODEL`) | Consequence, Explainer |
| `openai/gpt-oss-20b` (`LLM_MODEL_SMALL`) | Skeptic |

Groq's two documentation pages list different limits for these models (8K TPM / 30 RPM vs 250K TPM / 1K RPM). The client therefore trusts only the response headers.

## `calibre_core/agents` (CH-28)

**Decision: kept as an offline library, not wired into the runtime.** These five agents turn raw evidence into SIA atoms for the CALIBRE contract catalogue (`calibre_core/contracts`). They are exercised by `calibre_core/tests` (historical scenarios). The runtime produces its atoms through `pulse/integrity/bridge.py` against `pulse/integrity/contracts.py`.

- Wiring them in would mean two producers of the same evidence.
- Deleting them would delete the CALIBRE scenario tests along with them.

The README now states that they are not part of the running pipeline.
