import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coletor.camara import completar_passagens  # noqa: E402


def arquivo(passagens):
    lin = [{"id": 1, "nome": "A", "mes": 1, "data": pd.Timestamp("2026-01-05"), "valor": 10.0, "glosa": 0.0, "ide": "n1", "cpf_dep": "1", "direta": False}]
    lin += [{"id": 2, "nome": "B", "mes": 2, "data": pd.Timestamp("2026-02-05"), "valor": 100.0, "glosa": 0.0, "ide": f"p{i}", "cpf_dep": "2", "direta": True} for i in range(passagens)]
    return pd.DataFrame(lin)


def test_completa_quando_a_camara_publica_sem_as_passagens(tmp_path):
    arq = tmp_path / "passagens.csv.gz"
    assert len(completar_passagens(arquivo(20), arq)) == 21 and arq.exists()
    r = completar_passagens(arquivo(0), arq)
    assert len(r) == 21 and r["valor"].sum() == 2010 and r["data"].notna().all() and r["id"].dtype == "int64"
    assert len(completar_passagens(arquivo(5), arq)) == 21                 # parte veio: não repete passagem
    assert completar_passagens(arquivo(20), arq)["valor"].sum() == 2010    # veio completo: usa o da Câmara


def test_sem_nada_guardado_nao_inventa(tmp_path):
    assert len(completar_passagens(arquivo(0), tmp_path / "x.csv.gz")) == 1
    assert "cpf_dep" not in "".join(p.name for p in tmp_path.iterdir())
