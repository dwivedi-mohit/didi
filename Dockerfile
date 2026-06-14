FROM python:3.11-slim AS builder

WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

FROM python:3.11-slim

RUN addgroup --system app && adduser --system --group app

WORKDIR /app

COPY --from=builder /root/.local /root/.local
COPY src/ src/
COPY config/ config/
COPY pipeline/ pipeline/
COPY sql/ sql/
COPY dax/ dax/

ENV PATH=/root/.local/bin:$PATH
ENV PYTHONPATH=/app

RUN mkdir -p /app/data/raw /app/data/staging /app/data/warehouse /app/logs && \
    chown -R app:app /app/data /app/logs

USER app

ENTRYPOINT ["python", "-m", "pipeline.run"]
