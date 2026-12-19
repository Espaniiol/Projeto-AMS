# Como ler a gravação do laboratório 06

Gravações de 04/09/2026 nas DUAS rotas vivas: **rota 1 (Render)**, a
publicação permanente de referência, e **rota 2 (túnel)**, a prova de que o
critério se cumpre sem conta nenhuma. As quatro perguntas da folha de
observação respondem-se assim:

* **Pergunta 1 (envio → primeira resposta):** `publicacao-render.txt` — do
  envio dos 14 arquivos ao repositório até a resposta de fora:
  construção até `live` em **31 s**, primeira resposta externa em **2,31 s**.
  O `publicacao-tunel.txt` mostra a mesma prova pelo túnel (0,69 s).
* **Pergunta 2 (deixe parado e volte: quanto demorou para acordar?):**
  `despertar.txt` — TRÊS janelas de silêncio, e só a mais longa encontrou o
  serviço dormindo: com 17 e com 25 minutos ele respondeu em cerca de 3 s,
  ainda acordado; com cerca de 11 horas, **23,8 s contra 2,3 s na chamada
  seguinte**. A hibernação existe e custa dez vezes mais; o que não se
  confirmou foi o corte de 15 minutos como relógio de confiança. As duas
  leituras levam à mesma conduta, que é a do roteiro: a primeira chamada do
  dia é a cara, e a demonstração não começa por ela.
* **Pergunta 3 (o que aparece quando algo falha):** `publicacao-render.txt`
  tem DUAS falhas reais e o que cada uma ensina: as duas publicações que o
  provedor recusou (`update_failed`)
  antes da configuração do objetos (a causa, reproduzida em container:
  `KeyError: 'OBJETOS_URL'` na subida) e o 502 do túnel já derrubado
  (`publicacao-tunel.txt`). O registro é o único instrumento de quem publica
  de longe — a falha que não aparece na tela do navegador está inteira nele.
  **E essa primeira falha virou conserto:** a subida da aplicação preparava
  banco e objetos sem proteção, de modo que uma dependência ausente matava o
  processo *antes* de a rota de saúde existir — o provedor registrava só
  `update failed`, sem a palavra `objetos` em lugar nenhum. Hoje a preparação
  não derruba mais a subida, e a mesma ausência aparece onde se olha:
  `objetos: falhou` no `/health`. A gravação fica como está, porque é o
  registro de uma falha real; o que ela ensina é por que a rota de saúde
  precisa chegar a existir para poder acusar.
* **Pergunta 4 (a rota de saúde acusa o banco?):** o corpo do `/health` em
  `acesso-externo.txt` — `banco: ok` apontando o RAMO ISOLADO de publicação,
  e `rastros: falhou` sem rota de rastros configurada: a rota acusa o que
  está longe e o que ficou de fora, em vez de esconder (a lição do
  laboratório 04).
* **A URL registrada na entrega:** `https://d4-api-de-referencia.onrender.com`
  (rota 1, permanente) — e a captura da publicação no ar está em
  `captura-publicacao.png`, a rota de saúde renderizada no navegador, sem
  sessão e sem credencial nenhuma.

Um aviso para quem comparar as duas rotas: o `/health` da rota 1 responde
`rastros: falhou` de propósito. Nenhum serviço foi configurado só para a
saída ficar verde — é o estado verdadeiro de uma publicação sem rota de
rastros, e a rota de saúde existe para dizer isso.
