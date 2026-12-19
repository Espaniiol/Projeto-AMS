# Roteiro 3 — publicar no Hugging Face Spaces

**Bloqueado para contas novas, medido em 04/09/2026:** a criação de Space
Docker devolve **`402 Payment Required`** — *"hosting Gradio and Docker Spaces
on free cpu-basic requires a PRO subscription"*. **Quem já tiver conta com
assinatura usa este roteiro como está; quem não tiver, usa o roteiro 1
(Render) ou o 2 (túnel).** Use a rota 2 se quiser publicar sem conta nenhuma.

**A correção do registro antigo, com a data:** em jul–ago/2026 o plano
gratuito de Space Docker **não exigia cartão** — era a primeira opção do mapa.
A política mudou sem aviso entre a conferência e 04/09/2026, e é por isso que
este roteiro desce de posição sem ser apagado: **ele volta a valer se a
política mudar de novo**, e o mapa do gratuito existe para registrar essas
idas e vindas.

O que não mudou: suspende só depois de **48 h** sem interação, acorda em
**1 a 2 minutos**, dá **16 GB de memória**. A ressalva de sempre: **o espaço
é público** — publique com a base vazia e apenas as rotas de saúde e de
decisão de exemplo (slide 24), e isso não custa nota nenhuma.

**O que muda em relação a rodar na sua máquina:** a porta vem do provedor, o
segredo entra pela interface (nunca na imagem), e o disco é efêmero — nada de
gravar arquivo local (slide 17).

## Passo a passo

1. **Conta:** crie a conta em huggingface.co (e-mail e senha; sem cartão).
2. **Espaço:** `New Space` → nome (`api-do-projeto`, por exemplo) → escolha
   **Docker** como tipo de Space → licença à sua escolha → `Create Space`.
3. **Chave de acesso:** `Settings` da SUA CONTA (não a do Space) →
   `Access Tokens` → `Create new token`, com permissão de **escrita**. Copie o
   valor agora: ele só aparece uma vez. Guarde-o como você guarda as outras
   chaves do curso — **fora da pasta do projeto** —, porque é ele que autoriza
   publicar em seu nome.
4. **Arquivos:** envie o projeto pelo navegador (`Add file` → `Upload files`)
   ou, preferindo linha de comando, envie por Git usando a chave do passo
   anterior como senha. O que precisa estar na raiz: `Dockerfile` (o de
   publicação do laboratório), `servidor.py`, `src/`, `api/`,
   `requirements.txt`. **Nem pense em enviar o `.env`** — o `.gitignore` já o
   exclui; confira antes do envio.
5. **Porta:** o Spaces consulta o serviço numa porta declarada nos metadados
   do Space (no `README.md` do repositório, entre as linhas `---`):
   ```yaml
   ---
   app_port: 8000
   ---
   ```
   Seu `servidor.py` já lê a porta do ambiente com reserva — a declaração do
   Space e a reserva do código são a mesma conversa.
6. **Segredos:** `Settings` → `Variables and secrets` → cadastre `BANCO_URL`
   (a conexão do banco gerenciado do SEU perfil) e qualquer outra variável de
   configuração como **Secret**. Segredo no repositório é o defeito número
   dois da devolutiva (slide 4); na interface do provedor ele entra por fora
   da imagem, e trocá-lo é reiniciar, não reconstruir (slide 20).
7. **Espere a construção:** a aba `Logs` do Space mostra a construção da
   imagem e a subida. Primeira publicação leva alguns minutos.
8. **O teste que vale (slide 23):** abra `https://<seu-espaco>.hf.space/health`
   numa **aba anônima** — sem sessão, sem login. Se a aba anônima vê, o
   professor vê. Registre a URL na entrega.

## O que registrar na folha

O tempo do envio até a primeira resposta (pergunta 1), e o que apareceu na
aba `Logs` quando algo falhou (pergunta 3). O banco agora está **longe**: se
`/health` acusa `banco: falhou`, o lugar do ajuste é a variável `BANCO_URL`
cadastrada no passo 5 — não o código (slide 22, quarta pergunta).

## Quando este roteiro não é o seu

Se o seu sistema precisar ser chamado em horário imprevisível, o despertar de
1–2 minutos aqui ainda é tolerável; o que não é tolerável é o Render hibernar
em 15 minutos (roteiro 1). Sem conta nenhuma, o roteiro 2 (túnel) resolve a
demonstração da aula.
