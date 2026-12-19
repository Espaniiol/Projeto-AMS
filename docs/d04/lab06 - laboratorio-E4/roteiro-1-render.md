# Roteiro 1 — publicar no Render

**O passo a passo desta rota está no enunciado, seções 3 e 4** — ela é a rota
que o laboratório assume. Este arquivo é o resto: o que foi verificado, as
ressalvas do plano gratuito e o que fazer quando algo falha.

## O que o mapa do gratuito diz, e o que foi verificado

A primeira opção do mapa (§1), e a rota principal de publicação desde
04/09/2026: **512 MB** de memória, hiberna depois de **15 min** sem pedidos,
acorda em **30 a 60 s**, e a vantagem que o mapa lista: **integração direta
com o repositório**, publicando a cada envio de código.

**Em que conta foi verificado:** serviço Docker do projeto no ar, com
construção até `live` e resposta em menos de um segundo, em 04/09/2026, na
conta de equipe da coordenação — que pode ter meio de pagamento cadastrado.
**Que a conta pessoal de um aluno recém-criada consiga o plano gratuito não
está provado.** Se o cadastro pedir cartão, **vá para o roteiro 2 (túnel), que
não exige conta nenhuma**, e reporte o que a tela disse — é assim que o mapa
do gratuito se corrige.

## A armadilha mais cara desta rota

**A primeira requisição depois do sono devolve erro de tempo esgotado.** O
serviço hiberna aos 15 minutos e acorda em 30 a 60 s; a chamada que o desperta
é a que falha, e sem saber disso a pessoa lê o erro como defeito do próprio
código — que não tem defeito nenhum. É também o número da pergunta 2 da folha:
cronometre esse despertar.

**O que muda em relação ao Spaces (roteiro 3):** memória pequena (o serviço
dorme e acorda o tempo todo durante a semana de testes) e o despertar curto —
bom para quem testa, ruim para quem precisa de chamada em horário imprevisível.

## Quando algo falhar

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| a construção nem começa | o Render não achou o `Dockerfile` da raiz, ou o `Language` ficou em `Python` | `Settings` → `Language: Docker`; o `Dockerfile` tem de estar na raiz do repositório |
| `exec: uvicorn: executable file not found` | o segundo estágio copiou só as bibliotecas | copie `/instalado` INTEIRO para `/usr/local` — é a marcação 2 do esqueleto |
| a construção termina e o serviço fica em `Deploying` para sempre | o servidor subiu em `127.0.0.1`, ou em porta fixa | as duas linhas do slide 19; o `teste-lab06.py` pega as duas antes de você publicar |
| o serviço fica `live` e a URL devolve 502 | o processo morreu depois de subir — leia a aba `Logs` | o registro diz o tipo do erro; a subida da aplicação não morre por dependência ausente, então um 502 é outra coisa |
| `/health` responde com `banco: falhou` | `BANCO_URL` não está cadastrada no provedor, ou aponta para `localhost` | `Environment` → a conexão do banco GERENCIADO; `localhost`, lá, é o próprio container |
| `/health` com `objetos: falhou` | faltam `OBJETOS_URL`, as duas chaves ou `OBJETOS_BUCKET` | no perfil leve são as do painel do provedor de objetos (a rota S3 termina em `/s3`) |
| `/health` com `rastros: falhou` e você nem usa rastros | `RASTROS_DESTINO` **vazia** — a rota é declarada, não deduzida | ponha `hospedado` (ou `local`); vazia significa "nenhuma rota", e isso é falha, não escolha |
| `pronto: false` com tudo que você cadastrou em `ok` | sobrou um dos cinco campos | o `detalhe` nomeia qual; `automacao` vazia **não** derruba — ela vira "não configurada — fluxo em Python" |
| troquei um segredo e nada mudou | o serviço não reiniciou | `Manual Deploy` → reiniciar; não é preciso reconstruir |
| a URL responde para mim e não para o professor | a sua sessão está autenticada e mente (slide 23) | aba anônima, sempre — é o critério do laboratório |

## A ressalva do plano gratuito

O Render reinicia o serviço com frequência no plano gratuito (o mapa chama de
"reinício frequente"), e a hibernação de 15 minutos faz o serviço dormir
durante a própria demonstração em aula. Para a demonstração ao vivo, abra a
URL um minuto antes — ou use o roteiro 2 (túnel).
