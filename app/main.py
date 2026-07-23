"""Servidor web do assistente de conversas.

Sobe uma página única: você cola a conversa e recebe, ao mesmo tempo, os sinais
de golpe e as respostas sugeridas. Nada é enviado a nenhum app; você copia a
resposta que quiser e cola no Grindr manualmente.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()

from .assistente import detectar_golpe, sugerir_respostas  # noqa: E402  (após load_dotenv)

app = FastAPI(title="Assistente de Conversas")

ESTATICOS = Path(__file__).resolve().parent / "static"


class EntradaConversa(BaseModel):
    conversa: str


@app.get("/")
def home():
    return FileResponse(ESTATICOS / "index.html")


@app.post("/api/respostas")
def api_respostas(entrada: EntradaConversa):
    return sugerir_respostas(entrada.conversa).model_dump()


@app.post("/api/golpe")
def api_golpe(entrada: EntradaConversa):
    return detectar_golpe(entrada.conversa).model_dump()


app.mount("/static", StaticFiles(directory=ESTATICOS), name="static")


def main():
    import uvicorn

    porta = int(os.environ.get("PORT", "8000"))
    uvicorn.run("app.main:app", host="127.0.0.1", port=porta, reload=False)


if __name__ == "__main__":
    main()
