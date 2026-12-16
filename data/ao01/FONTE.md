# Corpus vetorial AMS da AO01

Origem: `data/raw/ai4i2020.csv`; AI4I 2020 Predictive Maintenance Dataset, UCI, licença CC BY 4.0 (referência e atribuição em `data/FONTE.md`).

Foram selecionados 50 registros distintos (8 por modo de falha quando disponível, mais registros normais/ adicionais para completar o conjunto). Cada trecho traduz os sensores e rótulos do AI4I em texto. Vetores de 384 dimensões gerados offline com `sklearn.feature_extraction.text.HashingVectorizer`, unigramas e bigramas, normalizados em L2. É uma busca lexical determinística, sem modelo semântico; sinônimos e paráfrases podem não ficar próximos. Rode `python scripts/gerar_vetores_ams.py` para regenerar os CSVs.
