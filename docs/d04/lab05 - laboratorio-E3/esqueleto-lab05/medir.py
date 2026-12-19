# -*- coding: utf-8 -*-
r"""`medir` — uma coisa só: rodar as vinte perguntas numa origem e gravar o CSV.

Uso, da raiz do seu projeto, com os pacotes D4-05 e D4-04 descompactados
dentro dela. A camada de modelo mora no `projeto-referencia` do D4-04 e
NÃO se copia para o projeto: por isso `--referencia` entra no comando.

    python D4-05-laboratorios-E3\esqueleto-lab05\medir.py --uma-chamada --referencia D4-04-comecar-a-ao1\projeto-referencia
    python D4-05-laboratorios-E3\esqueleto-lab05\medir.py --origem local --referencia D4-04-comecar-a-ao1\projeto-referencia
    python D4-05-laboratorios-E3\esqueleto-lab05\medir.py --origem api --referencia D4-04-comecar-a-ao1\projeto-referencia
    python D4-05-laboratorios-E3\esqueleto-lab05\medir.py --origem gravado --referencia D4-04-comecar-a-ao1\projeto-referencia

A origem `api` lê DUAS variáveis do ambiente da janela, definidas ANTES
do comando: GEMINI_API_KEY (a chave, que nunca entra em arquivo do
projeto) e GEMINI_MODEL=gemini-3.5-flash-lite. O nome fixado importa: o
apelido `gemini-flash-latest` resolve hoje para um modelo que pensa antes
de responder, e as vinte perguntas por ele não cabem no bloco de aula
(medido em 29/10/2026: 42 610 ms contra 1 233 ms na mesma pergunta).
A origem `gravado` lê RESPOSTAS_GRAVADAS e GRAVACAO_USAR, do mesmo jeito.

O que ele faz, e o que ele NÃO faz:

  * chama o `cliente_llm.py` do projeto UMA vez por pergunta — o medir não
    sabe de onde a resposta veio; quem sabe é a configuração (D4-E3 slide 25).
    A latência gravada é a que a camada de modelo DECLARA: no destino gravado
    ela é a latência da máquina que produziu a gravação, e não os
    microssegundos de uma leitura de arquivo (o p50 de 0,4 ms não é medição,
    é lixo com aparência de dado);
  * grava um CSV com uma linha por medição: pergunta, origem, modelo,
    latência, tamanho da resposta e o momento;
  * NÃO inventa definição nenhuma: os percentis saem com a definição que o
    ALUNO marcou no próprio protocolo (PROTOCOLO.md, campos 3 e 4). Sem
    definição, o programa para com um diagnóstico e manda preencher — é isso
    que o torna honesto. Quem não tem protocolo preenche o
    PROTOCOLO-MINIMO.md do pacote em quinze minutos; a falta dele não trava o
    laboratório, vira nota na entrega.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

# Emojis e acentos precisam sobreviver ao console do Windows mesmo quando a
# saída é redirecionada para arquivo (o PowerShell às vezes usa cp1252 aí).
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PASTA_LAB = Path(__file__).resolve().parent
# perguntas/ e os CSV de medição moram na RAIZ do laboratório; o medir.py
# mora dentro de esqueleto/ ou solucao/ — o programa acha a raiz sozinho.
RAIZ_LAB = PASTA_LAB if (PASTA_LAB / "perguntas").is_dir() else PASTA_LAB.parent
ARQUIVO_CSV = ["pergunta", "origem", "modelo", "latencia_ms", "tamanho_resposta", "momento"]


def _achar_raiz() -> Path:
    """Sobe até achar a pasta que contém `src/` — a raiz do projeto do aluno."""
    pasta = PASTA_LAB
    for _ in range(5):
        if (pasta / "src").is_dir():
            return pasta
        pasta = pasta.parent
    return Path.cwd()


RAIZ = _achar_raiz()

# ---------------------------------------------------------------------------
# Onde está a camada de modelo (`exemplo/cliente_llm.py`)
#
# Este programa chama o cliente de modelo do PROJETO DE REFERÊNCIA, que viaja
# nos pacotes `D4-04` e `D4-09` — e não no pacote deste laboratório. Procurar
# "uma pasta chamada src" não serve: o seu projeto tem `src/`, e dentro dele
# está o SEU pacote, não o `exemplo`. Por isso a busca abaixo valida o
# ARQUIVO, e não o diretório, e cobre os lugares onde ele realmente aparece.
#
# Se nada servir, `--referencia <caminho>` resolve à mão.
# ---------------------------------------------------------------------------
_CANDIDATOS_REFERENCIA = (
    RAIZ / "src",
    PASTA_LAB / "src",
    PASTA_LAB.parent / "src",
    Path.cwd() / "src",
    PASTA_LAB.parent / "projeto-referencia" / "src",
    PASTA_LAB.parents[1] / "projeto-referencia" / "src",
    Path.cwd() / "projeto-referencia" / "src",
    Path.cwd().parent / "projeto-referencia" / "src",
)


def _achar_referencia(indicada: str = "") -> Path | None:
    """A pasta `src` que contém `exemplo/cliente_llm.py`, ou None."""
    if indicada:
        pasta = Path(indicada).expanduser().resolve()
        for tentativa in (pasta, pasta / "src", pasta / "projeto-referencia" / "src"):
            if (tentativa / "exemplo" / "cliente_llm.py").is_file():
                return tentativa
        return None
    for candidato in _CANDIDATOS_REFERENCIA:
        if (candidato / "exemplo" / "cliente_llm.py").is_file():
            return candidato
    return None


# A indicação pela linha de comando é lida antes do argparse porque o
# `import` precisa dela — e o argparse só corre dentro de main().
_INDICADA = ""
for _i, _arg in enumerate(sys.argv):
    if _arg == "--referencia" and _i + 1 < len(sys.argv):
        _INDICADA = sys.argv[_i + 1]
    elif _arg.startswith("--referencia="):
        _INDICADA = _arg.split("=", 1)[1]

_REFERENCIA = _achar_referencia(_INDICADA)
if _REFERENCIA is None:
    print("❌ não achei a camada de modelo do projeto de referência")
    print("   (o arquivo exemplo/cliente_llm.py). Procurei em:")
    for _candidato in _CANDIDATOS_REFERENCIA:
        print(f"     {_candidato}")
    print("   o que fazer: descompacte o `projeto-referencia` do pacote D4-04")
    print("   (ou D4-09) e aponte-o: --referencia <caminho-do-projeto-referencia>")
    raise SystemExit(2)
sys.path.insert(0, str(_REFERENCIA))

import os  # noqa: E402 — depois do caminho, porque é configuração de execução

os.environ.setdefault("MODELO_URL", "http://localhost:11434/v1")
os.environ.setdefault("MODELO_NOME", "qwen2.5:3b-instruct-q4_K_M")

from exemplo.cliente_llm import chamar  # noqa: E402


def _erro(o_que: str, o_que_fazer: str) -> int:
    """A única saída por erro do programa — diz o que houve e o que fazer."""
    print(f"  ❌ {o_que}")
    print(f"     o que fazer: {o_que_fazer}")
    return 2


# ── o protocolo do aluno — lido, nunca inventado ─────────────────────────────


def _ler_protocolo(caminho: Path) -> dict:
    """Extrai os quatro campos do PROTOCOLO.md preenchido.

    A marcação é uma lista de caixas (`- [x]`) por seção — o mesmo formato do
    PROTOCOLO-MINIMO.md. Devolve um dicionário com o que o medir usa; os
    campos que faltam voltam como cadeia vazia, e o chamador decide parar.
    """
    texto = caminho.read_text(encoding="utf-8", errors="replace")
    secoes = {}
    partes = re.split(r"^## ", texto, flags=re.MULTILINE)
    for parte in partes:
        titulo = parte.splitlines()[0].strip()
        numero = titulo.split(".", 1)[0]
        if numero in {"1", "2", "3", "4"}:
            secoes[numero] = parte
    def pegar(numero: str, palavra: str) -> bool:
        secao = secoes.get(numero, "")
        for linha in secao.splitlines():
            limpa = linha.strip().lower()
            if limpa.startswith("- [x]") and palavra in limpa:
                return True
        return False

    unidade = next(
        (u for u in ("tokens", "requisições", "horas de máquina") if pegar("1", u)), ""
    )
    latencia_inclui = ", ".join(
        termo
        for termo, marca in (
            ("só a chamada", "só a chamada"),
            ("validação da entrada", "validação da entrada"),
            ("espera na fila", "espera na fila"),
        )
        if pegar("2", marca)
    )
    if pegar("3", "interpolado"):
        percentis = "interpolado"
    elif pegar("3", "vizinho"):
        percentis = "vizinho"
    else:
        percentis = ""
    if pegar("4", "uma chamada por vez"):
        premissa = "1 chamada por vez"
    elif pegar("4", "simultâneas"):
        numero = re.search(r"quantas\? *(\S+)", secoes.get("4", ""))
        premissa = f"{numero.group(1)} chamadas simultâneas" if numero else "simultâneas (sem número)"
    else:
        premissa = ""
    return {
        "unidade": unidade,
        "latencia": latencia_inclui,
        "percentis": percentis,
        "premissa": premissa,
    }


def calcular_percentis(valores: list[float], metodo: str) -> tuple[float, float]:
    """p50 e p95 conforme a definição declarada no protocolo (campo 3).

    As duas definições são honestas e dão números diferentes sobre a mesma
    amostra — o que não é honesto é calcular de um jeito e não dizer qual.
    """
    if metodo == "interpolado":
        faixas = statistics.quantiles(valores, n=100, method="inclusive")
        return faixas[49], faixas[94]
    ordenados = sorted(valores)
    p50 = ordenados[math.ceil(0.50 * len(ordenados)) - 1]
    p95 = ordenados[math.ceil(0.95 * len(ordenados)) - 1]
    return p50, p95


# ── a medição ────────────────────────────────────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(description="Mede as vinte perguntas em uma origem.")
    parser.add_argument("--origem", default="", choices=["", "local", "api", "gravado"],
                        help="local, api ou gravado (obrigatório, exceto com --uma-chamada)")
    parser.add_argument("--uma-chamada", action="store_true",
                        help="faz UMA chamada ao modelo e imprime a resposta — "
                             "a conferência de caminho do item 2 do slide 27. "
                             "Não lê protocolo nem grava CSV")
    parser.add_argument("--perguntas", default=str(RAIZ_LAB / "perguntas" / "perguntas.csv"))
    parser.add_argument("--protocolo", default="")
    parser.add_argument("--referencia", default="",
                        help="pasta do projeto-referencia (D4-04/D4-09), "
                             "se o programa não o achar sozinho")
    parser.add_argument("--saida", default="")
    args = parser.parse_args()

    if args.uma_chamada:
        origem = args.origem or "local"
        os.environ["MODELO_ORIGEM"] = origem
        print(f"Uma chamada de conferência — origem {origem}")
        print(f"camada de modelo: {_REFERENCIA}")
        print("-" * 62)
        # A pergunta é a PRIMEIRA do pacote, e não uma frase inventada aqui:
        # assim a rota `gravado` também responde — a gravação é indexada pelas
        # vinte perguntas do arquivo.
        pergunta = "Responda em uma frase: o que é revisão preventiva?"
        arquivo_perguntas = Path(args.perguntas)
        if arquivo_perguntas.exists():
            with arquivo_perguntas.open(encoding="utf-8") as arquivo:
                primeira = next(csv.DictReader(arquivo), None)
            if primeira and primeira.get("pergunta"):
                pergunta = primeira["pergunta"]
        print(f"  pergunta : {pergunta}")
        try:
            resposta = chamar(pergunta)
        except Exception as erro:  # noqa: BLE001 — diagnóstico, não relatório de falha
            return _erro(
                f"a chamada ao modelo falhou: {erro}",
                "origem local: o serviço do modelo está de pé E com o modelo "
                "baixado? (`docker compose -f infra/docker-compose.completo.yml "
                "ps` e `… exec modelo ollama list`). origem api: a "
                "GEMINI_API_KEY está no ambiente DESTA janela?",
            )
        print(f"  origem   : {resposta.origem}")
        print(f"  modelo   : {resposta.modelo}")
        print(f"  latência : {resposta.latencia_ms} ms")
        print(f"  resposta : {resposta.texto.strip()[:300]}")
        print("-" * 62)
        print("✅ o caminho até o modelo funciona — agora meça as vinte perguntas")
        return 0

    if not args.origem:
        return _erro(
            "falta dizer a origem",
            "use --origem local, --origem api ou --origem gravado "
            "(ou --uma-chamada, para só conferir o caminho)",
        )

    print(f"Medição do Laboratório 05 — origem {args.origem}")
    print("aviso de tempo: vinte perguntas em um modelo local de 3 bilhões em "
          "processador comum levam alguns minutos. Não interrompa.")
    print("-" * 62)

    # O protocolo vem antes da primeira chamada: sem definição declarada,
    # medir seria inventar — e o inventado não serve ao item 5 do slide 27.
    protocolo = Path(args.protocolo) if args.protocolo else None
    if protocolo is None:
        for candidato in (RAIZ / "PROTOCOLO.md", RAIZ_LAB / "PROTOCOLO.md", Path.cwd() / "PROTOCOLO.md"):
            if candidato.exists():
                protocolo = candidato
                break
    if protocolo is None or not protocolo.exists():
        return _erro(
            "não achei o PROTOCOLO.md preenchido",
            "copie o PROTOCOLO-MINIMO.md do pacote para a raiz do seu projeto "
            "com o nome PROTOCOLO.md e marque os quatro campos (15 min) — os "
            "percentis saem com a SUA definição, não com a minha",
        )
    campos = _ler_protocolo(protocolo)
    if not campos["unidade"] or not campos["latencia"]:
        return _erro(
            "o protocolo tem campo sem marcação (unidade de custo ou "
            "composição da latência)",
            "abra o PROTOCOLO.md e marque as seções 1 e 2 — o teste confere os "
            "quatro campos",
        )
    if not campos["percentis"]:
        return _erro(
            "o protocolo não diz COMO calcular p50 e p95 (seção 3)",
            "marque UMA das duas caixas da seção 3 (interpolado ou vizinho "
            "mais próximo por posto) — os percentis são calculados com a "
            "definição que você declarou, palavra por palavra",
        )
    if not campos["premissa"] or campos["premissa"].startswith("simultâneas"):
        return _erro(
            "o protocolo não declara a premissa de concorrência (seção 4), "
            "ou a marcou sem dizer quantas",
            "marque 'uma chamada por vez' ou escreva o número de chamadas "
            "simultâneas — um número de latência sem premissa de concorrência "
            "não significa nada",
        )
    if campos["premissa"] != "1 chamada por vez":
        return _erro(
            f"o protocolo declara '{campos['premissa']}', mas esta versão do "
            "medir chama UMA pergunta por vez",
            "ou ajuste a premissa do protocolo para 'uma chamada por vez', ou "
            "conduza as chamadas simultâneas à mão e declare isso na entrega — "
            "a premissa declarada e o que o programa faz têm de ser a mesma coisa",
        )
    print(f"protocolo: {protocolo} — {campos}")

    arquivo_perguntas = Path(args.perguntas)
    if not arquivo_perguntas.exists():
        return _erro(
            f"não achei {arquivo_perguntas}",
            "as vinte perguntas vêm no pacote (perguntas/perguntas.csv); confira "
            "o caminho",
        )
    perguntas = list(csv.DictReader(arquivo_perguntas.open(encoding="utf-8")))
    if len(perguntas) != 20:
        return _erro(
            f"esperava vinte perguntas, achei {len(perguntas)}",
            "o pacote traz vinte; se você acrescentou as suas, atualize a "
            "contagem na folha de observação",
        )

    os.environ["MODELO_ORIGEM"] = args.origem
    if args.origem == "api" and not os.environ.get("GEMINI_API_KEY", "").strip():
        return _erro(
            "origem api sem GEMINI_API_KEY no ambiente",
            "exporte a chave no ambiente do comando (nunca num arquivo dentro "
            "do projeto) e rode de novo",
        )
    if args.origem == "gravado" and not os.environ.get("RESPOSTAS_GRAVADAS", "").strip():
        return _erro(
            "origem gravado sem RESPOSTAS_GRAVADAS no ambiente",
            "aponte a variável para o respostas-gravadas.json do pacote — o "
            "caminho completo, entre aspas se tiver espaço",
        )

    saida = Path(args.saida) if args.saida else RAIZ_LAB / f"medicoes-{args.origem}.csv"
    linhas: list[dict] = []
    try:
        for pergunta in perguntas:
            momento = datetime.now().astimezone().isoformat(timespec="seconds")
            resposta = chamar(pergunta["pergunta"])
            linhas.append({
                "pergunta": pergunta["id"],
                "origem": resposta.origem,
                "modelo": resposta.modelo,
                "latencia_ms": resposta.latencia_ms,
                "tamanho_resposta": len(resposta.texto),
                "momento": momento,
            })
            print(f"  {pergunta['id']}  {resposta.latencia_ms:>6} ms  "
                  f"{len(resposta.texto):>4} caracteres  ({resposta.origem})")
    except RuntimeError as erro:
        return _erro(str(erro), "a mensagem acima diz a variável que falta ou "
                                "o caminho que não confere")
    except Exception as erro:  # noqa: BLE001 — diagnóstico, não relatório de falha
        return _erro(
            f"a chamada ao modelo falhou: {erro}",
            "origem local: o serviço do modelo está de pé? (docker compose ps) "
            "origem api: confira a chave e o limite de taxa; espere um minuto "
            "e rode de novo",
        )

    valores = [linha["latencia_ms"] for linha in linhas]
    p50, p95 = calcular_percentis(valores, campos["percentis"])

    with saida.open("w", encoding="utf-8", newline="") as arquivo:
        arquivo.write(f"# origem: {args.origem} | medido em: {datetime.now().astimezone().isoformat(timespec='seconds')}\n")
        arquivo.write(f"# protocolo: unidade={campos['unidade']} | latencia inclui: "
                      f"{campos['latencia']} | percentis={campos['percentis']} | "
                      f"premissa={campos['premissa']}\n")
        escritor = csv.DictWriter(arquivo, fieldnames=ARQUIVO_CSV)
        escritor.writeheader()
        escritor.writerows(linhas)
        arquivo.write(f"# p50={p50:.1f} ms | p95={p95:.1f} ms | definicao={campos['percentis']}\n")

    print("-" * 62)
    print(f"✅ vinte medições gravadas em {saida.name} "
          f"({sum(1 for _ in linhas)} chamadas feitas)")
    print(f"   p50 = {p50:.1f} ms    p95 = {p95:.1f} ms    "
          f"(definição: {campos['percentis']}; premissa: {campos['premissa']})")
    print("   repita com --origem api e rode o teste-lab05.py da pasta do laboratório")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
