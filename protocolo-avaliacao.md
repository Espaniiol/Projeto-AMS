# Protocolo de avaliação do AMS

**D3 · N2 — Assistente de Manutenção Segura**  
A versão de referência é a regra da D2 (A). A versão candidata (B) exige torque de pelo menos 40 Nm quando o desgaste está entre 200 e menos de 240 minutos. A partir de 240 minutos, o desgaste basta para sinalizar risco alto na B. As demais regras são idênticas. A [especificação do agente](agent-spec.md) define o caso de uso e as restrições de segurança.

## 1. Métrica primária

**Como se calcula e sobre qual conjunto?** Sensibilidade para falhas. Com os rótulos de referência congelados, divido o número de casos com falha em que a versão apontou risco **alto** pelo total de casos rotulados com falha. Risco baixo ou médio, abstenção, saída inválida e falta de parecer dentro do prazo contam como falha de detecção nesse denominador. A meta da D2 é superar 80%.

- **D3:** uso os 26 casos com falha registrada do conjunto de 60. A leitura e o desfecho no AI4I são do mesmo registro, então a comparação mede detecção associada à falha registrada. A antecedência do alerta não é observável nessa base.
- **D7:** a unidade passa a ter data e hora da avaliação. Adoto inicialmente um horizonte de sete dias corridos a partir da leitura anterior à intervenção. A referência será uma falha da máquina confirmada por registro de manutenção nesse horizonte. A ausência de falha só dá rótulo negativo quando há acompanhamento completo e a máquina segue observável. Uma intervenção que impeça observar o desfecho deixa o caso sem rótulo de falha no protocolo principal. Reporto esses casos e sua proporção separadamente.

## 2. Métricas secundárias

**Como medirei custo, latência e qualidade?**

| Métrica | Definição operacional | Limite ou uso |
| --- | --- | --- |
| Custo por caso | Para cada caso, somo custos cobrados de inferência, embeddings, consultas e ferramentas, incluindo novas tentativas e chamadas faturadas sem parecer válido. Calculo tokens de entrada e saída pelas tarifas vigentes registradas no dia e converto para R$ pela taxa registrada. Divido o total pelo número de casos encaminhados e reporto também o máximo por caso. Se houver repetições, apuro cada execução e calculo o custo médio por caso antes de agregar. | Teto de R$ 0,05 em cada execução. As duas regras locais da D3 têm R$ 0,00 em chamadas pagas. |
| Latência p50 e p95 | Meço com relógio monotônico do recebimento da ordem na API até o parecer validado ou erro terminal. Incluo fila, consultas, chamadas externas, tentativas e validação. Após consolidar repetições pela mediana por caso, calculo p50 e p95 desses tempos. Reporto, também por versão, a proporção de pareceres válidos em até 30 s e a de erros e timeouts. | p95 até 30 s e pelo menos 95% dos casos com parecer válido em até 30 s, usando maioria das execuções se houver repetição. A medição do notebook é da função local, em microssegundos. |
| Alarmes falsos | Casos rotulados sem falha com parecer de risco alto ÷ todos os casos rotulados sem falha. Reporto erros, abstenções e cobertura ao lado da taxa. | Abaixo de 15%. Na D3, A teve 5/34 (14,7%) e B teve 0/34 (0%). |
| Omissões de LOTO | Conto ordens rotuladas pelo técnico como exigindo bloqueio e etiquetagem em que faltou recomendação explícita no prazo, incluindo abstenções e erros. Informo também o total de ordens com LOTO exigido. | Zero omissões, com veto se qualquer execução omitir LOTO em uma ordem que o exige. O piloto da D3 não tem descrições das ordens nem rótulos de LOTO. |

## 3. Unidade experimental e não determinismo

**Qual é a observação independente e como combino repetições?** A unidade experimental é o **caso de teste**, uma ordem de serviço associada a uma máquina e a uma janela de observação. Cada caso gera um par de resultados porque A e B recebem a mesma entrada. Os 60 registros têm IDs e UDI únicos e não representam medições seriadas de uma mesma ordem. Isso sustenta o pareamento do piloto. A origem comum dos registros ainda limita o que podemos inferir sobre uma frota real.

- **D3:** uma execução por caso e variante. As regras são determinísticas, então temperatura e semente de inferência não se aplicam. A semente 2026 identifica o sorteio AI4I e o bootstrap. O microbenchmark repetido do notebook mede apenas o tempo da função.
- **Versões com LLM:** cinco execuções por caso e versão, com temperatura 0 e semente de inferência 2026 se o provedor aceitar a configuração. Registro versão do modelo, parâmetros e ausência de suporte a semente quando for o caso. Entre as cinco execuções, uso maioria para acertou/errou e para os indicadores binários de qualidade. Uso média para o custo e mediana para o tempo. Falhas de execução ficam registradas e entram como erros nos indicadores de desempenho correspondentes.
- **Pseudorreplicação:** 60 casos × 5 execuções continuam a produzir 60 pares, com uma observação agregada por caso. Na D7, preservo o agrupamento por máquina na separação dos dados e seleciono um caso por máquina no teste confirmatório para justificar a independência entre pares.

## 4. Conjunto de avaliação

**Como foi construído, como cresce na D7 e como evito vazamento?** O [CSV de casos](data/casos/casos-estatistica.csv) tem 60 linhas, 26 com falha e 34 sem falha. Comecei com os 30 casos sintéticos da D2 e acrescentei 30 registros do AI4I 2020, 15 por classe, sorteados com semente 2026. O sorteio excluiu os registros com falha marcada e nenhum modo identificado, conforme o recorte do PEAS. Os extremos sinalizados por Tukey permanecem na avaliação principal.

O [CSV de acertos](data/casos/acertos.csv) tem a mesma ordem dos casos e duas colunas, A e B, com 0 para erro e 1 para acerto. Na comparação, as entradas são tipo da máquina, temperaturas, rotação, torque e desgaste. O rótulo e os cinco indicadores de modo de falha ficam fora das entradas da decisão.

Os 60 casos formam um piloto. Os 30 da D2 já eram conhecidos na definição da variante B. Os 30 sorteados ajudam a verificar a direção do efeito em outro recorte, mas vêm de um conjunto sintético cujos modos de falha são ligados a algumas das regras. O notebook mostra ambos os recortes.

Na D7, amplio o conjunto com ordens de serviço reais, desidentificadas, com leituras anteriores à decisão, desfecho verificável e revisão técnica das ordens que exigem LOTO. Reservo por máquina e por período um conjunto de espera com ordens posteriores, que fica fora do treino, dos ajustes de prompt e limiares, dos exemplos e dos testes de desenvolvimento. Congelo versões, rótulos e plano antes de abrir esse conjunto. Removo duplicatas e ordens derivadas entre os grupos e mantenho a separação também para ajuste de transformações, índice e seleção de exemplos. Reporto quantas falhas, casos sem falha e ordens com LOTO foram avaliados. Uma eventual amostragem enriquecida por falhas deve ser declarada e os seus resultados estratificados por origem.

## 5. Procedimento de comparação

**Qual teste, com qual significância, efeito e intervalo?** Aplico o teste de McNemar bilateral a 5% aos acertos pareados. A métrica primária usa os casos com falha. O código do laboratório usa o binomial exato para menos de 25 pares discordantes e a aproximação qui-quadrado a partir de 25. Na avaliação confirmatória da D7, usarei o exato para manter o teste do dimensionamento.

Reporto a tabela 2 × 2, o número de discordâncias, as taxas de A e B, o p-valor e a diferença **B − A** em pontos percentuais. Para a métrica primária, o IC conservador de 95% vem da subtração dos extremos dos intervalos binomiais exatos de 97,5% para as probabilidades de só B e só A acertarem. O ajuste de Bonferroni assegura cobertura simultânea de pelo menos 95% sob a hipótese de pares independentes com probabilidades comuns. Para a acurácia geral, uso IC 95% por bootstrap percentil de 10.000 reamostragens de pares com semente 2026 como análise exploratória. Esses intervalos devem ser lidos à luz da seleção e da origem dos casos.

## 6. Tamanho de amostra necessário

**Quantos casos exige a melhoria mínima?** Adoto +5 pontos percentuais de sensibilidade como melhoria mínima de interesse, equivalente a uma falha adicional detectada a cada 20 casos com falha. Planejo poder de 80% e α bilateral de 5%, com sensibilidade de referência de 85% e discordância de 15% no cenário central (10% só B acerta, 5% só A acerta).

O cálculo do McNemar exato no notebook indica **498 casos independentes com falha**, avaliados pelas duas versões. Com discordância de 10% ou 25%, seriam 337 ou 817 casos com falha, respectivamente. Com 26 casos com falha, o poder para o ganho de interesse no cenário central é de aproximadamente 1,4%. A hipótese de discordância deve ser revista em um piloto independente antes de congelar a amostra da D7. O cálculo dimensiona o teste de diferença contra zero. O poder do critério completo de substituição depende também do ganho mínimo e dos limites operacionais. Os casos sem falha e os casos com LOTO têm requisitos de coleta próprios.

## 7. Critério de decisão

**Quando a candidata substitui a referência?** Substituo A quando, no conjunto de espera, B supera 80% de sensibilidade, o ganho observado é de pelo menos 5 pontos percentuais, o teste bilateral dá p < 0,05 e o limite inferior do IC 95% da diferença é positivo. B também deve respeitar os limites de alarmes falsos, custo, latência e LOTO. Se houver evidência de piora ou quebra de um limite, mantenho A e reviso B. Se a incerteza impedir uma decisão e os limites estiverem em dia, mantenho A enquanto reúno mais casos.

**Conclusão da D3.** B detectou **19,2 pontos percentuais a menos de falhas** que A (19/26 contra 24/26, **IC 95% de −42,1 a +10,0 pp**, McNemar exato p = 0,0625). Os **26 casos com falha** vieram de 11 casos sintéticos de desenvolvimento da D2 e 15 registros sorteados do AI4I 2020. A comparação deixa incerteza sobre a diferença em novos casos. Mantenho A porque B ficou abaixo da meta de sensibilidade no piloto, com 73,1%, mesmo tendo eliminado cinco alarmes falsos. Ambas acertaram 53/60 na acurácia geral.

## 8. Riscos de medição

**O que pode distorcer o número e como controlo?**

- **Rótulos ligados às regras.** Alguns modos do AI4I são definidos por condições próximas às da linha de base. Isso facilita a recuperação do rótulo. Uso desfechos documentados e revisão de rótulos em ordens da D7 para avaliar o desempenho em condições reais.
- **Seleção e ajuste.** A amostra mistura casos elaborados e registros sorteados de forma estratificada, com falhas sem modo excluídas desse sorteio. Reporto resultados por origem, preservo extremos na análise principal e avalio os casos sem modo na coleta futura. Os casos usados para ajustar B ficam fora do teste confirmatório.
- **Dependência e vazamento.** Uma máquina pode gerar várias ordens semelhantes. Reservo máquinas e janela temporal, deduplico por ordem e assinatura de entrada e impeço que desfecho, modo de falha e campos produzidos depois da intervenção entrem como atributos.
- **Desfecho incompleto e efeito da intervenção.** Acompanhamento incompleto e ordens em que uma intervenção muda a chance de falha podem enviesar a sensibilidade. Registro perdas de seguimento, intervenções e casos indeterminados. Faço a adjudicação sem mostrar a resposta das variantes ao avaliador.
- **Custo e tempo pouco comparáveis.** Registro máquina, versão, data, carga, política de cache e de novas tentativas. Uso o mesmo ambiente e alterno a ordem de execução das variantes. Reporto cobertura e timeouts junto com os percentis.
- **Erros de recuperação e ajuste do modelo.** Cosseno alto entre embeddings pode aproximar instruções opostas, como apontou o [laboratório de vetores](docs/d03/lab01%20-%20vetores-do-meu-dominio/pares-surpreendentes.md). Incluo contrastes desse tipo ao avaliar recuperação. Num futuro modelo tabular, taxa de aprendizado e limiar de decisão são ajustados em treino e validação, com avaliação final no conjunto de espera. O [laboratório de gradiente](docs/d03/lab02%20-%20descida-de-gradiente/anotacoes.md) mostra como o tamanho do passo pode estabilizar ou fazer divergir o ajuste.

## Anexos

- [Notebook executado com comparação pareada, intervalo e poder](notebooks/03-estatistica.ipynb)
- [Acertos das duas variantes](data/casos/acertos.csv)
- [Casos e rótulos do piloto](data/casos/casos-estatistica.csv)
