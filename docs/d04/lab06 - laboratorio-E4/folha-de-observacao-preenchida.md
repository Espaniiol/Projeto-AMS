# Laboratório 06 — folha de observação

Rota escolhida: túnel Cloudflare em container Docker, ligado à API do Lab04.
A URL é temporária e depende do Mac, do Docker e do túnel ativos.

## 1. Quanto tempo levou até a primeira resposta?

7.38 s desde o início do container do túnel até a primeira resposta pública
sem credenciais. A API local já estava iniciada. A resposta foi {"pronto":true,"detalhe":{"api":"ok","banco":"ok"}}.

## 2. Quanto demorou após ficar parado?

Após 65.91 s sem consultas intencionais, a resposta levou 0.91 s.
O túnel permaneceu ativo durante o intervalo. Não houve despertar observado.

## 3. O que aparece nos registros quando algo falha?

Uma entrada com prioridade textual inválida retornou HTTP 422. O registro
da API mostra a requisição e o código HTTP. O log ajuda a localizar o erro
mesmo quando o serviço é acessado de longe.

```text
api-1  | INFO:     172.18.0.4:60984 - "POST /decidir HTTP/1.1" 422 Unprocessable Entity
```

## 4. A saúde acusa o banco remoto ao acesso externo?

Sim. Parei o PostgreSQL de demonstração e a URL pública respondeu {"pronto":false,"detalhe":{"api":"ok","banco":"falhou"}}.
Após reiniciar o banco, a resposta voltou a {"pronto":true,"detalhe":{"api":"ok","banco":"ok"}}. O endereço do banco
é configurado pela variável BANCO_URL no Compose.

## URL pública

https://workforce-alien-isolation-info.trycloudflare.com/health

A URL foi aberta em janela anônima do Chrome e consultada sem credenciais.
Evidências em evidencia-publicacao-lab06.txt.
