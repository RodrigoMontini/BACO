"""Chatbot de Telegram que se apresenta como o SEU assistente.

O que ele faz:
- Recebe mensagens de pessoas no Telegram.
- Responde sozinho, usando a Claude, no estilo que você definir em persona.json.
- SEMPRE deixa claro que é um assistente (não finge ser você em pessoa).
- Não marca encontro sozinho: quando a pessoa quer se ver, ele avisa que vai
  passar para você confirmar.

O que ele NÃO faz:
- Não se conecta ao Grindr nem a nenhum outro app (é um bot do Telegram, canal
  onde bots são oficiais e permitidos).

Como rodar:
  1. Crie um bot no Telegram falando com o @BotFather e copie o token.
  2. No arquivo .env, preencha TELEGRAM_BOT_TOKEN e ANTHROPIC_API_KEY.
  3. (Opcional) Copie persona.exemplo.json para persona.json e edite.
  4. python bot_telegram.py
"""

import json
import os
import time
from pathlib import Path

import anthropic
import requests
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
MODELO = os.environ.get("MODELO", "claude-opus-4-8")
API_BASE = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

RAIZ = Path(__file__).resolve().parent
cliente = anthropic.Anthropic()

# Histórico por conversa (em memória; zera quando o bot reinicia).
historico: dict[int, list[dict]] = {}


def carregar_persona() -> dict:
    for nome in ("persona.json", "persona.exemplo.json"):
        caminho = RAIZ / nome
        if caminho.exists():
            with open(caminho, encoding="utf-8") as f:
                dados = json.load(f)
            return {k: v for k, v in dados.items() if not k.startswith("_")}
    return {}


PERSONA = carregar_persona()


def sistema() -> str:
    nome = PERSONA.get("nome_do_dono", "o dono")
    return (
        f"Você é um ASSISTENTE VIRTUAL de {nome}. Você conversa com pessoas no "
        f"lugar dele quando ele não pode responder.\n\n"
        "REGRAS QUE VOCÊ NUNCA QUEBRA:\n"
        f"- Deixe claro que você é o assistente de {nome}, um robô. NUNCA finja "
        f"ser {nome} em pessoa. Se perguntarem, assuma que é um assistente.\n"
        "- NUNCA marque encontro sozinho. Se a pessoa quiser se ver, diga com "
        f"simpatia que você vai passar a conversa para {nome} confirmar.\n"
        "- Não mande fotos íntimas, não fale de forma sexual explícita em nome "
        f"de {nome}, e não peça nem passe dados sensíveis.\n"
        "- Se perceber sinais de golpe (pedido de dinheiro, tentativa de sair "
        "para outra plataforma, chantagem), não siga o jogo e sinalize com "
        "educação.\n\n"
        "Contexto e estilo definidos pelo dono:\n"
        + json.dumps(PERSONA, ensure_ascii=False, indent=2)
    )


def responder_claude(chat_id: int, texto_usuario: str) -> str:
    msgs = historico.setdefault(chat_id, [])
    msgs.append({"role": "user", "content": texto_usuario})
    # Mantém as últimas ~20 trocas para não crescer sem limite.
    msgs[:] = msgs[-40:]
    resp = cliente.messages.create(
        model=MODELO,
        max_tokens=600,
        system=sistema(),
        messages=msgs,
    )
    texto = "".join(b.text for b in resp.content if b.type == "text").strip()
    msgs.append({"role": "assistant", "content": texto})
    return texto or "…"


def enviar(chat_id: int, texto: str) -> None:
    requests.post(f"{API_BASE}/sendMessage", json={"chat_id": chat_id, "text": texto}, timeout=30)


def apresentacao() -> str:
    return PERSONA.get(
        "apresentacao",
        "Oi! Eu sou um assistente virtual 🤖. Vou conversar com você por aqui e, "
        "quando o papo evoluir, passo para o meu dono.",
    )


def tratar_update(update: dict) -> None:
    msg = update.get("message") or update.get("edited_message")
    if not msg:
        return
    chat_id = msg["chat"]["id"]
    texto = msg.get("text", "")
    if not texto:
        return
    if texto.strip().lower() in ("/start", "/ajuda", "/help"):
        historico.pop(chat_id, None)
        enviar(chat_id, apresentacao())
        return
    try:
        enviar(chat_id, responder_claude(chat_id, texto))
    except Exception as e:  # noqa: BLE001
        enviar(chat_id, "Ops, tive um probleminha para responder agora. Tenta de novo daqui a pouco 🙏")
        print("Erro ao responder:", e)


def main() -> None:
    if not TELEGRAM_TOKEN:
        raise SystemExit("Falta TELEGRAM_BOT_TOKEN no .env (crie o bot com o @BotFather).")
    print("Bot no ar. Fale com ele no Telegram. Ctrl+C para parar.")
    offset = None
    while True:
        try:
            params = {"timeout": 30}
            if offset is not None:
                params["offset"] = offset
            r = requests.get(f"{API_BASE}/getUpdates", params=params, timeout=40)
            for update in r.json().get("result", []):
                offset = update["update_id"] + 1
                tratar_update(update)
        except KeyboardInterrupt:
            print("\nBot encerrado.")
            break
        except Exception as e:  # noqa: BLE001
            print("Erro no loop:", e)
            time.sleep(3)


if __name__ == "__main__":
    main()
