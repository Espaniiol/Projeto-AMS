#!/usr/bin/env python3
"""Busca cinco vizinhos no subconjunto vetorial AI4I do domínio AMS."""
from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parents[1]
ARQUIVO_TRECHOS = ROOT / "data/ao01/ams-trechos.csv"
with ARQUIVO_TRECHOS.open(encoding="utf-8", newline="") as f:
    trechos = list(csv.DictReader(f))
REFERENCIA_PADRAO = next(
    (r["caminho"] for r in trechos if "(TWF)" in r["trecho"]),
    trechos[0]["caminho"],
)
REFERENCIA = sys.argv[1] if len(sys.argv) > 1 else REFERENCIA_PADRAO
SQL = """
SELECT caminho, trecho, criado_em,
       vetor <=> (SELECT vetor FROM documentos WHERE caminho = %s) AS distancia
FROM documentos
WHERE caminho LIKE 'brutos/ai4i-%%'
ORDER BY distancia
LIMIT 5
"""

url = os.environ.get("BANCO_URL", "").strip()
if not url:
    print("BANCO_URL vazia; confira infra/.env e o perfil ativo", file=sys.stderr)
    raise SystemExit(2)
try:
    with psycopg.connect(url, connect_timeout=5) as conexao:
        linhas = conexao.execute(SQL, (REFERENCIA,)).fetchall()
except Exception as erro:
    print(f"Falha ao consultar os vetores: {type(erro).__name__}: {erro}", file=sys.stderr)
    print("Carregue antes o corpus com scripts/carregar_vetores_ams.py.", file=sys.stderr)
    raise SystemExit(1)
if not linhas:
    print(f"Nenhum resultado; confirme que {REFERENCIA!r} está em documentos.")
    raise SystemExit(1)
print(f"Cinco vizinhos de {REFERENCIA} (distância de cosseno, corpus AI4I):")
for ordem, (caminho, trecho, criado_em, distancia) in enumerate(linhas, start=1):
    print(f"{ordem}. {caminho} | {criado_em} | distância={distancia:.4f}")
    print(f"   {trecho}")
