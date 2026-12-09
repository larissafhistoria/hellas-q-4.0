import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import criar_app  # noqa: E402

# Texto grego curto o bastante para conferir contagens à mão.
ROMANCE = [
    {"autor": "Autor A", "obra": "Obra 1 (1.1)", "texto": "ὁ Ἔρως καλός ἐστιν · ὁ Ἔρως μέγας"},
    {"autor": "Autor A", "obra": "Obra 1 (2.1)", "texto": "καλὴ ἡ κόρη καὶ ὁ ἔρωτος νόμος"},
]
POEMA = [{"autor": "Autor B", "obra": "Poema", "texto": "πόθος ἔρως πόθος"}]


@pytest.fixture
def pasta_corpus(tmp_path: Path) -> Path:
    for nome, passagens in (("autor_a", ROMANCE), ("autor_b", POEMA)):
        pasta = tmp_path / nome
        pasta.mkdir()
        (pasta / f"{nome}.json").write_text(json.dumps(passagens, ensure_ascii=False), encoding="utf-8")
    return tmp_path


@pytest.fixture
def cliente(pasta_corpus):
    return criar_app(pasta_corpus).test_client()
