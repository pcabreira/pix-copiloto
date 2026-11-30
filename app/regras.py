"""Lógica determinística, independente de framework e de LLM."""
import re

from . import dados, rag, risco

PADROES = [
    (r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "[CPF]"),
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]"),
    (r"(?:\+?55\s?)?\(?\b\d{2}\)?\s?9\d{4}-?\d{4}\b", "[TELEFONE]"),
]


def mascarar(texto: str) -> str:
    """Mascaramento básico (não cobre nomes nem endereços)."""
    for padrao, marcador in PADROES:
        texto = re.sub(padrao, marcador, texto)
    return texto


def triagem(estado: dict) -> dict:
    tx = dados.buscar_transacao(estado["tx_id"])
    if tx is None:
        raise ValueError(f"Transação {estado['tx_id']} não encontrada")
    return {"transacao": tx, "relato": mascarar(estado["relato"])}


def calcular_risco(estado: dict) -> dict:
    return {"risco": round(risco.pontuar(estado["transacao"]), 3)}


def consultar_politicas(estado: dict) -> dict:
    t = estado["transacao"]
    consulta = estado["relato"]
    if t["dispositivo_novo"]:
        consulta += " dispositivo novo"
    if t["contestacoes_recebedor"] >= 3:
        consulta += " conta recebedora contestações"
    return {"fontes": rag.buscar(consulta)}


def recomendar(estado: dict) -> dict:
    r = estado["risco"]
    acao = "ENCAMINHAR_INVESTIGACAO" if r >= 0.7 else "REVISAR_MANUALMENTE" if r >= 0.3 else "INDICIOS_BAIXOS"
    fontes = ", ".join(f["id"] for f in estado["fontes"]) or "nenhuma"
    return {"recomendacao": acao,
            "parecer": f"Score de risco {r:.2f} (0 a 1, não é probabilidade calibrada). Sugestão: {acao}. Fontes: {fontes}."}
