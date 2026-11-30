"""RAG mínimo com TF-IDF. Em produção: LangChain + Azure AI Search.

ATENÇÃO: os trechos abaixo são FICTÍCIOS, não são normas do Banco Central.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

POLITICAS = [
    {"id": "POL-FICT-01", "texto": "Golpe ou fraude relatada pelo cliente: coletar relato, comprovante e verificar a conta recebedora."},
    {"id": "POL-FICT-02", "texto": "Acesso por dispositivo novo ou celular roubado: revisar autenticação e histórico de acesso."},
    {"id": "POL-FICT-03", "texto": "Arrependimento de compra ou desacordo comercial não é tratado como fraude."},
    {"id": "POL-FICT-04", "texto": "Conta recebedora recente com várias contestações: encaminhar para investigação de conta laranja."},
]
_vet = TfidfVectorizer(strip_accents="unicode")
_matriz = _vet.fit_transform([p["texto"] for p in POLITICAS])


def buscar(consulta: str, k: int = 2) -> list[dict]:
    notas = cosine_similarity(_vet.transform([consulta]), _matriz)[0]
    ordem = notas.argsort()[::-1][:k]
    return [POLITICAS[i] for i in ordem if notas[i] > 0]
