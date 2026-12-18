# -*- coding: utf-8 -*-
"""O teste do Laboratório 04 — o mesmo nas três camadas de apoio.

Conferência do critério do slide 9 (palavra por palavra):
  a API sobe dentro do stack, responde na rota de decisão com um caso do
  domínio, E a rota de saúde acusa corretamente o banco fora do ar quando
  ele é derrubado.

A segunda metade é a que vale (nota do professor do slide 9) e é o que este
teste prova na prática: ele derruba o serviço do banco, mede em quantos
segundos a rota de saúde admite a queda, confere que SÓ o banco mudou de
estado, sobe o banco de volta e confere que o estado volta. Um teste que só
conferisse que a rota responde 200 aprovaria exatamente a rota que o slide 7
chama de "mais um sintoma".

O tempo medido no passo 4 é o número que o segundo sábado usa (slide 10,
segunda pergunta da folha) — por isso ele é impresso com destaque.

Códigos de saída: 0 passou; 1 falhou; 2 não foi possível verificar — o
estado não permitiu testar (o Docker não respondeu, falta estrutura no
projeto ou falta preencher o arquivo de variáveis). O ℹ ou ⚠ impresso
acima diz QUAL dos três, e nenhum deles quer dizer que o seu arquivo
está errado.

Uso, da raiz do projeto:
      python caminho/para/lab-04/teste-lab04.py infra/docker-compose.completo.yml
Entrega: python caminho/para/lab-04/teste-lab04.py infra/… > saida-lab04.txt

AVISO DE TEMPO: construir a imagem e esperar o banco aceitar conexão leva de
dezenas de segundos a alguns minutos. O teste avisa a cada etapa — não o
interrompa.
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

ESPERA_MAXIMA_S = 240
CASO_DO_DOMINIO = {"texto": "Ruído metálico ao frear e luz de freio acesa no painel.", "prioridade": 2}


def _rodar(args: list[str], timeout: int = 600) -> tuple[int, str]:
    """Executa um comando e devolve (código, saída). Nunca levanta exceção."""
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


def _pedir(url: str, corpo: dict | None = None, timeout: int = 10) -> tuple[int, str]:
    """GET ou POST HTTP; devolve (código, corpo). Erro de rede vira (0, mensagem)."""
    dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    cabecalhos = {"Content-Type": "application/json"} if dados else {}
    try:
        with urlopen(urllib_request(url, dados, cabecalhos), timeout=timeout) as resposta:
            return resposta.status, resposta.read().decode("utf-8", errors="replace")
    except HTTPError as erro:
        return erro.code, erro.read().decode("utf-8", errors="replace")
    except (URLError, OSError) as erro:
        return 0, str(erro)


def urllib_request(url: str, dados: bytes | None, cabecalhos: dict):
    from urllib.request import Request
    return Request(url, data=dados, headers=cabecalhos)


def _porta_da_api(arquivo: Path) -> int:
    """A porta publicada no compose (${API_PORT:-8000} → 8000)."""
    texto = arquivo.read_text(encoding="utf-8", errors="replace")
    mapeamento = re.search(r'-\s*"?\$\{API_PORT:-(\d+)\}:8000', texto)
    return int(mapeamento.group(1)) if mapeamento else 8000


def _health(porta: int) -> dict | None:
    codigo, corpo = _pedir(f"http://localhost:{porta}/health")
    if codigo != 200:
        return None
    try:
        return json.loads(corpo)
    except ValueError:
        return None


def _erro_nomeado(arquivo: Path) -> str | None:
    """O erro que a nota do professor manda nomear em voz alta.

    A rota de saúde captura a exceção e traduz em estado (é o trabalho dela,
    slide 7) — então a mensagem crua do driver NEM APARECE nos registros, e
    o sintoma fica mudo: o banco saudável, a API de pé, e 'banco: falhou' na
    rota. O teste nomeia o erro pela assinatura: o compose apontando
    BANCO_URL para localhost/127.0.0.1. Custa quinze minutos a quem cai nele
    sem o nome.
    """
    texto = arquivo.read_text(encoding="utf-8", errors="replace")
    if re.search(r"BANCO_URL:\s*.*@(localhost|127\.0\.0\.1)", texto):
        return ("BANCO apontado para o endereço LOCAL (localhost/127.0.0.1) em vez "
                "do NOME DO SERVIÇO — dentro do container da API, localhost é o "
                "próprio container; troque o endereço do banco por `banco` no "
                "compose")
    _, logs = _rodar(
        ["docker", "compose", "-f", str(arquivo), "logs", "api"], timeout=60
    )
    if re.search(r"127\.0\.0\.1|localhost", logs) and re.search(
        r"connection refused|conexão recusada|Connection refused", logs, re.IGNORECASE
    ):
        return ("BANCO apontado para o endereço LOCAL (localhost/127.0.0.1) em vez "
                "do NOME DO SERVIÇO — dentro do container da API, localhost é o "
                "próprio container; troque o endereço do banco por `banco` no "
                "compose")
    return None


def _api_morreu(arquivo: Path) -> str | None:
    """A api subiu e MORREU? Devolve a última linha do registro dela.

    É a causa número um de "a rota /health não respondeu", e a que o aluno
    menos adivinha: o `CMD` da imagem ainda é o do laboratório 01 — imprime
    uma linha e termina. Container que termina não abre porta nenhuma, e a
    mensagem de rede não fala disso.
    """
    codigo, saida = _rodar(
        ["docker", "compose", "-f", str(arquivo), "ps", "-a", "--format", "{{.Service}} {{.State}}"],
        timeout=60,
    )
    if codigo != 0:
        return None
    for linha in saida.splitlines():
        partes = linha.split()
        if len(partes) >= 2 and partes[0] == "api" and partes[1] != "running":
            _, registro = _rodar(
                ["docker", "compose", "-f", str(arquivo), "logs", "--tail", "3", "api"],
                timeout=60,
            )
            ultima = _ultima_linha(registro)
            return f"estado do serviço `api`: {partes[1]}" + (f" · último registro: {ultima}" if ultima else "")
    return None


def _variaveis_exigidas(texto_compose: str) -> list[str]:
    """As variáveis que o compose lê do ambiente, na ordem em que aparecem."""
    vistas: list[str] = []
    # Variável com valor padrão escrito no arquivo (`${VAR:-padrão}`) NÃO
    # é exigida: o Compose resolve sozinho, e cobrá-la no .env manda o
    # aluno preencher o que o arquivo dele já resolveu.
    for nome, padrao in re.findall(r"\$\{(\w+)(:-[^}]*)?\}", texto_compose):
        if not padrao and nome not in vistas:
            vistas.append(nome)
    return vistas


# ---------------------------------------------------------------------------
# De onde vem o valor de cada variável que o aluno precisa preencher.
#
# Dizer "preencha BANCO_URL" não ajuda quem ainda não criou a conta: o valor
# não se inventa, ele se copia do painel de um provedor que a pessoa precisa
# escolher primeiro. Cada linha abaixo diz ONDE, e nomeia o documento.
# ---------------------------------------------------------------------------
_DE_ONDE_VEM = {
    "BANCO_URL": [
        "esta é a linha de conexão do banco GERENCIADO (perfil leve): ela se",
        "copia do painel do provedor, e começa com postgresql://",
        "Se você ainda não tem o banco:",
        "  1. o documento 'O mapa do gratuito', seção 2, lista as três opções",
        "     sem cartão e diz qual escolher — e a seção 'Onde se faz cada",
        "     cadastro' dá o endereço;",
        "  2. o documento 'Como criar as contas' tem o passo a passo.",
        "  Os dois viajam no pacote de abertura (D4-00).",
        "Se o seu perfil é o COMPLETO, você não precisa desta variável — use",
        "o arquivo do perfil completo, e preencha POSTGRES_PASSWORD.",
    ],
    "POSTGRES_PASSWORD": [
        "esta é a senha do banco em CONTAINER (perfil completo), e quem a",
        "escolhe é você — não há painel nem provedor. Use letras e números:",
        "ela entra dentro de uma URL, e caractere como @ : / # quebra o",
        "endereço, com um erro que não menciona a senha.",
    ],
    "OBJETOS_URL": [
        "o endereço do armazenamento de objetos. No perfil COMPLETO é o nome",
        "do serviço do próprio conjunto; no LEVE, a rota compatível com S3 do",
        "seu provedor — 'O mapa do gratuito', seção 3, lista as opções.",
    ],
    "GEMINI_API_KEY": [
        "a chave do modelo por API, criada por você em aistudio.google.com",
        "('O mapa do gratuito', seção 5, opção 3). Ela nunca vai para arquivo",
        "versionado: vive no .env, que fica fora do repositório.",
    ],
}


def _dizer_de_onde_vem(nomes: list[str]) -> None:
    """Imprime, para cada variável vazia reconhecida, de onde o valor vem."""
    for nome in nomes:
        linhas = _DE_ONDE_VEM.get(nome)
        if not linhas:
            continue
        print()
        print(f"  sobre a {nome}:")
        for linha in linhas:
            print(f"     {linha}")


def _vazias_no_env(caminho_env: Path, exigidas: list[str]) -> list[str]:
    """Quais das exigidas estão AUSENTES ou com valor vazio no .env.

    Vazia e ausente dão no mesmo resultado e por isso são tratadas juntas: o
    Compose entrega `POSTGRES_PASSWORD=` ao container do banco como uma senha
    vazia, e a imagem do PostgreSQL recusa subir sem senha (a armadilha que o
    laboratório 02 pagou para conhecer).
    """
    valores: dict[str, str] = {}
    for linha in caminho_env.read_text(encoding="utf-8", errors="replace").splitlines():
        limpa = linha.strip()
        if limpa and not limpa.startswith("#") and "=" in limpa:
            nome, _, valor = limpa.partition("=")
            valores[nome.strip()] = valor.strip()
    return [n for n in exigidas if not valores.get(n)]


def _esperar(porta: int, quer_pronto: bool, limite_s: int, arquivo: Path | None = None) -> tuple[bool, float]:
    """Espera a rota de saúde chegar ao estado pedido; devolve (chegou, segundos).

    Com `arquivo`, sai CEDO quando o erro nomeado (banco no endereço local)
    aparece — não há por que deixar quem caiu nele esperar o limite inteiro
    por um diagnóstico que a assinatura já entrega.
    """
    inicio = time.monotonic()
    while time.monotonic() - inicio < limite_s:
        estado = _health(porta)
        if estado is not None and estado.get("pronto") is quer_pronto:
            return True, time.monotonic() - inicio
        if (
            arquivo is not None
            and quer_pronto
            and estado is not None
            and estado.get("detalhe", {}).get("banco") == "falhou"
            and _erro_nomeado(arquivo)
        ):
            return False, time.monotonic() - inicio
        time.sleep(2)
        print("  … aguardando a rota de saúde (o banco pode estar aceitando as "
              "primeiras conexões)…", end="\r")
    print()
    return False, time.monotonic() - inicio


def _conferir(arquivo: Path) -> int:
    print("Verificação do Laboratório 04 — a minha linha de base como serviço")
    print(f"arquivo: {arquivo}")
    print("aviso de tempo: construir e esperar o banco leva de dezenas de "
          "segundos a minutos. Não interrompa.")
    print("-" * 62)

    if not arquivo.exists():
        _diagnostico(f"não achei o arquivo {arquivo}",
                     "confira o caminho — o compose mora na pasta infra/ do projeto")
        return 2

    codigo, saida = _rodar(["docker", "version", "--format", "{{.Server.Version}}"])
    if codigo != 0:
        print("⚠️  o Docker não respondeu — não foi possível verificar (não é um erro do seu arquivo)")
        _diagnostico(
            "Docker ausente ou parado",
            "instale o motor (ver As três rotas, do pacote de abertura) e confira "
            "com `docker --version`; depois rode este teste de novo",
        )
        return 2

    env_local = arquivo.parent / ".env"
    if not env_local.exists():
        print("⚠️  não foi possível verificar — falta estrutura")
        _diagnostico(
            f"não achei {env_local.name} ao lado do compose",
            "crie-o a partir do .env.example do seu projeto e preencha a senha "
            "do banco (laboratório 02, item 3)",
        )
        return 2
    vazias = _vazias_no_env(
        env_local, _variaveis_exigidas(arquivo.read_text(encoding="utf-8", errors="replace"))
    )
    if vazias:
        print("⚠️  não foi possível verificar — falta preencher o .env")
        _diagnostico(
            f"o {env_local.name} tem {', '.join(vazias)} sem valor",
            "preencha a variável no .env — valor vazio NÃO é o mesmo que valor "
            "ausente: o serviço recebe a variável vazia e recusa subir",
        )
        _dizer_de_onde_vem(vazias)
        return 2

    porta = _porta_da_api(arquivo)
    falhas = 0

    # ── 1. o conjunto sobe e a rota de saúde responde com `pronto` verdadeiro
    print("\n[1/5] subindo o conjunto (build + espera de saúde; pode demorar)…")
    codigo, saida = _rodar(
        ["docker", "compose", "-f", str(arquivo), "up", "--build", "-d"]
    )
    if codigo != 0:
        _diagnostico(
            "o conjunto não subiu",
            "leia as linhas de erro abaixo (o Docker fecha o relatório com um "
            "link, que não é o erro). Duas causas têm nome: marcação "
            "┌ PREENCHER ┐ ainda no compose ou na pasta api/; ou "
            "`ResolutionImpossible` do pip — aí o requirements.txt ficou com a "
            "mesma biblioteca DUAS vezes, em versões diferentes (enunciado, "
            "seção 1: substitua o pino que já existe, não acrescente outro)",
        )
        print(_linhas_de_erro(saida, 12))
        nomeado = _erro_nomeado(arquivo)
        if nomeado:
            print(f"\n  o teste reconheceu este erro, e ele tem nome: {nomeado}")
        return 1
    chegou, _ = _esperar(porta, True, ESPERA_MAXIMA_S, arquivo)
    if not chegou:
        estado = _health(porta)
        if estado is None:
            morreu = _api_morreu(arquivo)
            if morreu:
                _diagnostico(
                    f"a rota /health não respondeu na porta {porta} — "
                    "o container da api NÃO está de pé",
                    "o CMD da sua imagem ainda não sobe servidor nenhum. A "
                    "última linha do Dockerfile precisa ser "
                    "CMD [\"uvicorn\", \"api.principal:app\", \"--host\", "
                    "\"0.0.0.0\", \"--port\", \"8000\"] — é o item 3 da seção 0 "
                    "do enunciado. O CMD do laboratório 01 imprime uma linha e "
                    "termina, e container que termina não abre porta",
                )
                print(f"  {morreu}")
            else:
                _diagnostico(
                    f"a rota /health não respondeu na porta {porta}",
                    "a porta está publicada no serviço da api (ports: \"8000:8000\")? "
                    "o container da api está de pé? (docker compose ps)",
                )
            nomeado = _erro_nomeado(arquivo)
            if nomeado:
                print(f"\n  o teste reconheceu este erro, e ele tem nome: {nomeado}")
        else:
            _diagnostico(
                f"a rota /health responde, mas com pronto={estado.get('pronto')}",
                "o detalhe abaixo diz qual dependência falhou; o banco só fica "
                "'ok' depois que a condição de saúde da dependência passou",
            )
            print(f"  {json.dumps(estado, ensure_ascii=False)}")
            nomeado = _erro_nomeado(arquivo)
            if nomeado:
                print(f"\n  o teste reconheceu este erro, e ele tem nome: {nomeado}")
        return 1
    print(f"  ✅ a rota de saúde responde com pronto verdadeiro (porta {porta})")

    # ── 2. a rota de decisão, com um caso do domínio, devolve decisão e fonte
    print("\n[2/5] consultando a rota de decisão com um caso do domínio…")
    codigo, corpo = _pedir(f"http://localhost:{porta}/decidir", CASO_DO_DOMINIO)
    if codigo != 200:
        _diagnostico(
            f"a rota /decidir respondeu {codigo} (esperava 200)",
            "o corpo do erro está abaixo; a rota chama o adaptador? a conexão "
            "usa o nome do serviço?",
        )
        print("  " + corpo[:300])
        return 1
    try:
        resposta = json.loads(corpo)
    except ValueError:
        _diagnostico("a resposta não é JSON", "a rota deve devolver o dict do adaptador")
        return 1
    # O contrato do adaptador pede `decisao` e `fonte`. A rota pode devolver
    # o dict do adaptador direto (slide 6) ou sob a chave `decisao` — as duas
    # formas trazem as duas chaves, e é isso que o critério pede.
    if isinstance(resposta.get("decisao"), dict):
        decisao = resposta["decisao"]
    else:
        decisao = resposta
    if not (decisao.get("decisao") and decisao.get("fonte")):
        _diagnostico(
            "a resposta não traz decisão e fonte",
            "o contrato do adaptador pede as chaves `decisao` e `fonte` — "
            "a rota está devolvendo o resultado DELE?",
        )
        print(f"  recebi: {corpo[:200]}")
        falhas += 1
    else:
        print(f"  ✅ decisão: {decisao['decisao']!r} — fonte: {decisao['fonte']!r}")

    # ── 3. a documentação automática existe e mostra os dois modelos ─────────
    print("\n[3/5] conferindo a documentação automática…")
    codigo, _ = _pedir(f"http://localhost:{porta}/docs")
    codigo_openapi, corpo_openapi = _pedir(f"http://localhost:{porta}/openapi.json")
    if codigo != 200 or codigo_openapi != 200:
        _diagnostico(
            "a documentação automática não responde",
            "/docs e /openapi.json nascem com o FastAPI — nada para escrever; "
            "se não respondem, a aplicação não subiu inteira",
        )
        falhas += 1
    else:
        try:
            esquema = json.loads(corpo_openapi)
            modelos = list(esquema.get("components", {}).get("schemas", {}))
            referencia_saida = (
                esquema.get("paths", {}).get("/decidir", {})
                .get("post", {}).get("responses", {}).get("200", {})
                .get("content", {}).get("application/json", {})
                .get("schema", {}).get("$ref", "")
            )
            if len(modelos) < 2 or not referencia_saida:
                _diagnostico(
                    f"a documentação mostra {len(modelos)} modelo(s) e a rota "
                    "não declara modelo de saída",
                    "o slide 5 pede UM modelo de entrada e UM de saída: declare "
                    "o tipo de retorno da rota (ex.: -> Decisao) — é o que a "
                    "documentação usa",
                )
                falhas += 1
            else:
                print(f"  ✅ /docs responde e mostra os dois modelos: {', '.join(modelos)}")
        except ValueError:
            _diagnostico("o openapi.json não é JSON válido", "reinicie o conjunto e rode de novo")
            falhas += 1

    # ── 4. derruba o banco; a rota de saúde acusa NO BANCO E SÓ NELE ─────────
    print("\n[4/5] derrubando o banco (docker compose stop banco) e medindo…")
    antes = _health(porta)
    if antes is None:
        _diagnostico("a rota de saúde parou de responder antes da derrubada",
                     "suba o conjunto e rode de novo")
        return 1
    _rodar(["docker", "compose", "-f", str(arquivo), "stop", "banco"], timeout=120)
    inicio = time.monotonic()
    acusou = None
    while time.monotonic() - inicio < 90:
        estado = _health(porta)
        if estado is not None and estado.get("detalhe", {}).get("banco") == "falhou":
            acusou = time.monotonic() - inicio
            break
        time.sleep(1)
    if acusou is None:
        # A segunda metade do critério — a que vale. Não acusou: reprova.
        _diagnostico(
            "o banco foi derrubado e a rota de saúde NÃO acusou a queda",
            "a rota captura a exceção e traduz em estado (`falhou`)? uma rota "
            "que só responde 200 enquanto tudo bem é o 'sintoma' do slide 7 — "
            "confira o except do /health",
        )
        return 1
    depois = _health(porta)
    detalhe = (depois or {}).get("detalhe", {})
    mudou_de_mais = {
        k: (antes.get("detalhe", {}).get(k), v)
        for k, v in detalhe.items()
        if antes.get("detalhe", {}).get(k) != v and k != "banco"
    }
    if (depois or {}).get("pronto") is not False:
        _diagnostico("com o banco fora, `pronto` continua verdadeiro",
                     "pronto é a conjunção dos estados — o banco em 'falhou' "
                     "precisa derrubar o pronto")
        falhas += 1
    if mudou_de_mais:
        _diagnostico(
            f"dependências além do banco mudaram de estado: {mudou_de_mais}",
            "a queda do banco não pode derrubar as outras dependências — cada "
            "sonda em um try próprio (slide 7)",
        )
        falhas += 1
    else:
        print(f"\n  ⏱  {acusou:.0f} segundos entre o banco cair e a rota "
              f"admitir que caiu — ESTE é o número da segunda pergunta da folha")
        print(f"  ✅ a rota acusa 'falhou' no banco e só nele; pronto={depois.get('pronto')}")

    # ── 5. sobe o banco de volta; o estado volta ao normal ───────────────────
    print("\n[5/5] subindo o banco de volta (docker compose start banco)…")
    _rodar(["docker", "compose", "-f", str(arquivo), "start", "banco"], timeout=120)
    voltou, _ = _esperar(porta, True, ESPERA_MAXIMA_S, arquivo)
    if not voltou:
        estado = _health(porta)
        _diagnostico(
            "o banco voltou e a rota de saúde não voltou a 'ok'",
            "a conexão preguiçosa recria a conexão fechada? (o teste derrubou "
            "e subiu o banco; a rota precisa se recuperar sozinha)",
        )
        if estado is not None:
            print(f"  {json.dumps(estado, ensure_ascii=False)}")
        return 1
    print("  ✅ o estado voltou ao normal — pronto verdadeiro de novo")

    print("-" * 62)
    if falhas:
        print(f"❌ {falhas} verificação(ões) falharam — os ❌ acima dizem o que fazer")
        return 1
    print("✅ critério do slide 9 cumprido — inclusive a metade que vale — cole "
          "esta saída na entrega")
    return 0


def main() -> int:
    if len(sys.argv) < 2:
        print("uso: python teste-lab04.py infra/docker-compose.completo.yml")
        return 2
    arquivo = Path(sys.argv[1])

    # Este teste espera o ARQUIVO DE ORQUESTRAÇÃO. Receber uma pasta quer
    # dizer, quase sempre, que a pessoa quis o teste de outro laboratório.
    if arquivo.is_dir():
        print("ℹ  o argumento é uma PASTA, e este teste espera o arquivo de")
        print("   orquestração (o .yml da pasta infra/ do projeto):")
        print(f"     {arquivo}")
        print()
        print("   Este é o teste do laboratório 04 (a linha de base como serviço).")
        print("   Os testes da disciplina, e o argumento de cada um:")
        print("     laboratório 01   python teste-lab01.py <pasta do projeto>")
        print("     laboratório 02   python teste-lab02.py infra/<arquivo-de-orquestracao>.yml")
        print("     laboratório 03   python teste-lab03.py")
        print("     laboratório 04   python teste-lab04.py infra/<arquivo-de-orquestracao>.yml")
        print("     laboratório 05   python teste-lab05.py")
        print("     laboratório 06   python teste-lab06.py <pasta do projeto>")
        return 2

    try:
        return _conferir(arquivo)
    finally:
        # A desmontagem fica aqui, e não no fim do caminho feliz, porque é
        # justamente quando a conferência FALHA que sobra serviço de pé. (O
        # laboratório 02 deixou um banco em laço de reinício aprendendo isso.)
        # `down` sem -v preserva o volume: o dado do aluno não é do teste.
        if arquivo.exists():
            _rodar(["docker", "compose", "-f", str(arquivo), "start", "banco"], timeout=120)
            _rodar(["docker", "compose", "-f", str(arquivo), "down"], timeout=180)


if __name__ == "__main__":
    raise SystemExit(main())
