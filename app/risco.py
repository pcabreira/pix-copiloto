"""Modelo de risco. Em produção: treinar e publicar no Azure ML."""
import random
from functools import lru_cache

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .dados import FEATURES, gerar_transacao


def _amostra(n: int, seed: int):
    rng = random.Random(seed)
    y = [int(rng.random() < 0.2) for _ in range(n)]
    X = [[t[f] for f in FEATURES] for t in (gerar_transacao(rng, bool(c)) for c in y)]
    return X, y


@lru_cache
def modelo():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced")).fit(*_amostra(4000, 1))


def pontuar(transacao: dict) -> float:
    return float(modelo().predict_proba([[transacao[f] for f in FEATURES]])[0][1])


def avaliar() -> dict:
    X, y = _amostra(2000, 2)
    p = modelo().predict(X)
    return {"precisao": round(float(precision_score(y, p)), 3), "recall": round(float(recall_score(y, p)), 3)}
