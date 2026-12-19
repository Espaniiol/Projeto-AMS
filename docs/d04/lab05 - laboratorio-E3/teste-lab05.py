# -*- coding: utf-8 -*-
"""O teste do Laboratório 05 — o mesmo nas três camadas de apoio.

Conferência do critério do slide 27 (palavra por palavra):
  os dois conjuntos de vinte medições existem, os percentis foram calculados
  com a definição do protocolo do aluno, e a premissa de concorrência está
  declarada por escrito.

O teste NÃO julga qual origem foi mais rápida. Não há resultado certo: o
slide 29 diz o que a medição *costuma* mostrar, e "costuma" é a palavra.

O que ele confere, na ordem:
  1. os dois CSV existem e têm vinte linhas de medição cada;
  2. as duas origens são diferentes entre si e são as declaradas no
     cabeçalho de cada arquivo;
  3. o protocolo do aluno (PROTOCOLO.md) tem os quatro campos preenchidos;
  4. os percentis foram calculados COM A DEFINIÇÃO DECLARADA — o teste refaz
     a conta sobre o CSV e compara com o que o medir.py gravou;
  5. a premissa de concorrência não está vazia.

Códigos de saída: 0 passou; 1 falhou; 2 não foi possível verificar — o
estado não permitiu testar (o Docker não respondeu, falta estrutura no
projeto ou falta preencher o arquivo de variáveis). O ℹ ou ⚠ impresso
acima diz QUAL dos três, e nenhum deles quer dizer que o seu arquivo
está errado.

Uso, da raiz do projeto (com o PROTOCOLO.md preenchido na raiz), e com o
pacote D4-05 descompactado ao lado dela:
      python D4-05-laboratorios-E3/teste-lab05.py
Entrega: python D4-05-laboratorios-E3/teste-lab05.py > saida-lab05.txt
"""

from __future__ import annotations

import csv
import math
import re
import statistics
import sys
from pathlib import Path

for canal in (sys.stdout, sys.stderr):
    if hasattr(canal, "reconfigure"):
        canal.reconfigure(encoding="utf-8", errors="replace")

PASTA_LAB = Path(__file__).resolve().parent
TAMANHO_AMOSTRA = 20


def _diagnostico(o_que: str, o_que_fazer: str) -> None:
    print(f"  ❌ {o_que}")
    print(f"     o que fazer: {o_que_fazer}")

def _ler_medicoes(caminho: Path) -> tuple[list[dict], dict]:
    """Lê um medicoes-*.csv: linhas de medição + o cabeçalho de comentários.

    O arquivo tem, antes do cabeçalho do CSV, linhas começando por `#` com a
    origem declarada e o protocolo usado; no fim, a linha `# p50=… | p95=…`.
    """
    linhas_comentario: list[str] = []
    linhas_dados: list[dict] = []
    linha_final = ""
    com_o_arquivo = caminho.open(encoding="utf-8", errors="replace")
    leitor = csv.reader(linha for linha in com_o_arquivo if not linha.startswith("#"))
    cabecalho = next(leitor, None)
    if cabecalho:
        for linha in leitor:
            if len(linha) == len(cabecalho):
                linhas_dados.append(dict(zip(cabecalho, linha)))
    for linha in caminho.read_text(encoding="utf-8", errors="replace").splitlines():
        if linha.startswith("#"):
            if "p50=" in linha:
                linha_final = linha
            else:
                linhas_comentario.append(linha)
    declarado = {"origem": "", "protocolo": ""}
    for linha in linhas_comentario:
        m = re.match(r"#\s*origem:\s*(\S+)", linha)
        if m:
            declarado["origem"] = m.group(1)
        if linha.startswith("# protocolo:"):
            declarado["protocolo"] = linha.removeprefix("# protocolo:").strip()
    declarado["p50"] = re.search(r"p50=([0-9.]+)", linha_final)
    declarado["p95"] = re.search(r"p95=([0-9.]+)", linha_final)
    declarado["definicao"] = re.search(r"definicao=(\S+)", linha_final)
    return linhas_dados, declarado


def _ler_protocolo(caminho: Path) -> dict:
    """Os quatro campos do PROTOCOLO.md — o MESMO parser do medir.py."""
    texto = caminho.read_text(encoding="utf-8", errors="replace")
    secoes = {}
    for parte in re.split(r"^## ", texto, flags=re.MULTILINE):
        titulo = parte.splitlines()[0].strip()
        numero = titulo.split(".", 1)[0]
        if numero in {"1", "2", "3", "4"}:
            secoes[numero] = parte

    def pegar(numero: str, palavra: str) -> bool:
        for linha in secoes.get(numero, "").splitlines():
            limpa = linha.strip().lower()
            if limpa.startswith("- [x]") and palavra in limpa:
                return True
        return False

    def alguma_marcada(numero: str) -> bool:
        return any(
            linha.strip().lower().startswith("- [x]")
            for linha in secoes.get(numero, "").splitlines()
        )

    if pegar("3", "interpolado"):
        percentis = "interpolado"
    elif pegar("3", "vizinho"):
        percentis = "vizinho"
    else:
        percentis = ""
    return {
        "campo1_marcado": alguma_marcada("1"),
        "campo2_marcado": alguma_marcada("2"),
        "percentis": percentis,
        "premissa_marcada": alguma_marcada("4"),
        "premissa": ("1 chamada por vez" if pegar("4", "uma chamada por vez")
                     else ("simultâneas" if pegar("4", "simultâneas") else "")),
    }


def calcular_percentis(valores: list[float], metodo: str) -> tuple[float, float]:
    """Refaz a conta do medir.py — a MESMA definição, reimplementada aqui de
    propósito: o teste é quem confere o programa, e conferir com o mesmo
    código que calcula não confere nada."""
    if metodo == "interpolado":
        faixas = statistics.quantiles(valores, n=100, method="inclusive")
        return faixas[49], faixas[94]
    ordenados = sorted(valores)
    return (
        ordenados[math.ceil(0.50 * len(ordenados)) - 1],
        ordenados[math.ceil(0.95 * len(ordenados)) - 1],
    )


def main() -> int:
    print("Verificação do Laboratório 05 — local contra remoto, medido")
    print("-" * 62)

    falhas = 0

    # ── 1. os dois CSV existem e têm vinte linhas cada ───────────────────────
    print("\n[1/5] os dois conjuntos de vinte medições…")
    conjuntos: dict[str, tuple[list[dict], dict]] = {}
    for nome in ("medicoes-local.csv", "medicoes-api.csv"):
        caminho = PASTA_LAB / nome
        if not caminho.exists():
            print("⚠️  não foi possível verificar — falta estrutura")
            _diagnostico(
                f"não achei {nome} na pasta do laboratório",
                "rode o medir.py duas vezes (--origem local e --origem api); "
                "quem usou a rota gravada copia os dois arquivos da pasta "
                "gravado/ para cá — registrar o uso não tem penalidade",
            )
            return 2
        linhas, declarado = _ler_medicoes(caminho)
        if len(linhas) != TAMANHO_AMOSTRA:
            _diagnostico(
                f"{nome} tem {len(linhas)} linhas de medição (esperava {TAMANHO_AMOSTRA})",
                "o medir.py mede as vinte perguntas do pacote em uma execução; "
                "rode-o de novo sem interromper",
            )
            falhas += 1
            continue
        ruins = [l["pergunta"] for l in linhas
                 if not l.get("latencia_ms", "").replace(".", "").isdigit()]
        if ruins:
            _diagnostico(f"{nome} tem medições sem latência: {ruins[:3]}",
                         " rode o medir.py de novo; interrupções no meio deixam linha quebrada")
            falhas += 1
            continue
        print(f"  ✅ {nome}: vinte medições")
        conjuntos[nome] = (linhas, declarado)
    if len(conjuntos) < 2:
        return 1

    # ── 2. as duas origens são diferentes e são as declaradas ────────────────
    print("\n[2/5] as origens, entre si e contra o que cada arquivo declara…")
    origens = []
    for nome, (linhas, declarado) in conjuntos.items():
        usadas = sorted({l["origem"] for l in linhas})
        if len(usadas) != 1:
            _diagnostico(
                f"{nome} mistura origens: {usadas}",
                "cada arquivo é uma origem; rode o medir.py por origem",
            )
            falhas += 1
            continue
        origem = usadas[0]
        origens.append(origem)
        if declarado["origem"] and declarado["origem"] != origem:
            _diagnostico(
                f"{nome} declara origem '{declarado['origem']}' mas as linhas "
                f"dizem '{origem}'",
                "o cabeçalho # origem: é escrito pelo medir.py — rode-o de "
                "novo; não edite o CSV à mão",
            )
            falhas += 1
    if len(set(origens)) == 2:
        print(f"  ✅ duas origens diferentes: {origens[0]} × {origens[1]}")
    elif origens == ["gravado", "gravado"]:
        modelos = sorted({
            l["modelo"]
            for linhas, _ in conjuntos.values()
            for l in linhas
        })
        if len(modelos) == 2:
            print("  ✅ rota gravada nas duas medidas: os tempos vêm das "
                  f"gravações ({', '.join(modelos)}) — a origem gravada carrega "
                  "a latência da máquina que gravou, e não a da sua leitura")
        else:
            _diagnostico(
                "as duas medições gravadas usaram a MESMA gravação",
                "mude GRAVACAO_USAR (local / api) entre uma execução e outra — "
                "comparar duas cópias da mesma gravação não compara origens",
            )
            falhas += 1
    else:
        _diagnostico(
            f"as duas medições têm a mesma origem ({origens})",
            "o critério compara LOCAL contra API — rode o medir.py com as "
            "duas --origem (ou use as duas gravações da pasta gravado/)",
        )
        falhas += 1

    # ── 3. o protocolo do aluno tem os quatro campos preenchidos ─────────────
    print("\n[3/5] o protocolo (PROTOCOLO.md)…")
    protocolo = None
    for candidato in (PASTA_LAB.parent / "PROTOCOLO.md", PASTA_LAB / "PROTOCOLO.md",
                      Path.cwd() / "PROTOCOLO.md"):
        if candidato.exists():
            protocolo = candidato
            break
    if protocolo is None:
        print("⚠️  não foi possível verificar — falta estrutura")
        _diagnostico(
            "não achei o PROTOCOLO.md preenchido",
            "copie o PROTOCOLO-MINIMO.md do pacote para a raiz do projeto com "
            "o nome PROTOCOLO.md e marque os quatro campos (15 min) — a falta "
            "do protocolo vira nota na entrega, nunca bloqueio de laboratório",
        )
        return 2
    campos = _ler_protocolo(protocolo)
    if campos["campo1_marcado"] and campos["campo2_marcado"]:
        print(f"  ✅ quatro campos preenchidos ({protocolo})")
    else:
        _diagnostico(
            "o protocolo tem campo sem marcação (seções 1 e 2)",
            "abra o PROTOCOLO.md e marque unidade de custo e composição da "
            "latência — trocando [ ] por [x]",
        )
        falhas += 1

    # ── 4. os percentis batem com a definição declarada ──────────────────────
    print("\n[4/5] os percentis, refeitos aqui com a definição declarada…")
    if not campos["percentis"]:
        _diagnostico(
            "o protocolo não diz COMO calcular p50 e p95 (seção 3)",
            "marque UMA das duas caixas da seção 3 — os percentis são "
            "calculados com a definição que você declarou",
        )
        return 1
    for nome, (linhas, declarado) in conjuntos.items():
        valores = [float(l["latencia_ms"]) for l in linhas]
        p50, p95 = calcular_percentis(valores, campos["percentis"])
        gravado_p50 = declarado["p50"]
        gravado_p95 = declarado["p95"]
        if not (gravado_p50 and gravado_p95 and declarado["definicao"]):
            _diagnostico(
                f"{nome} não traz a linha final '# p50=… | p95=… | definicao=…'",
                "o medir.py escreve os percentis no fim do CSV; rode-o de novo "
                "com o protocolo preenchido",
            )
            falhas += 1
            continue
        if declarado["definicao"].group(1) != campos["percentis"]:
            _diagnostico(
                f"{nome} foi medido com a definição "
                f"'{declarado['definicao'].group(1)}', mas o protocolo agora "
                f"diz '{campos['percentis']}'",
                "mudou a definição? rode o medir.py de novo — o número gravado "
                "e a definição declarada têm de ser a mesma coisa",
            )
            falhas += 1
            continue
        if abs(float(gravado_p50.group(1)) - p50) > 0.5 or abs(float(gravado_p95.group(1)) - p95) > 0.5:
            _diagnostico(
                f"{nome}: o teste refaz a conta e não bate — "
                f"gravado p50={gravado_p50.group(1)} p95={gravado_p95.group(1)}; "
                f"refeito com '{campos['percentis']}': p50={p50:.1f} p95={p95:.1f}",
                "os percentis saem da definição do protocolo — confira o "
                "calcular_percentis do medir.py (o esqueleto pede para "
                "completá-lo)",
            )
            falhas += 1
        else:
            print(f"  ✅ {nome}: p50={p50:.1f} ms, p95={p95:.1f} ms — batem com "
                  f"a definição '{campos['percentis']}'")

    # ── 5. a premissa de concorrência não está vazia ─────────────────────────
    print("\n[5/5] a premissa de concorrência…")
    if campos["premissa_marcada"] and campos["premissa"]:
        print(f"  ✅ declarada por escrito: {campos['premissa']}")
    else:
        _diagnostico(
            "a premissa de concorrência não está declarada (seção 4)",
            "marque 'uma chamada por vez' ou escreva quantas chamadas "
            "simultâneas — um número de latência sem premissa de concorrência "
            "não significa nada (é a quarta pergunta da folha)",
        )
        falhas += 1

    print("-" * 62)
    if falhas:
        print(f"❌ {falhas} verificação(ões) falharam — os ❌ acima dizem o que fazer")
        return 1
    print("✅ critério do slide 27 cumprido — cole esta saída na entrega")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
