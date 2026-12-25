import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atualizar import atualizar_fator  # noqa: E402


def test_ano_fechado_recebe_a_inflacao_do_mes(tmp_path):
    arq = tmp_path / "resumo.json"
    atualizar_fator(arq, {"ano": 2015, "fator_ipca": 1.7, "ipca_referencia": "10/2026"}, 1.8, "11/2026")
    assert json.loads(arq.read_text("utf-8")) == {"ano": 2015, "fator_ipca": 1.8, "ipca_referencia": "11/2026"}


def test_sem_ipca_do_dia_nao_mexe(tmp_path):
    atualizar_fator(tmp_path / "x.json", {"fator_ipca": 1.7}, 1.0, None)
    assert not (tmp_path / "x.json").exists()
