"""API local do AMS — janela de exploração do E4-B4 (FastAPI).

Transforma o cliente do modelo em serviço: Pydantic na entrada e na saída, /docs
automático, TestClient nos testes. Prepara o deploy da D4.

Rodar:
    uvicorn ams.api:app --reload
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, HTTPException

from ams.config import carregar_config
from ams.llm import ErroLlm, avaliar_risco
from ams import objetos
from ams.modelos import AvaliacaoRisco, OrdemServico


@asynccontextmanager
async def _vida(_app):
    """Prepara a tabela vetorial e o bucket quando o perfil os configura."""
    banco_url = os.environ.get("BANCO_URL", "").strip()
    if banco_url:
        with psycopg.connect(banco_url, connect_timeout=5, autocommit=True) as con:
            con.execute("CREATE EXTENSION IF NOT EXISTS vector")
            con.execute("""
                CREATE TABLE IF NOT EXISTS documentos (
                    id bigserial PRIMARY KEY,
                    caminho text NOT NULL UNIQUE,
                    trecho text NOT NULL,
                    criado_em timestamptz DEFAULT now(),
                    vetor vector(384)
                )
            """)
    if os.environ.get("OBJETOS_URL", "").strip():
        objetos.garantir_estrutura()
    yield


app = FastAPI(
    title="AMS — Assistente de Manutenção Segura",
    description="Avalia risco de falha e normas aplicáveis de uma ordem de serviço (D1).",
    version="0.1.0",
    lifespan=_vida,
)

CONFIG = carregar_config()


@app.get("/saude")
def saude() -> dict[str, object]:
    """Verifica API, banco e S3; dependências não configuradas são opcionais."""
    dependencias: dict[str, str] = {"api": "ok"}
    banco_url = os.environ.get("BANCO_URL", "").strip()
    objetos_url = os.environ.get("OBJETOS_URL", "").strip()
    if banco_url:
        try:
            with psycopg.connect(banco_url, connect_timeout=3) as con:
                con.execute("SELECT 1")
            dependencias["banco"] = "ok"
        except Exception:
            dependencias["banco"] = "falhou"
    if objetos_url:
        try:
            objetos.cliente().head_bucket(Bucket=objetos.bucket())
            dependencias["objetos"] = "ok"
        except Exception:
            dependencias["objetos"] = "falhou"
    corpo = {
        "status": "ok" if "falhou" not in dependencias.values() else "falhou",
        "modo": "offline" if CONFIG.modo_offline else "online",
        "dependencias": dependencias,
    }
    if corpo["status"] != "ok":
        raise HTTPException(status_code=503, detail=corpo)
    return corpo


@app.post("/avaliar", response_model=AvaliacaoRisco)
def avaliar(ordem: OrdemServico) -> AvaliacaoRisco:
    """Recebe uma ordem de serviço e devolve o parecer validado.

    Falhas da camada de modelo (cota, esquema, rede) viram 503: o problema
    é do fornecedor, não do cliente que chamou — e a resposta diz o que
    fazer, no mesmo padrão do resto do curso.
    """
    try:
        return avaliar_risco(ordem, CONFIG)
    except ErroLlm as erro:
        raise HTTPException(
            status_code=503,
            detail=f"camada de modelo indisponível: {erro}",
        ) from erro
