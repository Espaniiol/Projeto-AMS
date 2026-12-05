# Folha de observação — Laboratório 01

**As quatro perguntas do slide 33, cada uma com o número que a sustenta.**
Respondidas por escrito, fazem parte da entrega.

**1. Quanto tempo levou a primeira construção? E a segunda?**

Primeira: 167.59 s · Segunda: 1.77 s

A diferença entre as duas é um conceito, não sorte. Qual?

O Docker reutilizou as camadas da primeira construção pelo cache.

**2. Qual o tamanho final da imagem, em megabytes?**

(`docker images lab01`)

378.9 MB

**3. O que aconteceu quando você alterou uma linha do código?**

Altere uma linha em `src/`, construa de novo e anote o tempo: 0.57 s.
O que NÃO foi refeito nessa construção?

A cópia do código mudou. O Docker reutilizou a instalação das dependências.

**4. E quando alterou o arquivo de dependências?**

Acrescente uma linha em `requirements.txt` (pode ser `rich`), construa de novo
e anote o tempo: 159.89 s.
O que essa construção refez que a anterior não refez?

Um comentário adicional alterou o conteúdo de requirements.txt. O Docker executou o pip novamente, embora a lista de pacotes fosse a mesma.

---

**E, se você usou uma das camadas de apoio** (o esqueleto ou a solução), ou a
rota gravada da pasta `gravado/`, registre aqui qual — sem penalidade nenhuma;
é informação para o professor, não nota:

Usei o esqueleto do curso e adaptei a demonstração à linha de base do AMS. Medi as quatro construções no Docker Desktop, usando cópias temporárias para as alterações experimentais.
