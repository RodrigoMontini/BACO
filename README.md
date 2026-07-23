# Assistente de Conversas

Uma ferramenta simples para **te ajudar a responder e a se proteger** em apps de
paquera — sem se conectar à sua conta e sem enviar nada sozinho.

Você cola uma conversa e a mesma tela te devolve, ao mesmo tempo:

- 🕵️ **Detector de golpe** — aponta sinais de golpe/catfishing (pedido de
  dinheiro, "me chama em tal plataforma", foto suspeita, pressa demais, etc.),
  com nível de risco e trechos como evidência.
- 💬 **Respostas sugeridas** — 2 a 3 respostas prontas **no seu estilo** (que você
  configura em `preferencias.json`), com um botão de copiar em cada uma.

Você lê, escolhe, clica em **Copiar** e cola de volta no app manualmente.

## O que esta ferramenta NÃO faz (de propósito)

- ❌ Não acessa nem se conecta à sua conta do Grindr (ou de qualquer app).
- ❌ Não envia mensagens, fotos, nem se passa por você automaticamente.
- ❌ Não marca encontros. Quem decide e marca é você.

Essas escolhas são intencionais: elas mantêm você no controle, evitam violar os
Termos de Serviço dos apps (o que dá banimento) e evitam agendar um encontro
físico sem a sua revisão.

## Como rodar

Pré-requisito: Python 3.10+ e uma chave da API da Claude
(https://console.anthropic.com/ → API Keys).

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Configurar a chave da API
cp .env.example .env
# edite o .env e cole sua ANTHROPIC_API_KEY

# 3. (Opcional, recomendado) Personalizar o seu estilo
cp preferencias.exemplo.json preferencias.json
# edite preferencias.json com o seu jeito, seus limites e regras de segurança

# 4. Subir o app
python -m app.main
```

Depois abra no navegador: http://127.0.0.1:8000

## Como usar

1. Copie a conversa do app e cole na caixa de texto.
2. Clique em **Analisar conversa**.
3. Veja os sinais de golpe e as respostas sugeridas.
4. Clique em **Copiar** na resposta que gostou e cole de volta no app.

## Privacidade

- As suas preferências ficam só no seu computador (`preferencias.json`).
- O texto da conversa é enviado à API da Claude apenas no momento da análise,
  para gerar as sugestões — como em qualquer app que usa a API.
- Nada é publicado, salvo em banco de dados, nem compartilhado com terceiros.

## Bot do Telegram (assistente que responde sozinho)

Além do assistente que sugere respostas, tem um **chatbot de Telegram** que
conversa com as pessoas sozinho — sempre deixando claro que é o **seu
assistente** (um robô), nunca fingindo ser você. Quando a conversa evolui para
marcar um encontro, ele avisa que vai passar para você confirmar (não marca
sozinho).

Ele roda no **Telegram** (canal onde bots são oficiais e permitidos). Não se
conecta ao Grindr.

Como rodar:

```bash
# 1. Crie um bot no Telegram: fale com o @BotFather, mande /newbot, siga os
#    passos e copie o token que ele te der.

# 2. Instale as dependências (se ainda não instalou)
pip install -r requirements.txt

# 3. No .env, preencha TELEGRAM_BOT_TOKEN e ANTHROPIC_API_KEY
cp .env.example .env   # e edite

# 4. (Opcional) Personalize como o bot se apresenta e conversa
cp persona.exemplo.json persona.json   # e edite

# 5. Suba o bot
python bot_telegram.py
```

Depois é só procurar o seu bot no Telegram pelo nome que você deu e mandar
`/start`.

## Estrutura

```
app/
  main.py           # servidor web (FastAPI) + página única
  assistente.py     # chamadas à API da Claude (respostas + detector de golpe)
  prompts.py        # instruções das duas funções
  modelos.py        # formato das respostas estruturadas
  preferencias.py   # carrega o seu "treino" (preferencias.json)
  static/index.html # a interface (uma tela só)
preferencias.exemplo.json  # modelo do seu perfil/estilo
```
