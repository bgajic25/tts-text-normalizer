"""Tests for TextPreCleanHandler, TTSCleanupHandler and the dictionary
matching convention — both as direct handler units and end-to-end through
EnglishNormalizerStrategy."""
import json

import pytest

from app.normalizers.common.dictionary_handler import BaseDictionaryHandler
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler
from app.normalizers.en.strategy import EnglishNormalizerStrategy


@pytest.fixture(scope="module")
def preclean():
    return TextPreCleanHandler()


@pytest.fixture(scope="module")
def cleanup():
    return TTSCleanupHandler()


@pytest.fixture(scope="module")
def en():
    return EnglishNormalizerStrategy()


# --- TextPreCleanHandler unit tests ----------------------------------------

class TestTextPreClean:
    def test_removes_emojis(self, preclean):
        assert preclean.handle("Hello 😀🚀🤖 world") == "Hello  world"

    def test_removes_dingbats_and_keycap(self, preclean):
        assert preclean.handle("done ✅ press 1⃣") == "done  press 1"

    def test_removes_raw_urls(self, preclean):
        assert preclean.handle("see https://example.com/a?b=1 now") == "see  now"
        assert preclean.handle("see HTTP://EXAMPLE.COM now") == "see  now"

    def test_removes_url_tag(self, preclean):
        assert preclean.handle("go to <url>https://x.y now") == "go to  now"
        assert preclean.handle("go to <URL> now") == "go to  now"

    def test_plain_text_untouched(self, preclean):
        assert preclean.handle("Nothing to clean here.") == "Nothing to clean here."


# --- TTSCleanupHandler unit tests -------------------------------------------

class TestTTSCleanup:
    def test_collapses_multiple_dots(self, cleanup):
        assert cleanup.handle("Wait... what") == "Wait. what"

    def test_removes_all_dash_types(self, cleanup):
        assert (
            cleanup.handle("state-of-the-art – yes — no") == "state of the art yes no"
        )

    def test_splits_num2words_hyphens(self, cleanup):
        assert cleanup.handle("forty-two") == "forty two"

    def test_strips_markdown(self, cleanup):
        assert cleanup.handle("**bold** *em* __under__") == "bold em under"

    def test_removes_line_start_bullets(self, cleanup):
        assert cleanup.handle("• item one\n▪ item two") == "item one\nitem two"

    def test_removes_quote_characters(self, cleanup):
        assert (
            cleanup.handle('he said "hi" and «bye» and „ok“')
            == "he said hi and bye and ok"
        )

    def test_removes_loose_apostrophes(self, cleanup):
        assert cleanup.handle("'quoted' and ’fancy’") == "quoted and fancy"
        assert cleanup.handle("the boys' toys") == "the boys toys"

    def test_keeps_intra_word_apostrophes(self, cleanup):
        # Deviation from the Serbian-only n8n workflow: elision must survive.
        assert cleanup.handle("it's l'heure dell'acqua") == "it's l'heure dell'acqua"

    def test_collapses_whitespace_and_trims(self, cleanup):
        assert cleanup.handle("  a    b\t\tc  ") == "a b c"

    def test_single_newline_survives(self, cleanup):
        assert cleanup.handle("line one\nline two") == "line one\nline two"


# --- Dictionary matching convention ------------------------------------------

class TestDictionaryCaseConvention:
    @pytest.fixture(scope="class")
    def dictionary(self, tmp_path_factory):
        data_dir = tmp_path_factory.mktemp("dict_data")
        (data_dir / "dictionary.json").write_text(
            json.dumps({"bmw": "be em ve", "NASA": "en es a"}),
            encoding="utf-8",
        )

        class _TestDictionaryHandler(BaseDictionaryHandler):
            _lang = "en"
            _data_path = data_dir

        return _TestDictionaryHandler()

    def test_lowercase_key_matches_case_insensitively(self, dictionary):
        assert dictionary.handle("bmw") == "be em ve"
        assert dictionary.handle("BMW") == "be em ve"
        assert dictionary.handle("Bmw") == "be em ve"

    def test_exact_case_key_matches_only_exactly(self, dictionary):
        assert dictionary.handle("NASA") == "en es a"
        assert dictionary.handle("nasa") == "nasa"
        assert dictionary.handle("Nasa") == "Nasa"


# --- End-to-end through the English strategy ---------------------------------

class TestEnglishEndToEnd:
    def test_emoji_and_url_removed(self, en):
        assert en.normalize("Hello 😀 see https://example.com now") == "Hello see now"

    def test_url_tag_removed(self, en):
        assert en.normalize("Go to <URL> please") == "Go to please"

    def test_dots_collapsed(self, en):
        assert en.normalize("Wait... what") == "Wait. what"

    def test_dashes_removed(self, en):
        assert en.normalize("a well-known fact — indeed") == "a well known fact indeed"

    def test_num2words_hyphen_split(self, en):
        assert en.normalize("42") == "forty two"

    def test_markdown_stripped(self, en):
        assert en.normalize("**Total**: *42* __done__") == "Total: forty two done"

    def test_bullets_removed(self, en):
        assert en.normalize("• 5 km\n• 10 kg") == "five kilometers\nten kilograms"

    def test_quotes_removed_intra_word_apostrophe_kept(self, en):
        assert en.normalize('"It\'s fine," she said') == "It's fine, she said"

    def test_whitespace_collapsed_and_trimmed(self, en):
        assert en.normalize("  42   kg   ") == "forty two kilograms"

    def test_messy_kitchen_sink(self, en):
        messy = 'Check https://example.com 😀 **price** €1.5 and "3.05 km" — done'
        assert en.normalize(messy) == (
            "Check price one euro and fifty cents "
            "and three point zero five kilometers done"
        )
