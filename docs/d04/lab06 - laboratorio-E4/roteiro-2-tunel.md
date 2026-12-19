# Roteiro 2 — o túnel

**A segunda opção do mapa do gratuito (§1), e rota de primeira classe desde
04/09/2026** — não exige conta, não exige cartão, e não depende de página de
preços de ninguém: é a única rota que nenhum provedor pode revogar. A nota do
professor do slide 21 continua mandando oferecê-la nos cinco minutos finais
para quem não conseguiu publicar; com a troca de ordem, ela é também o caminho
direto de quem esbarra em exigência de cartão no cadastro do Render (roteiro
1, passo 1). O TryCloudflare abre um **túnel público** para o serviço rodando
na sua máquina. O túnel vive enquanto o comando estiver rodando — **ele não é
publicação permanente: o que ele entrega é a prova do critério ao pé da
letra, a API alcançável de fora por requisição sem credencial.**

**O teto que não está na porta de entrada, dito logo na primeira tela:**
**200 requisições simultâneas**. Acima disso o túnel devolve **HTTP 429** —
o erro vem DO TÚNEL, e não do seu código. Sem saber, a pessoa lê o 429 como
defeito da própria API e passa a consertar o que não está quebrado.

**O que muda em relação aos outros roteiros:** o serviço NÃO sai da sua
máquina. O que a pessoa do outro lado alcança é um endereço público que
atravessa o túnel até o seu computador — desligou a máquina ou fechou o
comando, o endereço morre.

## Passo a passo

1. **Suba o serviço localmente**, como nos laboratórios anteriores (a API de
   pé na porta 8000, `docker compose up -d` do seu projeto).
2. **Instale o cloudflared** — o programa de linha de comando da Cloudflare;
   o site deles tem o instalador para o seu sistema (procure "cloudflared" na
   documentação oficial). Uma vez só.
3. **Abra o túnel:**
   ```
   cloudflared tunnel --url http://localhost:8000
   ```
   O comando imprime na tela um endereço público aleatório
   (`https://…-…-….trycloudflare.com`). É ESE endereço que você registra.
4. **O teste que vale (slide 23):** abra `<endereço>/health` numa **aba
   anônima** em outro dispositivo ou peça a um colega para abrir — a prova é
   que alguém sem nenhuma credencial sua vê o serviço responder.
5. **Registre a URL na entrega** e escreva ao lado que é um túnel: o endereço
   não sobrevive ao encerramento do comando, e isso está dito na entrega.

## Segredos aqui

O túnel não tem interface de segredos — porque não precisa: o serviço roda
com o `.env` da sua máquina, que nunca saiu dela. A regra do slide 20 segue
de pé por outro caminho: nenhuma credencial no endereço, nenhuma na tela, e
o `.env` que o túnel usa é o mesmo que o Docker já usa de sempre.

## O que o túnel não é

O endereço muda A CADA execução do comando, o serviço depende da sua máquina
estar ligada, e o teto de 200 simultâneas é do túnel, não seu. Para a
demonstração e para o critério do slide 21, basta. Para a semana de testes
do projeto, os roteiros 1 (Render) e 3 (Spaces) são a resposta.
