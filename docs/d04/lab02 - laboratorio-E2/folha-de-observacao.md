# Folha de observação — Laboratório 02

**1. Como a aplicação alcança o banco?**

No container da aplicação, o host da conexão é `banco`, o nome do serviço na rede do Compose. A conexão retornou o host e o banco consultado (`SELECT current_database()`):

    banco projeto

**2. Quanto tempo levou para aceitar conexões?**

5.14 s entre o início do container e a mensagem de prontidão do servidor definitivo na primeira subida com volume novo. O servidor temporário usado na inicialização foi excluído da medição.

    docker inspect (State.StartedAt): 2026-12-05T12:22:28.920531888Z
    docker compose logs --timestamps banco:
    banco-1  | 2026-12-05T12:22:34.057545792Z 2026-12-05 12:22:34.057 UTC [1] LOG:  database system is ready to accept connections

**3. O que aconteceu após derrubar e subir o conjunto?**

O volume nomeado preservou as visitas. A aplicação também registra uma visita automaticamente a cada subida.

    docker compose run --rm app (antes): resultado: visita numero 2 registrada no banco
    docker compose down
    docker compose up -d
    docker compose run --rm app (depois): resultado: visita numero 4 registrada no banco

**4. O que aconteceu após apagar o volume?**

Ao executar `down -v`, o Compose removeu o volume de teste. Na subida seguinte o PostgreSQL inicializou uma base nova. O log da primeira execução automática da aplicação foi:

    docker compose logs --no-log-prefix app
    resultado: visita numero 1 registrada no banco

Usei o perfil completo, o esqueleto de Compose e a demonstração fornecida para o AMS. Os comandos acima abreviam a opção `-f infra/docker-compose.completo.yml`.
