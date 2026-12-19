# Como ler as gravações do Laboratório 05

**Estas gravações vêm de UMA máquina, e a ficha dela está no cabeçalho de cada
arquivo.** É assim que se lê medição de latência: o número não vale sozinho,
vale junto com a máquina que o produziu. Um arquivo por máquina — se você
gravar as suas medições no mesmo formato, elas entram ao lado destas e a
comparação fica legível. A ficha completa está na procedência
(`../PROCEDENCIA.md`).

**O que há nesta pasta:**

| Arquivo | O que é |
|---|---|
| `respostas-gravadas.json` | as respostas reais das vinte perguntas nas DUAS origens (local e api): texto, modelo, latência medida e momento |
| `medicoes-local.csv` | as vinte medições da origem local, no formato que o `medir.py` grava |
| `medicoes-api.csv` | as vinte medições da origem api, mesmo formato |

**A rota gravada compara DUAS gravações reais — nunca uma gravação contra uma
chamada ao vivo:** misturar as duas produz uma diferença que é da rede do dia,
e não das origens. Para medir a rota gravada, escolha a gravação com
`GRAVACAO_USAR=local` ou `GRAVACAO_USAR=api` entre uma execução e outra.

**E o aviso que vale repetir:** a origem gravada devolve a latência MEDIDA NA
MÁQUINA QUE GRAVOU — os p50/p95 que o `medir.py` calcular sobre ela são
números reais de uma máquina real, e não os microssegundos da leitura do
arquivo. O campo de origem dessas linhas diz `gravado` exatamente para
ninguém confundir o número com o da própria máquina.

**Máquina das gravações:** Windows 10 Pro (build 19045), i7-12700KF, 64 GB de
RAM, Docker Engine 29.7.2. Gravado em 03/09/2026; a ficha completa, os
comandos e as ressalvas estão no `../PROCEDENCIA.md`.
