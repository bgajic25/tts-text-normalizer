"""Golden tests: every tests/goldens/<lang>.json case must round-trip exactly.

The golden files lock in the current, verified-good verbalizations of each
language strategy. If a refactor changes any of these outputs, either the
refactor introduced a regression or the golden needs a deliberate update.
"""
import json
from pathlib import Path

import pytest

from app.normalizers.ca.strategy import CatalanNormalizerStrategy
from app.normalizers.de.strategy import GermanNormalizerStrategy
from app.normalizers.el.strategy import GreekNormalizerStrategy
from app.normalizers.en.strategy import EnglishNormalizerStrategy
from app.normalizers.es.strategy import SpanishNormalizerStrategy
from app.normalizers.fr.strategy import FrenchNormalizerStrategy
from app.normalizers.hr.strategy import CroatianNormalizerStrategy
from app.normalizers.hu.strategy import HungarianNormalizerStrategy
from app.normalizers.it.strategy import ItalianNormalizerStrategy
from app.normalizers.mt.strategy import MalteseNormalizerStrategy
from app.normalizers.ne.strategy import NepaliNormalizerStrategy
from app.normalizers.pl.strategy import PolishNormalizerStrategy
from app.normalizers.pt.strategy import PortugueseNormalizerStrategy
from app.normalizers.ru.strategy import RussianNormalizerStrategy
from app.normalizers.sl.strategy import SlovenianNormalizerStrategy
from app.normalizers.sr.strategy import SerbianNormalizerStrategy

STRATEGIES = {
    "en": EnglishNormalizerStrategy,
    "de": GermanNormalizerStrategy,
    "sr": SerbianNormalizerStrategy,
    "hr": CroatianNormalizerStrategy,
    "ne": NepaliNormalizerStrategy,
    "fr": FrenchNormalizerStrategy,
    "it": ItalianNormalizerStrategy,
    "es": SpanishNormalizerStrategy,
    "pt": PortugueseNormalizerStrategy,
    "ca": CatalanNormalizerStrategy,
    "sl": SlovenianNormalizerStrategy,
    "pl": PolishNormalizerStrategy,
    "ru": RussianNormalizerStrategy,
    "hu": HungarianNormalizerStrategy,
    "el": GreekNormalizerStrategy,
    "mt": MalteseNormalizerStrategy,
}

GOLDENS_DIR = Path(__file__).parent / "goldens"

_strategy_cache: dict[str, object] = {}


def _get_strategy(lang: str):
    if lang not in _strategy_cache:
        _strategy_cache[lang] = STRATEGIES[lang]()
    return _strategy_cache[lang]


def _load_cases():
    params = []
    golden_files = sorted(GOLDENS_DIR.glob("*.json"))
    assert golden_files, f"no golden files found in {GOLDENS_DIR}"
    for path in golden_files:
        lang = path.stem
        assert lang in STRATEGIES, f"no strategy registered for golden file {path.name}"
        with path.open(encoding="utf-8") as f:
            cases = json.load(f)
        for i, case in enumerate(cases):
            params.append(
                pytest.param(
                    lang,
                    case["input"],
                    case["expected"],
                    id=f"{lang}-{i:02d}-{case['input']}",
                )
            )
    return params


def test_all_languages_have_goldens():
    present = {p.stem for p in GOLDENS_DIR.glob("*.json")}
    missing = set(STRATEGIES) - present
    assert not missing, f"languages without golden files: {sorted(missing)}"


@pytest.mark.parametrize(("lang", "text", "expected"), _load_cases())
def test_golden(lang, text, expected):
    strategy = _get_strategy(lang)
    assert strategy.normalize(text) == expected
