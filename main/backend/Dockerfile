FROM python:3.12-slim

# Build from the repository root. Keep the source layout used by pulse and SIA.
WORKDIR /app/main/backend
COPY main/backend/pyproject.toml ./
COPY main/backend/pulse ./pulse
COPY main/sia_core_v3/sia_core /app/main/sia_core_v3/sia_core
ARG WITH_LLM=0
RUN if [ "$WITH_LLM" = "1" ]; then pip install --no-cache-dir ".[llm]"; else pip install --no-cache-dir .; fi
ENV PULSE_HOST=0.0.0.0

EXPOSE 8000
CMD ["uvicorn", "pulse.main:app", "--host", "0.0.0.0", "--port", "8000"]
