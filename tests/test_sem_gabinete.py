import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from atualizar import meses_sem_gabinete  # noqa: E402


def test_meses_sem_verba_de_gabinete():
    deps = [{"mensal": {"gabinete": [1] * 7 + [0] * 5}}] * 513 + [{"mensal": {"gabinete": [1] * 12}}, {}]
    assert meses_sem_gabinete(deps, 12) == [8, 9, 10, 11, 12]
    assert meses_sem_gabinete(deps, 7) == []
