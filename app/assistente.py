"""Núcleo que fala com a API da Claude para (1) sugerir respostas e (2) detectar golpes.

Nada aqui se conecta ao Grindr. A entrada é sempre um texto de conversa que o
usuário colou; a saída são sugestões/alertas que o usuário revisa.
"""

import anthropic

from .modelos import RelatorioDeGolpe, RespostaDoAssistente
from .prompts import SISTEMA_GOLPE, montar_sistema_resposta
from .preferencias import carregar_preferencias, preferencias_em_texto

MODELO = "claude-opus-4-8"

# Um único cliente reaproveitado. A chave vem da variável de ambiente
# ANTHROPIC_API_KEY (carregada do .env pelo main.py).
_cliente = anthropic.Anthropic()


def sugerir_respostas(conversa: str) -> RespostaDoAssistente:
    """Recebe a conversa colada e devolve 2–3 respostas prontas no estilo do dono."""
    prefs = preferencias_em_texto(carregar_preferencias())
    sistema = montar_sistema_resposta(prefs)

    resposta = _cliente.messages.parse(
        model=MODELO,
        max_tokens=2000,
        thinking={"type": "adaptive"},
        system=sistema,
        messages=[
            {
                "role": "user",
                "content": (
                    "Aqui está a conversa até agora (a última mensagem é da outra "
                    "pessoa, esperando minha resposta):\n\n"
                    f"{conversa}\n\n"
                    "Sugira de 2 a 3 respostas que EU poderia enviar."
                ),
            }
        ],
        output_format=RespostaDoAssistente,
    )
    return resposta.parsed_output


def detectar_golpe(conversa: str) -> RelatorioDeGolpe:
    """Recebe a conversa colada e devolve um relatório de sinais de golpe."""
    resposta = _cliente.messages.parse(
        model=MODELO,
        max_tokens=2000,
        thinking={"type": "adaptive"},
        system=SISTEMA_GOLPE,
        messages=[
            {
                "role": "user",
                "content": (
                    "Analise esta conversa em busca de sinais de golpe ou "
                    "catfishing:\n\n"
                    f"{conversa}"
                ),
            }
        ],
        output_format=RelatorioDeGolpe,
    )
    return resposta.parsed_output
