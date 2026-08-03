"""The grammar backlog is a promise, enforced here in both directions.

Every case in ``tests/grammar/backlog/<lang>.json`` records:
- ``current``  — what the normalizer REALLY outputs today, and
- ``correct``  — what it should output once the gap is fixed.

These tests keep that honest forever:
- if behavior changes, the stale ``current`` fails loudly (re-record it);
- if a case starts producing its ``correct`` output, it fails too — the
  case has been fixed and must MOVE to ``tests/grammar/<lang>.json``.
"""
import json

import pytest

from tests.test_grammar_corpus import BACKLOG_DIR, STRATEGIES, _get_strategy


def _load_backlog_cases():
    params = []
    for path in sorted(BACKLOG_DIR.glob("*.json")):
        lang = path.stem
        assert lang in STRATEGIES, f"no strategy registered for {path.name}"
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        for case in data["cases"]:
            params.append(pytest.param(lang, case, id=f"{lang}-{case['id']}"))
    return params


@pytest.mark.parametrize(("lang", "case"), _load_backlog_cases())
def test_backlog_current_is_accurate(lang, case):
    actual = _get_strategy(lang).normalize(case["input"])
    assert actual == case["current"], (
        f"{lang}/{case['id']}: backlog 'current' is stale — the normalizer "
        f"now outputs {actual!r}. Re-record 'current'; if the new output "
        f"equals 'correct', move the case to tests/grammar/{lang}.json."
    )


@pytest.mark.parametrize(("lang", "case"), _load_backlog_cases())
def test_backlog_case_is_still_broken(lang, case):
    assert case["current"] != case["correct"], (
        f"{lang}/{case['id']}: 'current' equals 'correct' — this case is "
        f"fixed and belongs in tests/grammar/{lang}.json, not the backlog."
    )
