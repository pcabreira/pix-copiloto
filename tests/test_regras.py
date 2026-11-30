import pytest

from app import dados, regras, risco


@pytest.fixture(scope="module", autouse=True)
def banco():
    dados.criar_banco()


def rodar(tx_id, relato="Caí em um golpe e quero contestar"):
    estado = {"tx_id": tx_id, "relato": relato}
    for passo in (regras.triagem, regras.calcular_risco, regras.consultar_politicas, regras.recomendar):
        estado.update(passo(estado))
    return estado


def test_suspeita_vai_para_investigacao():
    r = rodar("TX0001")
    assert r["recomendacao"] == "ENCAMINHAR_INVESTIGACAO" and r["fontes"]


def test_comum_tem_indicios_baixos():
    assert rodar("TX0002")["recomendacao"] == "INDICIOS_BAIXOS"


def test_inexistente():
    with pytest.raises(ValueError):
        rodar("TX9999")


def test_mascara_dados_pessoais():
    t = regras.mascarar("CPF 123.456.789-09, a@b.com, (11) 91234-5678")
    assert t == "CPF [CPF], [EMAIL], [TELEFONE]"


def test_modelo():
    m = risco.avaliar()
    assert m["precisao"] > 0.6 and m["recall"] > 0.6
