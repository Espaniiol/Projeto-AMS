#!/usr/bin/env python3
"""Gera 50 trechos e vetores locais a partir do AI4I 2020.

Os vetores usam HashingVectorizer (384 dimensões, unigramas+bigramas, norma L2).
É uma representação lexical reprodutível, sem chave de API ou modelo baixado.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

from sklearn.feature_extraction.text import HashingVectorizer

ROOT = Path(__file__).resolve().parents[1]
INPUTS = (ROOT / "data/raw/ai4i2020.csv", ROOT / "data/amostra/ai4i2020.csv")
OUT = ROOT / "data/ao01"
DIM = 384
MODOS = {
    "TWF": "desgaste da ferramenta de corte",
    "HDF": "falha de dissipação de calor e temperatura",
    "PWF": "falha de potência por combinação de torque e rotação",
    "OSF": "sobrecarga mecânica e esforço excessivo",
    "RNF": "falha aleatória sem causa observável nos sensores",
}


def carregar() -> tuple[Path, list[dict[str, str]]]:
    for caminho in INPUTS:
        if caminho.is_file():
            with caminho.open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            if rows:
                return caminho, rows
    raise FileNotFoundError(
        "AI4I não encontrado. Rode scripts/baixar-dados.py ou obtenha o dataset "
        "AI4I 2020; a amostra pequena não tem registros suficientes de todos os modos."
    )


def escolher(rows: list[dict[str, str]]) -> list[tuple[dict[str, str], str]]:
    escolhidos: dict[str, tuple[dict[str, str], str]] = {}
    for modo in MODOS:
        n = 0
        for row in rows:
            if int(row[modo]) and row["UDI"] not in escolhidos:
                escolhidos[row["UDI"]] = (row, modo)
                n += 1
                if n == 8:
                    break
        if n < 8:
            raise ValueError(f"dataset tem só {n} registros distintos do modo {modo}; são necessários 8")
    # Completa 40 falhas únicas caso alguns modos compartilhem registros.
    for row in rows:
        if len(escolhidos) >= 40:
            break
        if row["UDI"] not in escolhidos and any(int(row[m]) for m in MODOS):
            modo = next(m for m in MODOS if int(row[m]))
            escolhidos[row["UDI"]] = (row, modo)
    # Inclui dez registros sem falha para dar contraste na consulta.
    normais = 0
    for row in rows:
        if len(escolhidos) >= 50:
            break
        if row["UDI"] not in escolhidos and not any(int(row[m]) for m in MODOS):
            escolhidos[row["UDI"]] = (row, "NORMAL")
            normais += 1
    if len(escolhidos) < 50:
        raise ValueError(f"só foi possível selecionar {len(escolhidos)} registros distintos")
    return sorted(escolhidos.values(), key=lambda par: int(par[0]["UDI"]))[:50]


def trecho(row: dict[str, str], modo: str) -> str:
    causa = MODOS.get(modo, "nenhum modo de falha identificado")
    return (
        f"Registro AI4I {row['UDI']}, máquina tipo {row['Type']} ({row['Product ID']}). "
        f"Sensores: temperatura do ar {row['Air temperature [K]']} K, "
        f"temperatura do processo {row['Process temperature [K]']} K, "
        f"rotação {row['Rotational speed [rpm]']} rpm, torque {row['Torque [Nm]']} Nm, "
        f"desgaste da ferramenta {row['Tool wear [min]']} min. "
        f"Diagnóstico de referência: {causa} ({modo}); "
        f"falha geral registrada={row['Machine failure']}; "
        f"modos TWF={row['TWF']}, HDF={row['HDF']}, PWF={row['PWF']}, "
        f"OSF={row['OSF']}, RNF={row['RNF']}."
    )


def main() -> int:
    fonte, rows = carregar()
    pares = escolher(rows)
    textos = [trecho(row, modo) for row, modo in pares]
    vec = HashingVectorizer(
        n_features=DIM, alternate_sign=False, ngram_range=(1, 2), norm="l2",
        token_pattern=r"(?u)\b\w+\b", lowercase=True,
    ).transform(textos).toarray()
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "ams-trechos.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(("id", "caminho", "trecho"))
        for i, ((row, _modo), text) in enumerate(zip(pares, textos), start=1):
            w.writerow((i, f"brutos/ai4i-udi-{int(row['UDI']):06d}.txt", text))
    with (OUT / "ams-vetores.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(("id", "vetor"))
        for i, vetor in enumerate(vec, start=1):
            w.writerow((i, "[" + ",".join(f"{float(x):.8f}" for x in vetor) + "]"))
    (OUT / "FONTE.md").write_text(
        "# Corpus vetorial AMS da AO01\n\n"
        f"Origem: `{fonte.relative_to(ROOT)}`; AI4I 2020 Predictive Maintenance Dataset, "
        "UCI, licença CC BY 4.0 (referência e atribuição em `data/FONTE.md`).\n\n"
        "Foram selecionados 50 registros distintos (8 por modo de falha quando disponível, "
        "mais registros normais/ adicionais para completar o conjunto). Cada trecho traduz "
        "os sensores e rótulos do AI4I em texto. Vetores de 384 dimensões gerados offline "
        "com `sklearn.feature_extraction.text.HashingVectorizer`, unigramas e bigramas, "
        "normalizados em L2. É uma busca lexical determinística, sem modelo semântico; "
        "sinônimos e paráfrases podem não ficar próximos. Rode `python scripts/gerar_vetores_ams.py` "
        "para regenerar os CSVs.\n",
        encoding="utf-8",
    )
    print(f"Fonte: {fonte.relative_to(ROOT)} ({len(rows)} registros)")
    print(f"Gerados {len(textos)} trechos e vetores de {DIM} dimensões em {OUT.relative_to(ROOT)}")
    referencia = next((row for row, modo in pares if modo == "TWF"), pares[0][0])
    print(f"Referência padrão: brutos/ai4i-udi-{int(referencia['UDI']):06d}.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
