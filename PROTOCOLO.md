# Protocolo de medição do Lab05

Adaptação do protocolo de avaliação do AMS (protocolo-avaliacao.md) ao
experimento local contra API. A comparação usa as mesmas vinte perguntas.

## 1. Unidade de custo

- [x] tokens (entrada e saída, contados separadamente)

A unidade segue o protocolo do AMS. O medidor deste laboratório registra latência,
modelo e tamanho da resposta. Não fornece tokens faturados para estimar custo real.

## 2. Composição da latência

- [x] só a chamada ao modelo (do envio do pedido até a resposta pronta)

A chamada síncrona inclui transporte e eventual fila do serviço. O medidor
não separa esses tempos. Esta medida é mais estreita que a latência total da API
prevista no protocolo do AMS.

## 3. Como calculo o p50 e o p95 sobre a amostra

- [x] interpolado: o percentil cai entre duas medições e é a média ponderada das duas (statistics.quantiles, method="inclusive")

## 4. Premissa de concorrência

- [x] uma chamada por vez (nada mais rodando na máquina)

O medir.py envia uma pergunta por vez. Para a rota gravada, esta é a premissa
da comparação do pacote, cuja máquina está identificada nos arquivos de origem.
