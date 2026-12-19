# -*- coding: utf-8 -*-
"""O teste do Laboratório 06 — o mesmo nas três camadas de apoio.

O critério do slide 21 (a rota de saúde respondendo em aba anônima no
provedor) é literal e depende de conta publicada — o que o teste de pacote
NÃO faz. O que ele prova é o que torna o critério alcançável (slide 19):

  1. o `.env` NÃO está a caminho do repositório — é a última porta antes do
     `git push`, porque segredo enviado não se desfaz apagando o arquivo:
     ele fica no histórico, e a saída passa a ser trocar as credenciais;
  2. o servidor.py existe e tem as duas linhas do slide 19: endereço que
     aceita conexão de qualquer origem, e porta que vem do ambiente com
     valor de reserva;
  3. a imagem de publicação constrói;
  4. o container sobe LENDO A PORTA DO AMBIENTE — o teste roda duas vezes,
     em portas diferentes, e a rota de saúde responde nas duas;
  5. se a rota não responde de fora do container, o teste dá O NOME do erro
     (endereço preso a 127.0.0.1), porque a mensagem crua não diz.

Códigos de saída: 0 passou; 1 falhou; 2 não foi possível verificar — o
estado não permitiu testar (o Docker não respondeu, falta estrutura no
projeto ou falta preencher o arquivo de variáveis). O ℹ ou ⚠ impresso
acima diz QUAL dos três, e nenhum deles quer dizer que o seu arquivo
está errado.

Uso, da raiz do projeto:
      python caminho/para/lab-06/teste-lab06.py
Entrega: python caminho/para/lab-06/teste-lab06.py > saida-lab06.txt

AVISO DE TEMPO: construir a imagem leva de dezenas de segundos a minutos.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import HTTPError, URLError, urlopen

for canal in (sys.stdout, sys.stderr):
    if hasattr(canal, "reconfigure"):
        canal.reconfigure(encoding="utf-8", errors="replace")

ESPERA_MAXIMA_S = 90
PORTAS_DE_PROVA = (8431, 8457)


def _rodar(args: list[str], timeout: int = 600) -> tuple[int, str]:
    try:
        feito = subprocess.run(
            args, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout,
        )
        return feito.returncode, (feito.stdout + feito.stderr)
    except FileNotFoundError:
        return 127, f"comando não encontrado: {args[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"tempo esgotado ({timeout} s)"


def _diagnostico(o_que: str, o_que_fazer: str) -> None:
    print(f"  ❌ {o_que}")
    print(f"     o que fazer: {o_que_fazer}")


def _ultima_linha(saida: str) -> str:
    linhas = saida.strip().splitlines()
    return linhas[-1] if linhas else ""


def _linhas_de_erro(saida: str, quantas: int = 8) -> str:
    """As linhas que explicam a falha — nunca só a última.

    O Docker fecha o relatório de construção com um link ("View build
    details…"). Quem imprime a ÚLTIMA linha imprime o link e esconde o erro,
    exatamente quando ele é mais necessário. Esta função prefere as linhas
    que o próprio Docker marca como erro e, se não houver nenhuma, devolve as
    últimas linhas úteis — descartando o link.
    """
    uteis = [linha.rstrip() for linha in saida.splitlines()
             if linha.strip() and "View build details" not in linha]
    marcadas = [linha for linha in uteis
                if "ERROR" in linha
                or "error:" in linha.lower()
                or "failed to" in linha.lower()]
    escolhidas = (marcadas or uteis)[-quantas:]
    return "\n".join("  " + linha for linha in escolhidas)


def _resumo_do_pytest(saida: str) -> str:
    """A linha de contagem do pytest — que não é a última da saída.

    O pytest 9 com `-q` não imprime "N passed", e muitos projetos carregam
    `-q` no próprio `pyproject.toml`; depois do resumo ainda saem linhas de
    aviso. Por isso a contagem se procura pelo conteúdo, e de baixo para
    cima.
    """
    for linha in reversed([l.strip() for l in saida.splitlines() if l.strip()]):
        if "passed" in linha or "failed" in linha or " error" in linha:
            return linha.strip("= ")
    return _ultima_linha(saida)


def _pedir(url: str, timeout: int = 10) -> tuple[int, str]:
    try:
        with urlopen(url, timeout=timeout) as resposta:
            return resposta.status, resposta.read().decode("utf-8", errors="replace")
    except HTTPError as erro:
        return erro.code, erro.read().decode("utf-8", errors="replace")
    except (URLError, OSError) as erro:
        return 0, str(erro)


def main() -> int:
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()

    # Este teste espera a PASTA do projeto. Arquivo quer dizer, quase
    # sempre, que a pessoa quis o teste de outro laboratório.
    if raiz.is_file():
        print("ℹ  o argumento é um ARQUIVO, e este teste espera a PASTA do projeto:")
        print(f"     {raiz}")
        print()
        print("   Este é o teste do laboratório 06 (a minha API no ar).")
        print("   Os testes da disciplina, e o argumento de cada um:")
        print("     laboratório 01   python teste-lab01.py <pasta do projeto>")
        print("     laboratório 02   python teste-lab02.py infra/<arquivo-de-orquestracao>.yml")
        print("     laboratório 03   python teste-lab03.py")
        print("     laboratório 04   python teste-lab04.py infra/<arquivo-de-orquestracao>.yml")
        print("     laboratório 05   python teste-lab05.py")
        print("     laboratório 06   python teste-lab06.py <pasta do projeto>")
        return 2

    servidor = raiz / "servidor.py"
    imagem = raiz / "Dockerfile"
    print("Verificação do Laboratório 06 — a minha API no ar (a parte local do critério)")
    print(f"projeto: {raiz}")
    print("aviso de tempo: construir a imagem leva de dezenas de segundos a minutos.")
    print("-" * 62)

    if not servidor.exists() or not imagem.exists():
        print("⚠️  não foi possível verificar — falta estrutura")
        _diagnostico(
            "não achei servidor.py e/ou Dockerfile na raiz do projeto",
            "copie os dois do esqueleto para a raiz do projeto (ao lado de src/ "
            "e api/) e complete as marcações ┌ PREENCHER ┐",
        )
        return 2

    codigo, saida = _rodar(["docker", "version", "--format", "{{.Server.Version}}"])
    if codigo != 0:
        print("⚠️  o Docker não respondeu — não foi possível verificar (não é um erro do seu arquivo)")
        _diagnostico(
            "Docker ausente ou parado",
            "instale o motor (ver As três rotas, do pacote de abertura) e rode de novo",
        )
        return 2

    falhas = 0

    # ── 1. o segredo a caminho do repositório ────────────────────────────────
    # Esta conferência vem ANTES das outras de propósito: publicar é o momento
    # em que o projeto deixa de ser só do aluno, e um `.env` enviado ao
    # repositório não se desfaz apagando o arquivo — ele fica no histórico. O
    # teste é a última porta antes do `git push`.
    print("\n[1/5] o .env a caminho do repositório…")
    gitignore = raiz / ".gitignore"
    rastreados = ""
    codigo_git, saida_git = _rodar(
        ["git", "-C", str(raiz), "ls-files"], timeout=60)
    if codigo_git == 0:
        rastreados = saida_git
    vazados = [nome for nome in (".env", "infra/.env")
               if nome in rastreados.splitlines()]
    if vazados:
        _diagnostico(
            "o Git já está levando " + " e ".join(vazados)
            + " para o repositório",
            "tire do índice com `git rm --cached " + " ".join(vazados)
            + "`, ponha o .gitignore do esqueleto na raiz e confirme com "
            "`git status`. Se este arquivo JÁ foi enviado, apagá-lo não "
            "basta — ele fica no histórico: TROQUE a senha do banco e as "
            "chaves antes de seguir",
        )
        falhas += 1
    elif not gitignore.exists():
        _diagnostico(
            "não achei o .gitignore na raiz do projeto",
            "copie o esqueleto/.gitignore para a raiz ANTES do primeiro "
            "`git add .` — no plano gratuito o repositório costuma ser "
            "público, e o .env leva a senha do seu banco e as suas chaves",
        )
        falhas += 1
    elif ".env" not in gitignore.read_text(encoding="utf-8", errors="replace"):
        _diagnostico(
            "o .gitignore da raiz não exclui o .env",
            "acrescente as linhas `.env` e `infra/.env` — é o arquivo que "
            "carrega a senha do banco e as suas chaves",
        )
        falhas += 1
    else:
        print("  ✅ o .gitignore exclui o .env" + (
            ", e o Git não está levando nenhum" if codigo_git == 0
            else " (ainda não há repositório Git aqui — confira o `git status` "
                 "antes do primeiro envio)"))

    # ── 2. as duas linhas do slide 19, no arquivo ────────────────────────────
    print("\n[2/5] as duas linhas do slide 19 no servidor.py…")
    texto = servidor.read_text(encoding="utf-8", errors="replace")
    if "0.0.0.0" not in texto:
        _diagnostico(
            "o endereço não aceita conexão de qualquer origem",
            "host=\"0.0.0.0\" — não 127.0.0.1: quem chama está FORA do container "
            "(slide 19, copiado linha por linha)",
        )
        falhas += 1
    elif not re.search(r"os\.environ\.get\(\s*[\"']PORT[\"']", texto):
        _diagnostico(
            "a porta não vem do ambiente",
            "port=int(os.environ.get(\"PORT\") or 8000) — cada provedor escolhe "
            "a sua porta e informa por variável",
        )
        falhas += 1
    elif re.search(r"os\.environ\.get\(\s*[\"']PORT[\"']\s*,", texto):
        _diagnostico(
            "a reserva da porta está no segundo argumento do get, onde ela nunca "
            "é alcançada",
            "provedor que define PORT vazia entrega cadeia VAZIA, e não ausente: "
            "o segundo argumento não vale, int(\"\") levanta ValueError e o "
            "processo morre na partida, longe. Escreva "
            "port=int(os.environ.get(\"PORT\") or 8000)",
        )
        falhas += 1
    else:
        print("  ✅ endereço de qualquer origem + porta do ambiente com reserva")

    # ── 3. a imagem de publicação constrói ───────────────────────────────────
    print("\n[3/5] construindo a imagem de publicação (lab06-prova)…")
    codigo, saida = _rodar(["docker", "build", "-t", "lab06-prova", str(raiz)])
    if codigo != 0:
        # O `COPY` que falha nomeia a pasta que falta, mas a mensagem do Docker
        # não diz de onde ela deveria ter vindo — e são três pastas, cada uma
        # nascida num laboratório diferente. Traduzir aqui poupa a caçada.
        faltando = {
            "/scripts": "a pasta `scripts/` não existe na raiz do projeto. Ela "
                        "nasce na AO1 (o `verifica_stack.py`) e a imagem a leva "
                        "para que o verificador responda de dentro do conjunto",
            "/api": "a pasta `api/` não existe na raiz do projeto. Ela nasce no "
                    "laboratório 04",
            "/src": "a pasta `src/` não existe na raiz do projeto — o teste está "
                    "apontando para a pasta errada?",
        }
        nomeado = next((texto for alvo, texto in faltando.items()
                        if f'"{alvo}": not found' in saida), "")
        _diagnostico(
            "a imagem não construiu",
            nomeado or "leia a primeira linha de erro abaixo",
        )
        print(_linhas_de_erro(saida))
        return 1
    print("  ✅ a imagem constrói")

    # ── 4. o container sobe LENDO A PORTA DO AMBIENTE, duas vezes ────────────
    containers: list[str] = []
    for indice, porta in enumerate(PORTAS_DE_PROVA, start=4):
        nome = f"lab06-prova-{porta}"
        print(f"\n[{indice}/5] subindo com PORT={porta} e consultando a rota de saúde…")
        _rodar(["docker", "rm", "-f", nome], timeout=60)
        codigo, saida = _rodar([
            "docker", "run", "-d", "--name", nome,
            "-p", f"{porta}:{porta}",
            "-e", f"PORT={porta}",
            "lab06-prova",
        ])
        if codigo != 0:
            _diagnostico("o container não subiu", "leia a linha de erro abaixo")
            print("  " + _ultima_linha(saida))
            return 1
        containers.append(nome)
        inicio = time.monotonic()
        codigo_health, corpo = 0, ""
        while time.monotonic() - inicio < ESPERA_MAXIMA_S:
            codigo_health, corpo = _pedir(f"http://localhost:{porta}/health")
            if codigo_health == 200:
                break
            time.sleep(2)
        if codigo_health != 200:
            registros, _ = _rodar(["docker", "logs", nome], timeout=60)
            if "127.0.0.1" in texto.replace(" ", "") or "localhost" in registros:
                _diagnostico(
                    "a rota de saúde não responde DE FORA do container",
                    "o erro tem nome: o servidor está preso ao endereço LOCAL "
                    "(127.0.0.1) e escuta só a interface interna do container — "
                    "de fora, toda conexão é recusada, e o serviço 'parece no "
                    "ar' nos registros. O endereço é 0.0.0.0 (slide 19)",
                )
            else:
                _diagnostico(
                    f"a rota /health não respondeu na porta {porta}",
                    "o servidor.py é o comando da imagem (CMD [\"python\", "
                    "\"servidor.py\"]) e lê a PORT do ambiente? os registros "
                    "abaixo dizem o que aconteceu na subida",
                )
                print("  " + _ultima_linha(registros))
            return 1
        print(f"  ✅ /health respondeu de fora do container na porta {porta}")
        try:
            corpo_json = json.loads(corpo)
            print(f"     (pronto={corpo_json.get('pronto')} — o banco pode estar "
                  "longe ou ausente aqui; o que o teste prova é o serviço "
                  "respondendo na porta que veio do ambiente)")
        except ValueError:
            pass
    print(f"  ✅ as duas portas ({', '.join(str(p) for p in PORTAS_DE_PROVA)}) "
          "vieram do ambiente — nada fixado no código")

    print("-" * 62)
    if falhas:
        print(f"❌ {falhas} verificação(ões) falharam — os ❌ acima dizem o que fazer")
        return 1
    print("✅ a parte local do critério está cumprida; a prova final é SUA: "
          "publique pelo roteiro escolhido e abra a rota de saúde numa aba "
          "anônima (slide 21)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    finally:
        # A desmontagem fica aqui, e não no fim do caminho feliz (lição do
        # laboratório 02). Remove os containers de prova; a imagem fica para
        # a próxima rodada do teste e sai com `docker rmi lab06-prova`.
        for nome in [f"lab06-prova-{p}" for p in PORTAS_DE_PROVA]:
            _rodar(["docker", "rm", "-f", nome], timeout=60)
