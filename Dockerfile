FROM python:3.12 AS construcao
WORKDIR /app
COPY requirements.txt .
RUN mkdir -p /instalado && pip install --no-cache-dir --prefix=/instalado -r requirements.txt

FROM python:3.12-slim
WORKDIR /app
COPY --from=construcao /instalado /usr/local
COPY src/ src/
COPY api/ api/
COPY scripts/ scripts/
COPY data/fixtures/ data/fixtures/
COPY data/ao01/ data/ao01/
ENV PYTHONPATH=/app/src
EXPOSE 8000
CMD ["uvicorn", "ams.api:app", "--host", "0.0.0.0", "--port", "8000"]
