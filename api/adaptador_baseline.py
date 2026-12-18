"""Adapta a linha de base do AMS ao contrato da rota de decisão."""
from ams import baseline
from ams.modelos import LeituraSensor


def decidir(texto: str, prioridade: int = 3, leitura: LeituraSensor | None = None) -> dict:
    if leitura is not None:
        risco = baseline.decidir(leitura.model_dump())
        acao = "atender agora" if risco == baseline.RISCO_ALTO else "agendar na janela da semana"
        return {"decisao": acao, "fonte": "linha de base AMS por sensores"}
    # Para casos textuais sem sensores, usa a prioridade informada pelo solicitante.
    if prioridade <= 2:
        acao = "atender agora"
    elif prioridade == 3:
        acao = "agendar na janela da semana"
    else:
        acao = "aguardar próxima janela"
    return {"decisao": acao, "fonte": "linha de base por prioridade informada"}
