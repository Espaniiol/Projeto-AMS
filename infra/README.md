# Infraestrutura do AMS — AO01

O projeto oferece dois perfis. **Completo** executa Postgres/pgvector, MinIO e a API no Docker. **Leve** executa apenas a API; Neon e um armazenamento compatível com S3 ficam gerenciados. O projeto já usa o Neon no Lab02/03, então o perfil leve evita operar banco local no dia a dia.

## Preparação

Na raiz do repositório, crie `infra/.env` a partir do exemplo somente se ele ainda não existir:

```sh
cp infra/.env.example infra/.env
```

Se você já tem `infra/.env` do Lab02, **não o substitua**: mantenha as credenciais existentes e acrescente as variáveis que faltam comparando com `infra/.env.example`.

O arquivo `infra/.env` é local e nunca deve ir ao Git. No perfil completo, preencha `POSTGRES_PASSWORD`, `OBJETOS_ACCESS_KEY` e `OBJETOS_SECRET_KEY`; deixe `BANCO_URL` e `OBJETOS_URL` vazias. No leve, preencha `BANCO_URL` (Neon) e a URL/chaves do serviço S3; deixe `POSTGRES_PASSWORD` vazia. Não compartilhe essas credenciais.

## Perfil completo (Docker local)

```sh
docker compose --env-file infra/.env -f infra/docker-compose.yml up --build --wait
```

A aplicação fica em `http://localhost:8000`; `/saude` informa se a API iniciou. O banco publica a porta somente em `127.0.0.1` para permitir que a ferramenta do Lab03 rode na máquina. Dentro da rede Docker, a API usa `banco` como host do Postgres e `objetos` como host S3. Os dados ficam em volumes nomeados.

```sh
docker compose --env-file infra/.env -f infra/docker-compose.yml exec app python scripts/verifica_stack.py
```

O verificador deve ser executado dentro do container, pois os nomes `banco` e `objetos` só resolvem na rede do Compose. Ele confirma conexão, extensão e acesso ao armazenamento; a checagem da tabela também confirma quantos vetores foram carregados.

## Perfil leve (serviços gerenciados)

Configure `BANCO_URL` do Neon e `OBJETOS_URL`, `OBJETOS_REGION` e as chaves S3 do armazenamento gerenciado no `infra/.env`:

```sh
docker compose --env-file infra/.env -f infra/docker-compose.leve.yml up --build --wait
docker compose --env-file infra/.env -f infra/docker-compose.leve.yml exec app python scripts/verifica_stack.py
```

O verificador roda dentro do container para receber as variáveis do Compose. No Neon, confirme que `vector` está habilitada e que `documentos` existe. As chaves são lidas pelo processo; não as cole em comandos que serão compartilhados nem em arquivos versionados.

## Busca de cinco vizinhos (item 5)

## Corpus vetorial do domínio AMS

O repositório inclui 50 trechos construídos a partir de registros do AI4I 2020, com os sensores e os rótulos de falha traduzidos para texto em português. Os vetores têm 384 dimensões e são gerados offline com `HashingVectorizer` (unigramas e bigramas, norma L2). Essa é uma representação lexical determinística, sem modelo semântico: termos iguais ou próximos por combinação de palavras tendem a ficar próximos, mas paráfrases e sinônimos podem não ser recuperados. A fonte e o método estão em `data/ao01/FONTE.md`.

Os arquivos gerados estão versionados, então o clone não precisa baixar o dataset para executar a entrega. Para regenerá-los, tenha o AI4I completo em `data/raw/ai4i2020.csv` (use `python scripts/baixar-dados.py`) e rode `python scripts/gerar_vetores_ams.py`. Depois reconstrua a imagem e carregue o corpus:

```sh
docker compose --env-file infra/.env -f infra/docker-compose.leve.yml up --build --wait
docker compose --env-file infra/.env -f infra/docker-compose.leve.yml exec app python scripts/carregar_vetores_ams.py
```

A carga substitui apenas registros `brutos/ai4i-udi-*`; os 50 registros de oficina do Lab03 permanecem no banco. Para buscar os cinco vizinhos dentro do conjunto AI4I:

```sh
docker compose --env-file infra/.env -f infra/docker-compose.leve.yml exec app python scripts/buscar_vizinhos.py
```

Pode-se informar outro caminho AI4I como argumento. O script usa por padrão um trecho com falha TWF, mantém os candidatos dentro do corpus AI4I e ordena por distância de cosseno.

Para carregar o corpus num Postgres local, suba o perfil completo e execute:

```sh
docker compose --env-file infra/.env -f infra/docker-compose.yml exec app python scripts/carregar_vetores_ams.py
```

A imagem inclui os CSVs versionados do corpus.

Para parar os containers sem apagar os dados:

```sh
docker compose --env-file infra/.env -f infra/docker-compose.yml down
```

`down -v` apaga os volumes nomeados do Postgres e MinIO.

## Observações de execução (15/12/2026)

Executei o perfil leve com Neon e Supabase Storage.

- `docker compose ... up --build --wait --force-recreate`: **10,51 s**, incluindo a reconstrução incremental da imagem e espera pela saúde da API.
- `/saude`: `{"status":"ok","modo":"offline","dependencias":{"api":"ok","banco":"ok","objetos":"ok"}}`.
- Banco: PostgreSQL respondeu e informou pgvector **0.8.7**.
- Armazenamento: bucket **ams** acessível.
- `documentos`: **100 trechos** no total, dos quais **50 do corpus AI4I/AMS** e 50 exemplos de oficina preservados do Lab03.
- Erro observado antes do acerto: `An error occurred (404) when calling the ListBuckets operation: Not Found`. A URL do endpoint não incluía `/storage/v1/s3`; corrigi o caminho no `infra/.env` e recriei o container, que ficou `Healthy`.

A busca por cosseno do trecho AI4I `brutos/ai4i-udi-000078.txt` retornou:

| Ordem | Caminho | Distância | Leitura |
|---:|---|---:|---|
| 1 | `brutos/ai4i-udi-000078.txt` | 0,0000 | É a própria consulta, falha TWF. |
| 2 | `brutos/ai4i-udi-001510.txt` | 0,1318 | Falha TWF, desgaste 220 min, torque 37,7 Nm. |
| 3 | `brutos/ai4i-udi-001764.txt` | 0,1372 | Falha TWF, desgaste 209 min, torque 31,0 Nm. |
| 4 | `brutos/ai4i-udi-001997.txt` | 0,1389 | Falha TWF, desgaste 198 min, torque 38,2 Nm. |
| 5 | `brutos/ai4i-udi-002245.txt` | 0,1426 | Falha TWF, desgaste 203 min, torque 37,5 Nm. |

Os vizinhos compartilham o rótulo TWF e níveis parecidos de desgaste/torque. Como o `HashingVectorizer` é lexical, isto demonstra a busca no domínio, mas não mede compreensão semântica de um modelo de linguagem.
