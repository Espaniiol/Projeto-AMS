"""API do Laboratório 04: decisão e diagnóstico do banco."""
import os

import psycopg
from fastapi import FastAPI
from pydantic import BaseModel, Field

from ams.modelos import LeituraSensor
from .adaptador_baseline import decidir
from .ferramentas import roteador

app = FastAPI(title="AMS — linha de base")
app.include_router(roteador)


class Caso(BaseModel):
    texto: str = Field(min_length=1, max_length=10000)
    prioridade: int = Field(default=3, ge=1, le=5)
    leitura: LeituraSensor | None = None


class Decisao(BaseModel):
    decisao: str
    fonte: str


@app.get("/health")
def saude() -> dict:
    estado = {"api": "ok"}
    try:
        with psycopg.connect(os.environ["BANCO_URL"], connect_timeout=3) as conexao:
            conexao.execute("SELECT 1")
        estado["banco"] = "ok"
    except (KeyError, psycopg.Error):
        estado["banco"] = "falhou"
    return {"pronto": all(v == "ok" for v in estado.values()), "detalhe": estado}


@app.post("/decidir", response_model=Decisao)
def rota_decidir(caso: Caso) -> dict:
    return decidir(caso.texto, caso.prioridade, caso.leitura)
