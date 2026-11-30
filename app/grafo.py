from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from . import llm, regras


class Caso(TypedDict, total=False):
    tx_id: str
    relato: str
    transacao: dict
    risco: float
    fontes: list
    recomendacao: str
    parecer: str
    decisao: dict


def parecer(estado: Caso) -> dict:
    base = regras.recomendar(estado)
    return {**base, "parecer": llm.redigir({**estado, **base})}


def aprovacao(estado: Caso) -> dict:
    # Pausa aqui até um analista responder
    decisao = interrupt({"parecer": estado["parecer"], "recomendacao": estado["recomendacao"]})
    return {"decisao": decisao}


def construir():
    g = StateGraph(Caso)
    nos = [("triagem", regras.triagem), ("calcular_risco", regras.calcular_risco),
           ("politicas", regras.consultar_politicas), ("gerar_parecer", parecer), ("aprovacao", aprovacao)]
    for nome, funcao in nos:
        g.add_node(nome, funcao)
    anterior = START
    for nome, _ in nos:
        g.add_edge(anterior, nome)
        anterior = nome
    g.add_edge(anterior, END)
    # Memória volátil: em produção usar um checkpointer persistente
    return g.compile(checkpointer=InMemorySaver())
