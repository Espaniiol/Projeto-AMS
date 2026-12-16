-- Cinco vizinhos por cosseno dentro dos 50 trechos AI4I do projeto AMS.
-- A referência padrão é o primeiro trecho selecionado com falha TWF.
SELECT caminho,
       trecho,
       criado_em,
       vetor <=> (
           SELECT vetor FROM documentos
           WHERE caminho = 'brutos/ai4i-udi-000078.txt'
       ) AS distancia_cosseno
FROM documentos
WHERE caminho LIKE 'brutos/ai4i-%'
ORDER BY distancia_cosseno
LIMIT 5;
