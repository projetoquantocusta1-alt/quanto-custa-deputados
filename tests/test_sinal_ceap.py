import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coletor.camara import corrigir_sinal  # noqa: E402


def test_sinal_trocado_pela_camara_e_corrigido_e_estorno_fica():
    doc, glosa = pd.Series([100.0, 100.0, -50.0, 100.0, 30.0]), pd.Series([0.0, 10.0, 0.0, 0.0, 30.0])
    liq = pd.Series([-100.0, -90.0, -50.0, 100.0, 0.0])
    assert corrigir_sinal(doc, glosa, liq).tolist() == [100.0, 90.0, -50.0, 100.0, 0.0]
