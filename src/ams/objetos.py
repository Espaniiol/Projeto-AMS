"""Cliente S3 para o armazenamento de arquivos do AMS.

As mesmas funções atendem ao MinIO local e a um serviço compatível com S3,
como o Supabase Storage, com endereços e credenciais fornecidos pelo ambiente.
"""
from __future__ import annotations

import os

import boto3

PREFIXOS = ("brutos", "processados", "indices", "modelos", "avaliacao")
MARCADOR = "LEIA-ME.txt"


def bucket() -> str:
    return os.environ.get("OBJETOS_BUCKET", "ams")


def cliente():
    endpoint = os.environ.get("OBJETOS_URL", "").strip()
    access_key = os.environ.get("OBJETOS_ACCESS_KEY", "").strip()
    secret_key = os.environ.get("OBJETOS_SECRET_KEY", "").strip()
    if not endpoint or not access_key or not secret_key:
        raise RuntimeError(
            "armazenamento não configurado: preencha OBJETOS_URL, "
            "OBJETOS_ACCESS_KEY e OBJETOS_SECRET_KEY em infra/.env"
        )
    regiao = os.environ.get("OBJETOS_REGION", "").strip() or "us-east-1"
    return boto3.client(
        "s3", endpoint_url=endpoint, region_name=regiao,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
    )


def garantir_estrutura(cli=None) -> list[str]:
    """Cria o bucket e os cinco prefixos, de modo repetível."""
    cli = cli or cliente()
    nome = bucket()
    existentes = {item["Name"] for item in cli.list_buckets().get("Buckets", [])}
    if nome not in existentes:
        cli.create_bucket(Bucket=nome)
    criados = []
    for prefixo in PREFIXOS:
        chave = f"{prefixo}/{MARCADOR}"
        encontrados = cli.list_objects_v2(Bucket=nome, Prefix=chave).get("KeyCount", 0)
        if encontrados == 0:
            cli.put_object(
                Bucket=nome, Key=chave,
                Body=f"Prefixo {prefixo} do projeto AMS.\n".encode("utf-8"),
            )
            criados.append(prefixo)
    return criados
