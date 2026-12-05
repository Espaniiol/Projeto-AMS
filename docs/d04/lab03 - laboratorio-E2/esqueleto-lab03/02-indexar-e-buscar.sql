-- Crie o índice depois de carregar os 50 vetores.
CREATE INDEX IF NOT EXISTS documentos_vetor_hnsw
    ON documentos USING hnsw (vetor vector_cosine_ops);

-- Vizinhos do trecho de consulta, incluindo o próprio trecho.
SELECT caminho, trecho, criado_em, vetor <=> (SELECT vetor FROM documentos WHERE caminho = 'brutos/os-003.txt') AS distancia
FROM documentos
ORDER BY distancia
LIMIT 5;

-- Mesma distância de cosseno, restrita aos documentos de 2026 em diante.
SELECT caminho, trecho, criado_em, vetor <=> (SELECT vetor FROM documentos WHERE caminho = 'brutos/os-003.txt') AS distancia
FROM documentos
WHERE criado_em >= TIMESTAMPTZ '2026-01-01 00:00:00+00'
ORDER BY distancia
LIMIT 5;
