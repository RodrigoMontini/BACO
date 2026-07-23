"""Carrega as preferências do usuário (o 'treino' do assistente).

As preferências ficam num arquivo JSON local (preferencias.json). Se ele não
existir, usamos o exemplo — o app continua funcionando, só com sugestões mais
genéricas.
"""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARQ_PREFERENCIAS = RAIZ / "preferencias.json"
ARQ_EXEMPLO = RAIZ / "preferencias.exemplo.json"


def carregar_preferencias() -> dict:
    """Lê preferencias.json; cai para o exemplo se não houver arquivo próprio."""
    caminho = ARQ_PREFERENCIAS if ARQ_PREFERENCIAS.exists() else ARQ_EXEMPLO
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)
    except (OSError, json.JSONDecodeError):
        return {}
    # Remove chaves de documentação interna antes de mandar para o modelo.
    return {k: v for k, v in dados.items() if not k.startswith("_")}


def preferencias_em_texto(prefs: dict) -> str:
    """Serializa as preferências de forma legível para injetar no prompt."""
    if not prefs:
        return "(Nenhuma preferência configurada — use um tom neutro e educado.)"
    return json.dumps(prefs, ensure_ascii=False, indent=2)
