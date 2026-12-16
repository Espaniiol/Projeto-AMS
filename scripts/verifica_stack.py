#!/usr/bin/env python3
"""Verifica conectividade e estrutura mínima do stack AMS (sem expor segredos)."""
from __future__ import annotations

import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

try:
    import psycopg
except ImportError:
    print("❌ psycopg ausente; reconstrua a imagem ou instale requirements.txt")
    raise SystemExit(2)

try:
    from ams import objetos
except ImportError:
    print("❌ boto3/ams.objetos ausente; reconstrua a imagem com requirements.txt")
    raise SystemExit(2)


def item(nome: str, funcao) -> bool:
    try:
        detalhe = funcao()
        print(f"✅ {nome}: {detalhe}")
        return True
    except Exception as erro:  # imprime a causa útil, nunca a URL/senha
        print(f"❌ {nome}: {type(erro).__name__}: {str(erro).splitlines()[0]}")
        return False


def banco() -> str:
    url = os.environ.get("BANCO_URL", "").strip()
    if not url:
        raise RuntimeError("BANCO_URL vazia; confira infra/.env")
    with psycopg.connect(url, connect_timeout=5) as con:
        extensao = con.execute(
            "SELECT extversion FROM pg_extension WHERE extname='vector'"
        ).fetchone()
        if not extensao:
            raise RuntimeError("extensão vector ausente; habilite pgvector no banco")
        return f"PostgreSQL conectado; pgvector {extensao[0]}"


def armazenamento() -> str:
    cli = objetos.cliente()
    cli.head_bucket(Bucket=objetos.bucket())
    return f"bucket {objetos.bucket()} acessível"


def documentos() -> str:
    url = os.environ.get("BANCO_URL", "").strip()
    if not url:
        raise RuntimeError("BANCO_URL vazia; confira infra/.env")
    with psycopg.connect(url, connect_timeout=5) as con:
        row = con.execute(
            "SELECT count(*), count(*) FILTER "
            "(WHERE caminho LIKE 'brutos/ai4i-%') FROM documentos"
        ).fetchone()
        return f"tabela documentos acessível; {row[0]} trechos no total, {row[1]} do corpus AI4I"


resultados = [
    item("banco e extensão pgvector", banco),
    item("armazenamento S3", armazenamento),
    item("tabela de busca vetorial", documentos),
]
if not all(resultados):
    print("Ação: confira variáveis/conectividade e siga infra/README.md.")
    raise SystemExit(1)
print("Stack AMS pronto para a busca vetorial.")
