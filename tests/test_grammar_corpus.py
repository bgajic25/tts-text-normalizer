"""Multilingual grammar corpus: 28 canonical phenomena per language.

Every language implements the SAME 28 case IDs, split across two files:

- ``tests/grammar/<lang>.json``          — cases whose current normalizer
  output is grammatically CORRECT for that language (golden, asserted here).
- ``tests/grammar/backlog/<lang>.json``  — cases whose output is wrong or
  whose feature is unsupported (documented with current/correct/note; NOT
  asserted here).

``test_corpus_complete`` guarantees that each language covers all 28 IDs
with no duplicates. Languages whose grammar file does not exist yet are
skipped (the corpus is being built per-language, in parallel).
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

LANGS = sorted(STRATEGIES)

CANONICAL_IDS = [
    "01-date-numeric",
    "02-date-text",
    "03-currency-prefix-thousands",
    "04-currency-decimals",
    "05-currency-one",
    "06-currency-hundred-one",
    "07-currency-teen",
    "08-unit-attached",
    "09-unit-spaced",
    "10-unit-single-attached",
    "11-unit-decimal-attached",
    "12-temperature",
    "13-percent",
    "14-decimal-leading-zero",
    "15-decimal-long",
    "16-multiply-sign",
    "17-multiply-star",
    "18-year-word",
    "19-year-preposition",
    "20-big-number",
    "21-brand-dictionary",
    "22-messy-tts",
    "23-range-dash",
    "24-covid",
    "25-score",
    "26-ratio",
    "27-roman",
    "28-currency-scale",
]

GRAMMAR_DIR = Path(__file__).parent / "grammar"
BACKLOG_DIR = GRAMMAR_DIR / "backlog"

_strategy_cache: dict[str, object] = {}


def _get_strategy(lang: str):
    if lang not in _strategy_cache:
        _strategy_cache[lang] = STRATEGIES[lang]()
    return _strategy_cache[lang]


def _load_ids(path: Path) -> list[str]:
    """Case IDs from a corpus file; [] if the file does not exist."""
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    return [case["id"] for case in data["cases"]]


def _load_grammar_cases():
    params = []
    for path in sorted(GRAMMAR_DIR.glob("*.json")):
        lang = path.stem
        assert lang in STRATEGIES, f"no strategy registered for {path.name}"
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        for case in data["cases"]:
            params.append(
                pytest.param(
                    lang,
                    case["input"],
                    case["expected"],
                    id=f"{lang}-{case['id']}",
                )
            )
    return params


@pytest.mark.parametrize(("lang", "text", "expected"), _load_grammar_cases())
def test_grammar_case(lang, text, expected):
    strategy = _get_strategy(lang)
    assert strategy.normalize(text) == expected


@pytest.mark.parametrize("lang", LANGS)
def test_corpus_complete(lang):
    grammar_path = GRAMMAR_DIR / f"{lang}.json"
    if not grammar_path.exists():
        pytest.skip(f"grammar corpus for '{lang}' not written yet")

    golden_ids = _load_ids(grammar_path)
    backlog_ids = _load_ids(BACKLOG_DIR / f"{lang}.json")
    all_ids = golden_ids + backlog_ids

    duplicates = sorted({i for i in all_ids if all_ids.count(i) > 1})
    assert not duplicates, f"{lang}: IDs in more than one place: {duplicates}"

    missing = sorted(set(CANONICAL_IDS) - set(all_ids))
    extra = sorted(set(all_ids) - set(CANONICAL_IDS))
    assert not missing and not extra, (
        f"{lang}: corpus mismatch — missing {missing}, unknown {extra}"
    )
