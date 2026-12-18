# Laboratório 04 — folha de observação

## 1. A documentação automática mostra os dois modelos?

Sim. Em /docs, os modelos da rota de decisão são Caso (entrada) e Decisao (saída). O esquema também inclui LeituraSensor e tipos auxiliares.

## 2. Em quantos segundos a saúde acusa a queda do banco?

0 s na medição do teste oficial. O valor é arredondado pelo teste e pode variar entre máquinas.

Saída do teste
> a rota acusa 'falhou' no banco e só nele; pronto=False

Após reiniciar o banco, o teste confirmou pronto=True.

## 3. O que acontece com uma entrada gigante?

Enviados 4.940.000 caracteres em texto. A rota respondeu HTTP 422. O limite de 10.000 caracteres impede que o texto seja aceito para processamento. Em produção, convém limitar também o corpo da requisição no servidor ou proxy.

Resposta da rota (campo input omitido para evitar reproduzir os 4,94 milhões de caracteres)
```json
{
  "detail": [
    {
      "type": "string_too_long",
      "loc": [
        "body",
        "texto"
      ],
      "msg": "String should have at most 10000 characters",
      "ctx": {
        "max_length": 10000
      }
    }
  ]
}
```

## 4. A mensagem para tipo errado ajuda?

Sim. Ao enviar prioridade: "alta", a rota respondeu HTTP 422. A mensagem identifica o campo prioridade e informa que ele deve ser inteiro. Deve-se enviar um número de 1 a 5.

Resposta da rota
```json
{
  "detail": [
    {
      "type": "int_parsing",
      "loc": [
        "body",
        "prioridade"
      ],
      "msg": "Input should be a valid integer, unable to parse string as an integer",
      "input": "alta"
    }
  ]
}
```

## Rota utilizada

Execução local com Docker Compose e banco exclusivo do Lab04. Saída completa em saida-lab04.txt.
