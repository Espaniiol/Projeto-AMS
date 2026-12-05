# Folha de observação — Laboratório 03

Perfil leve. Executei os SQLs do esqueleto no Neon do Projeto-AMS. A tabela `documentos` recebeu 50 vetores de 384 dimensões do conjunto de oficina fornecido no curso.

## 1. Os cinco mais próximos fazem sentido para um humano?

Usei `brutos/os-003.txt` como consulta. A ordem descreve um carro que não pega de manhã mesmo após a troca da bateria. O primeiro resultado é a própria referência, com distância zero.

| Ordem | Arquivo | Distância de cosseno | Avaliação |
| --- | --- | ---: | --- |
| 1 | `brutos/os-003.txt` | 0,0000 | Sim, é o próprio trecho de consulta. |
| 2 | `brutos/os-038.txt` | 0,3494 | Em parte. Descreve um problema de funcionamento do motor, no trânsito. |
| 3 | `brutos/os-025.txt` | 0,3819 | Não. Trata de vazamento nos amortecedores. |
| 4 | `brutos/os-048.txt` | 0,3994 | Não. Trata de medidas de pneus e dificuldade de manobra. |
| 5 | `brutos/os-010.txt` | 0,3997 | Não. Trata de ruído na suspensão traseira. |

Dois resultados me surpreenderam. O trecho técnico `os-004`, que eu esperava ver perto da referência, ficou de fora. Já o vazamento de amortecedores de `os-025` entrou em terceiro, embora seja um problema de suspensão.

### Busca com filtro de data na mesma consulta

Com `WHERE criado_em >= TIMESTAMPTZ '2026-01-01 00:00:00+00'`, saíram `os-003` e `os-010`, ambos de 2025. Entraram `os-015` e `os-021`. O vetor de referência continuou sendo o do `os-003`.

| Ordem | Arquivo | Data em UTC | Distância de cosseno |
| --- | --- | --- | ---: |
| 1 | `brutos/os-038.txt` | 2026-06-07 | 0,3494 |
| 2 | `brutos/os-025.txt` | 2026-03-11 | 0,3819 |
| 3 | `brutos/os-048.txt` | 2026-08-13 | 0,3994 |
| 4 | `brutos/os-015.txt` | 2026-01-03 | 0,4101 |
| 5 | `brutos/os-021.txt` | 2026-02-12 | 0,4143 |

## 2. Algum resultado óbvio ficou de fora?

Sim. O `os-004` relata dificuldade de partida a frio e várias tentativas para ligar o motor de manhã. É a mesma queixa do `os-003` em termos técnicos. Uma hipótese para a posição é que expressões como «não pega» e a menção à bateria na versão informal tenham afetado a representação. O resultado mostra a ausência entre os cinco, mas não identifica a causa exata.

## 3. O que muda quando troco a medida de distância?

Ao trocar `<=>` por `<->`, obtive os mesmos cinco arquivos na mesma ordem. As distâncias euclidianas foram 0,0000, 0,8359, 0,8739, 0,8938, 0,8940. Para vetores de norma 1, a distância euclidiana ao quadrado é duas vezes a distância de cosseno. As duas medidas produzem então a mesma ordem.

## 4. Quanto tempo leva com e sem índice?

`EXPLAIN ANALYZE` mediu **0,1100 ms antes da criação** e **0,0740 ms após a criação** do HNSW. Nos dois casos, o plano mostrou `Seq Scan` e `Sort`. Com apenas 50 linhas, o PostgreSQL escolheu ler e ordenar a tabela nas duas execuções. A diferença observada não mede um ganho do índice.

## Procedência dos vetores

| Origem | Quantidade | Modelo | Dimensão | Normalização | Geração |
| --- | ---: | --- | ---: | --- | --- |
| Queixas de oficina do pacote do curso | 50 | `sentence-transformers/all-MiniLM-L6-v2` | 384 | Norma 1 | Setembro de 2026 |

Usei o esqueleto, os vetores e o executor SQL fornecidos pelo curso. Os resultados e tempos acima foram medidos no Neon.
