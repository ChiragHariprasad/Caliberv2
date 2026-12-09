FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md* ./
COPY pulse ./pulse
ARG WITH_LLM=0
RUN if [ "$WITH_LLM" = "1" ]; then pip install --no-cache-dir ".[llm]"; else pip install --no-cache-dir .; fi

EXPOSE 8000
CMD ["uvicorn", "pulse.main:app", "--host", "0.0.0.0", "--port", "8000"]
