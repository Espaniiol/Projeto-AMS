FROM python:3.12 AS construcao
WORKDIR /app
COPY requirements.txt .
RUN mkdir -p /instalado && pip install --no-cache-dir --prefix=/instalado -r requirements.txt

FROM python:3.12-slim
WORKDIR /app
COPY --from=construcao /instalado /usr/local
COPY src/ src/
ENV PYTHONPATH=/app/src
CMD ["python", "-m", "ams.exemplo"]
