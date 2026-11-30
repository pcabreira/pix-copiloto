"""Dados 100% sintéticos. O SQLite faz o papel do SQL Server no MVP."""
import random
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "pix.db"
FEATURES = ["valor", "hora", "dispositivo_novo", "idade_conta_recebedor_dias", "contestacoes_recebedor"]


def gerar_transacao(rng: random.Random, fraude: bool) -> dict:
    """Há sobreposição proposital entre as classes para o modelo não ser trivial."""
    suspeita = rng.random() < (0.8 if fraude else 0.1)
    return {
        "valor": round(rng.uniform(800, 9000) if suspeita else rng.uniform(10, 1500), 2),
        "hora": rng.choice([0, 1, 2, 3, 4, 23]) if suspeita else rng.randint(7, 22),
        "dispositivo_novo": int(rng.random() < (0.7 if suspeita else 0.05)),
        "idade_conta_recebedor_dias": rng.randint(1, 60) if suspeita else rng.randint(30, 3000),
        "contestacoes_recebedor": rng.randint(0, 6) if suspeita else int(rng.random() < 0.05),
    }


def criar_banco(caminho: Path = DB, n: int = 200, seed: int = 42) -> None:
    rng = random.Random(seed)
    with closing(sqlite3.connect(caminho)) as con, con:
        con.execute("DROP TABLE IF EXISTS transacoes")
        con.execute(f"CREATE TABLE transacoes (id TEXT PRIMARY KEY, {', '.join(FEATURES)})")
        for i in range(1, n + 1):
            # TX0001 é sempre suspeita e TX0002 sempre comum, para demonstração
            if i == 1:
                t = dict(zip(FEATURES, [4800.0, 2, 1, 5, 4]))
            elif i == 2:
                t = dict(zip(FEATURES, [85.0, 14, 0, 900, 0]))
            else:
                t = gerar_transacao(rng, rng.random() < 0.2)
            con.execute("INSERT INTO transacoes VALUES (?,?,?,?,?,?)",
                        (f"TX{i:04d}", *[t[f] for f in FEATURES]))


def buscar_transacao(tx_id: str, caminho: Path = DB) -> dict | None:
    """Somente leitura e consulta parametrizada."""
    with closing(sqlite3.connect(f"{caminho.as_uri()}?mode=ro", uri=True)) as con:
        con.row_factory = sqlite3.Row
        linha = con.execute("SELECT * FROM transacoes WHERE id = ?", (tx_id,)).fetchone()
    return dict(linha) if linha else None


if __name__ == "__main__":
    criar_banco()
    print(f"Banco criado em {DB}")
