#!/usr/bin/env python3
"""Carrega os CSVs AO01 do domínio AMS na tabela `documentos` do pgvector."""
from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parents[1]
PASTA = ROOT / "data/ao01"
URL = os.environ.get("BANCO_URL", "").strip()
if not URL:
    print("BANCO_URL vazia; confira infra/.env e o perfil ativo", file=sys.stderr)
    raise SystemExit(2)

with (PASTA / "ams-trechos.csv").open(encoding="utf-8", newline="") as f:
    trechos = {row["id"]: row for row in csv.DictReader(f)}
with (PASTA / "ams-vetores.csv").open(encoding="utf-8", newline="") as f:
    vetores = {row["id"]: row["vetor"] for row in csv.DictReader(f)}
if len(trechos) != 50 or set(trechos) != set(vetores):
    raise SystemExit("Os CSVs devem ter os mesmos 50 IDs; regenere com scripts/gerar_vetores_ams.py")

prefixo = "brutos/ai4i-udi-%"
with psycopg.connect(URL, connect_timeout=5) as con:
    with con.cursor() as cur:
        cur.execute("DELETE FROM documentos WHERE caminho LIKE %s", (prefixo,))
        for ident, item in trechos.items():
            cur.execute(
                "INSERT INTO documentos (caminho, trecho, vetor) VALUES (%s, %s, %s::vector)",
                (item["caminho"], item["trecho"], vetores[ident]),
            )
    con.commit()
print("Carregados 50 trechos AI4I em documentos; registros anteriores de oficina foram preservados.")
