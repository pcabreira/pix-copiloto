"""API do MVP. SEM autenticação: usar apenas localmente."""
import uuid

from fastapi import FastAPI, HTTPException
from langgraph.types import Command
from pydantic import BaseModel, Field

from .grafo import construir

app = FastAPI(title="Copiloto de contestação Pix")
grafo = construir()


class Contestacao(BaseModel):
    tx_id: str = Field(pattern=r"^TX\d{4}$")
    relato: str = Field(min_length=5, max_length=2000)


class Decisao(BaseModel):
    analista: str = Field(min_length=2)
    aprovado: bool
    justificativa: str = Field(min_length=5)


def _config(caso_id: str) -> dict:
    return {"configurable": {"thread_id": caso_id}}


@app.post("/casos", status_code=201)
def abrir(c: Contestacao):
    caso_id = str(uuid.uuid4())
    try:
        estado = grafo.invoke(c.model_dump(), _config(caso_id))
    except ValueError as erro:
        raise HTTPException(404, str(erro))
    return {"caso_id": caso_id, "status": "AGUARDANDO_ANALISTA",
            **{k: estado[k] for k in ("risco", "recomendacao", "parecer", "fontes")}}


@app.post("/casos/{caso_id}/decisao")
def decidir(caso_id: str, d: Decisao):
    if "aprovacao" not in grafo.get_state(_config(caso_id)).next:
        raise HTTPException(409, "Caso inexistente ou já decidido")
    estado = grafo.invoke(Command(resume=d.model_dump()), _config(caso_id))
    return {"caso_id": caso_id, "status": "DECIDIDO", "decisao": estado["decisao"]}
