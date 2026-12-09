# Model selection (Phase 7; adequacy measured in Phase 13)

Source: Groq documentation, read 2026-12-09 (console.groq.com/docs/models, /tool-use, /structured-outputs, /rate-limits; groq.com/pricing has no per-model prices). The pages carry no date or version.

| Model id | Status | Context / max output | Tool use | Parallel tools | Strict JSON schema | $ in / out per 1M |
|---|---|---|---|---|---|---|
| `openai/gpt-oss-120b` | Production | 131,072 / 65,536 | yes | **no** | yes | 0.33 / 0.71 |
| `openai/gpt-oss-20b` | Production | 131,072 / 65,536 | yes | no | yes | 0.17 / 0.36 |
| `llama-3.3-70b-versatile` | Production | 131,072 / 32,768 | yes | yes | no (JSON object mode only) | "ContactSales" → **unknown** |
| `llama-3.1-8b-instant` | Production | 131,072 / 131,072 | yes | yes | no | unknown (not registered) |

**Rate limits:** the two Groq pages disagree for gpt-oss.
- The models page says 250K TPM and 1K RPM.
- The rate-limits page says 30 RPM, 1K RPD, 8K TPM and 200K TPD, the "base limits for the Developer plan".
- The default pool uses the lower values (30 RPM, 8K TPM). Exact values come from the account's Limits page, which was not read (no account access).

**Allocation:**
- `openai/gpt-oss-120b` handles planning and answering. It has tool calling and strict structured output, and it was already the `config.py` default.
- `parallel_tool_calls` is disabled because Groq states it is unsupported. Independent tool calls in one turn therefore run sequentially at the model, while our PlanRunner still parallelises deterministic plans.
- `gpt-oss-20b` is registered for intent classification only. It is used only if Phase 13 measures it adequate; otherwise one model does everything.
- `llama-3.3-70b-versatile` is registered but is never eligible for strict structured-output tasks (capability matching). Its cost is reported as "unknown".

No live call was made in Phase 7, so no latency, quality or cost figure here is measured.
