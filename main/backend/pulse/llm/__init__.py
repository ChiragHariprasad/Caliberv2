"""LLM layer, kept off the hot path: LLMs propose and explain; deterministic code and SIA decide.

Two clients live here:
- Race Analyst (router.py, registry.py, models.py, errors.py, usage.py, api.py): Pydantic AI, capability-matched
  model routing. Only this package and pulse/analyst/engine/llm.py may import pydantic_ai/groq.
- agents_v2 (client.py, groq_router.py, budget.py, store.py, grounding.py): Groq's OpenAI-compatible API, typed calls
  recorded in a content-addressed store, budgeted from rate-limit headers, behind a circuit breaker.
"""
