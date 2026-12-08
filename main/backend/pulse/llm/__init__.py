"""LLM layer (Phase 4, D6): Groq via its OpenAI-compatible API, off the hot path.

LLMs PROPOSE and EXPLAIN; deterministic code and SIA DECIDE. Every call is typed (Pydantic),
recorded in a content-addressed store (which doubles as a cache and as the replay source),
budgeted from the provider's own rate-limit headers, and wrapped in a circuit breaker.
"""
