# Laboratório 05 — folha de observação

## 1. Qual diferença é maior, p50 ou p95?

Nas duas séries gravadas, a diferença absoluta foi maior no p95.

| Percentil | Local (Qwen) | API (Gemini) | Diferença absoluta |
|---|---:|---:|---:|
| p50 | 6.124,5 ms | 1.023,0 ms | 5.101,5 ms |
| p95 | 11.727,2 ms | 25.654,3 ms | 13.927,1 ms |

Valores das 20 respostas de cada origem do pacote, gravadas em uma máquina
Windows com i7-12700KF e 64 GB de RAM. O p50 favorece a API nesta amostra e o
p95 mostra uma cauda maior na API. Percentis interpolados conforme PROTOCOLO.md.

## 2. O que aconteceu com a memória?

Na medição complementar no Mac, o container do Ollama usava 107,6 MiB antes
de carregar o modelo e 2,295 GiB com o Qwen carregado. Após a chamada, chegou
a 2,308 GiB. Depois de descarregar o modelo e ler uma resposta gravada da API,
o container usava 63,12 MiB.

Esses valores vêm de docker stats e representam o container, não a memória
total do Mac. A leitura gravada da API não executou uma chamada remota real.
Não houve medição de memória durante uma chamada real ao Gemini.

## 3. A qualidade foi distinguível no domínio?

Exemplo P01 das gravações, sobre a embreagem que continuou dura após a troca.

| Origem | Resposta registrada |
|---|---|
| Qwen local | Esta queixa é classificada como uma reclamação, pois indica que o cliente está enfrentando um problema com o veículo (pedal duro) após trocar a embreagem. |
| Gemini API | Trata-se de uma reclamação. O cliente expressa insatisfação com um serviço prestado (a troca da embreagem), pois o problema inicial persisti. |

Ambos classificaram a queixa corretamente. Há exemplos com falhas de precisão
ou de cumprimento de instruções nas respostas gravadas. Vinte perguntas sem
rubrica de avaliação e sem repetições não sustentam uma conclusão geral sobre
qual modelo tem melhor qualidade para o AMS.

## 4. Com qual premissa de concorrência?

Uma chamada por vez, conforme a seção 4 do protocolo. O medidor percorre as
vinte perguntas sequencialmente.

## Rota e limitações

A comparação oficial usou as duas séries gravadas do pacote. Não havia chave
Gemini configurada. As latências nos CSV são as registradas pelo pacote.
O Qwen foi baixado no Ollama local e uma chamada real após aquecimento levou
31.715 ms. Essa chamada complementar foi feita no Mac e não integra a comparação
das duas séries gravadas. A primeira tentativa, com o modelo frio, expirou em 60 s.
A saída da chamada real está em saida-chamada-local.txt.
