"""Modelos de dados (Pydantic) para as respostas estruturadas do assistente."""

from typing import List, Literal

from pydantic import BaseModel, Field


class SugestaoResposta(BaseModel):
    tom: str = Field(description="Rótulo curto do tom, ex: 'descontraído', 'direto', 'encerrar de boa'")
    texto: str = Field(description="A mensagem pronta, em primeira pessoa, para o dono copiar e enviar")
    porque: str = Field(description="Uma frase explicando por que essa resposta encaixa")


class RespostaDoAssistente(BaseModel):
    sugestoes: List[SugestaoResposta]


class SinalDeGolpe(BaseModel):
    tipo: str = Field(description="Categoria do sinal, ex: 'pedido de dinheiro', 'sair do app', 'foto suspeita'")
    trecho: str = Field(description="Citação curta da conversa que evidencia o sinal (ou '' se não houver trecho literal)")
    gravidade: Literal["baixo", "medio", "alto"]
    explicacao: str = Field(description="Por que isso é um sinal de alerta, em uma frase")


class RelatorioDeGolpe(BaseModel):
    nivel_de_risco: Literal["baixo", "medio", "alto"]
    resumo: str = Field(description="Uma ou duas frases resumindo a avaliação")
    sinais: List[SinalDeGolpe]
    recomendacao: str = Field(description="O que o usuário deveria fazer a seguir, de forma prática e prudente")
