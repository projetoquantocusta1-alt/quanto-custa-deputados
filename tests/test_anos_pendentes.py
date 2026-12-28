"""A Câmara corrige os anos anteriores o ano todo: o robô precisa voltar a eles (28/12/2026)."""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import atualizar  # noqa: E402


def test_domingo_rele_os_dois_anos_anteriores():
    assert atualizar.anos_pendentes(date(2026, 12, 27))[:3] == [2026, 2025, 2024]


def test_dia_comum_so_o_ano_corrente_e_no_comeco_do_ano_o_anterior():
    assert 2025 not in atualizar.anos_pendentes(date(2026, 12, 28))
    assert atualizar.anos_pendentes(date(2027, 2, 2))[:2] == [2027, 2026]
