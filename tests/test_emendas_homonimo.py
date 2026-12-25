import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from coletor.transparencia import resumir_emendas  # noqa: E402


def linha(cod, uf, v):
    return {"ano": 2019, "tipo": "Emenda Individual", "autor": "PEDRO CHAVES", "autor_norm": "PEDRO CHAVES", "autor_cod": cod, "municipio": "", "uf": uf,
            "localidade": uf, "funcao": "Saúde", "empenhado": v, "pago": 0.0}


def test_nao_soma_as_emendas_do_senador_de_mesmo_nome():
    df = pd.DataFrame([linha("1", "GOIÁS", 10.0), linha("1", "Sem informação", 5.0), linha("2", "MATO GROSSO DO SUL", 100.0)])
    r = resumir_emendas(df, 2019, [{"id": 7, "nome": "Pedro Chaves", "uf": "GO"}])
    assert r[7]["empenhado"] == 15.0


def test_quem_trocou_de_casa_continua_somando():
    df = pd.DataFrame([linha("1", "GOIÁS", 10.0), linha("2", "GOIÁS", 100.0)])
    assert resumir_emendas(df, 2019, [{"id": 7, "nome": "Pedro Chaves", "uf": "GO"}])[7]["empenhado"] == 110.0
