"""Ponto de extensão para ferramentas da próxima disciplina."""
from fastapi import APIRouter

roteador = APIRouter(prefix="/tools", tags=["ferramentas"])
