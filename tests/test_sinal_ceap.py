import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coletor.camara import corrigir_sinal  # noqa: E402

DESC = pd.Series(["COMBUSTÍVEIS", "TELEFONIA", "SERVIÇOS POSTAIS", "COMPLEMENTAÇÃO DO AUXÍLIO-MORADIA", "PASSAGEM AÉREA - SIGEPA",
                  "PASSAGEM AÉREA - RPA", "PASSAGEM AÉREA - REEMBOLSO"])
DOC = pd.Series([100.0, 80.0, -61.4, 50.0, 900.0, -300.0, 70.0])
CERTO = [100.0, 60.0, 61.4, -50.0, 900.0, -300.0, 70.0]


def test_arquivo_com_sinal_trocado():
    assert corrigir_sinal(DESC, DOC, pd.Series([-100.0, -60.0, -61.4, 50.0, 900.0, -300.0, -70.0])).tolist() == CERTO


def test_arquivo_normal_nao_muda():
    assert corrigir_sinal(DESC, DOC, pd.Series(CERTO)).tolist() == CERTO
