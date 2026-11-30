# Copiloto de contestação de fraudes no Pix (MVP)

Prova de conceito em que um fluxo com estado ajuda o analista a avaliar contestações de Pix.
A aplicação recomenda e **a decisão final é humana**.

> Projeto de estudo e portfólio. Usa somente dados sintéticos e políticas fictícias.
> Não tem vínculo com o Banco Central nem com qualquer instituição financeira.

## Fluxo

    triagem -> score de risco -> consulta de políticas -> parecer -> aprovação humana

## O que está implementado

- Orquestração com LangGraph, com pausa para aprovação (human-in-the-loop)
- API REST com FastAPI
- Modelo de risco com scikit-learn (regressão logística)
- Recuperação de políticas com TF-IDF
- Mascaramento básico de CPF, e-mail e telefone
- Servidor MCP somente leitura para consulta de transações
- Redação opcional do parecer com Azure OpenAI
- Testes das regras e do modelo com pytest

## Como rodar (Python 3.11+)

    python -m venv .venv
    .venv\Scripts\Activate.ps1        # Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt
    python -m app.dados
    pytest -q
    uvicorn app.api:app --reload

Abra http://127.0.0.1:8000/docs e envie em `POST /casos`:

    {"tx_id": "TX0001", "relato": "Caí em um golpe pelo telefone"}

## Resultados

Em dados sintéticos: precisão 0,69 e recall 0,79. Não representam desempenho com dados reais.

## Limitações

- Sem autenticação: rodar apenas localmente
- Estado dos casos em memória
- SQLite no lugar de um banco corporativo
- O grafo lê o banco diretamente, sem passar pelo servidor MCP

## Próximos passos

SQL Server, Cosmos DB, Azure AI Search, Azure ML, integração SOAP, CrewAI, Agno e deploy no Azure.
