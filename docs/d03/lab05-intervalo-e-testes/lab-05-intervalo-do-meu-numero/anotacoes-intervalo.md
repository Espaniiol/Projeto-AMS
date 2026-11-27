# Anotações — Laboratório 05, o intervalo do meu número

Usei `data/casos/acertos.csv`, com os mesmos 60 casos para as duas variantes do AMS. Calculei os intervalos com o kit `comum/reamostragem.py`, 10.000 reamostragens, nível de 95% e semente 20260901.

O vetor de acertos mede a acurácia neste conjunto. A métrica primária do PEAS é a sensibilidade às falhas, que usa somente os casos com falha. Os intervalos abaixo se referem à acurácia. O conjunto mistura 30 casos da D2 e 30 registros do AI4I, todos sintéticos, com proporção de falhas definida pela seleção dos casos. Isso limita o que posso dizer sobre o desempenho numa fábrica.

| variante | casos | taxa | intervalo 95% | largura |
|---|---:|---:|---|---:|
| variante_a | 60 | 0.8833 | [0.8000; 0.9500] | 0.1500 |
| variante_a (metade) | 30 | 0.9000 | [0.8000; 1.0000] | 0.2000 |
| variante_b | 60 | 0.8833 | [0.8000; 0.9500] | 0.1500 |
| variante_b (metade) | 30 | 0.8667 | [0.7333; 0.9667] | 0.2333 |

Para formar a metade, selecionei as linhas alternadas, começando pela primeira, nas duas colunas. A razão média entre as larguras foi 1,44, próxima de √2 (1,4142). Os valores de cada variante variam porque a seleção muda a proporção de acertos e os percentis de dados binários avançam em degraus. A mesma semente permite repetir os sorteios, mas a incerteza ainda depende de quanto os casos representam o uso do agente.

## As quatro perguntas do slide 21

**1. Qual a largura do intervalo da sua métrica principal?**

R: As duas variantes acertaram 53 dos 60 casos (88,33%). O intervalo de 95% vai de 80% a 95% em ambas, com largura de 15 pontos percentuais. Essa é a largura da acurácia calculada pelo arquivo de acertos. Para obter a largura da sensibilidade do PEAS, eu precisaria restringir a avaliação aos casos com falha.

**2. Os intervalos das duas variantes se sobrepõem?**

R: Sim. Nos 60 casos, os dois intervalos coincidem em [80%, 95%]. As variantes têm o mesmo total de acertos, embora errem casos diferentes. A sobreposição sozinha não permite concluir que tenham desempenho equivalente. A comparação da diferença pareada fica para o lab06.

**3. Com metade dos casos, quanto a largura cresceu?**

R: Na A, a largura passou de 15 para 20 pontos percentuais, um aumento de 5 pontos e fator de 1,33. Na B, passou de 15 para 23,33 pontos, aumento de 8,33 pontos e fator de 1,56. A média dos fatores foi 1,44, próxima de √2. Os 30 casos selecionados tiveram acurácia de 90% na A e 86,67% na B.

**4. O que essa largura permite afirmar ao seu cliente?**

R: Eu diria ao cliente que, neste conjunto de 60 casos, cada variante acertou 88,33%, com intervalo de confiança por reamostragem de 80% a 95%. A largura de 15 pontos percentuais mostra que ainda há bastante incerteza. Preciso ampliar a avaliação com casos representativos do uso real antes de prometer esse desempenho numa fábrica. A acurácia agregada também precisa ser acompanhada da sensibilidade e dos alarmes falsos, porque perder uma falha e gerar um alerta desnecessário têm consequências diferentes para o AMS.
