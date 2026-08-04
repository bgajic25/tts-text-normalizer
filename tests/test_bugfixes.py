"""Regression tests for decimal, currency, and date handling bugs.

These tests were written BEFORE the bugs were fixed (they were the acceptance
criteria for the app/normalizers/common/ refactor) and all pass since that
refactor landed. They guard against reintroducing:
- Decimals with a leading zero after the separator lose the zero
  ("3.05" -> "three point five").
- Numbers with >3 digits after a single separator are misread as
  thousands-separated integers ("3.14159" -> "three hundred and fourteen
  thousand ...") instead of decimals read digit-by-digit.
- Trailing zeros in decimals are collapsed/read as tens
  ("3.50" -> "three point fifty").
- Single-digit currency cents are read as units instead of tens of cents
  ("€1.5" -> "one euro and five cents" instead of "... fifty cents").
- English dot-date phrasing lacks the leading article
  ("25.12.2023" -> "twenty-fifth of December ..." instead of
  "the twenty-fifth of December ...").
"""
import pytest

from app.normalizers.de.strategy import GermanNormalizerStrategy
from app.normalizers.en.strategy import EnglishNormalizerStrategy
from app.normalizers.fr.strategy import FrenchNormalizerStrategy
from app.normalizers.pl.strategy import PolishNormalizerStrategy


@pytest.fixture(scope="module")
def en():
    return EnglishNormalizerStrategy()


@pytest.fixture(scope="module")
def de():
    return GermanNormalizerStrategy()


@pytest.fixture(scope="module")
def fr():
    return FrenchNormalizerStrategy()


@pytest.fixture(scope="module")
def pl():
    return PolishNormalizerStrategy()


class TestEnglishDecimals:
    def test_decimal_with_leading_zero_digit(self, en):
        # Digits after the decimal point must be read individually.
        assert en.normalize("3.05") == "three point zero five"

    def test_long_decimal_read_digit_by_digit(self, en):
        # A single separator with more than 3 digits after it is a decimal,
        # not a thousands-separated integer.
        assert (
            en.normalize("Pi is 3.14159.")
            == "Pi is three point one four one five nine."
        )

    def test_decimal_with_trailing_zero_before_unit(self, en):
        assert en.normalize("3.50 km") == "three point five zero kilometers"


class TestEnglishCurrency:
    def test_single_digit_cents_means_tens_of_cents(self, en):
        # €1.5 is one euro fifty, not one euro five.
        assert (
            en.normalize("It costs €1.5 now.")
            == "It costs one euro and fifty cents now."
        )

    def test_two_digit_cents_regression_guard(self, en):
        # This case is CORRECT today and must stay correct after the refactor.
        assert en.normalize("€1.05") == "one euro and five cents"


class TestEnglishDatePhrasing:
    def test_dot_date_starts_with_article(self, en):
        # Text dates ("25 December 2023") already produce
        # "the twenty fifth of December ..."; numeric dot-dates must use the
        # same phrasing. (Hyphens are split by the TTSCleanupHandler's
        # dash-removal rule, so the expectation contains no hyphens.)
        assert (
            en.normalize("25.12.2023")
            == "the twenty fifth of December two thousand and twenty three"
        )


class TestGermanDecimals:
    def test_decimal_with_leading_zero_digit(self, de):
        assert de.normalize("3,05") == "drei Komma null fünf"

    def test_long_decimal_read_digit_by_digit(self, de):
        assert (
            de.normalize("Pi ist 3,14159.")
            == "Pi ist drei Komma eins vier eins fünf neun."
        )

    def test_decimal_with_trailing_zero_before_unit(self, de):
        assert de.normalize("3,50 km") == "drei Komma fünf null Kilometer"


class TestFrenchDecimals:
    def test_decimal_with_leading_zero_digit(self, fr):
        assert fr.normalize("3,05") == "trois virgule zéro cinq"

    def test_long_decimal_read_digit_by_digit(self, fr):
        assert (
            fr.normalize("Pi vaut 3,14159.")
            == "Pi vaut trois virgule un quatre un cinq neuf."
        )

    def test_decimal_with_trailing_zero_before_unit(self, fr):
        assert fr.normalize("3,50 km") == "trois virgule cinq zéro kilomètres"


class TestUnparseableNumbersArePreserved:
    """Unparseable numeric tokens must stay verbatim, never become 'zero'.

    _parse_amount used to fall back to (0, "") on garbage like "1,2.3.4",
    which made the number handler render it as the word "zero"
    ("version 1,2.3.4 released" -> "version zero released")."""

    def test_mixed_separator_garbage_is_kept(self, en):
        assert (
            en.normalize("version 1,2.3.4 released")
            == "version 1,2.3.4 released"
        )

    def test_unspaced_coordinates_are_kept(self, en):
        assert en.normalize("at 48.85,2.35 exactly") == "at 48.85,2.35 exactly"


class TestMeasurementPatternSafety:
    """The measurement number is matched atomically (no backtracking)."""

    def test_digit_leading_unit_cannot_steal_digits(self, en):
        # "24K" used to match as number "2" + unit "4K" -> "two 4K gold".
        assert en.normalize("24K gold ring") == "24K gold ring"
        assert en.normalize("34K followers") == "34K followers"

    def test_long_separator_run_is_linear_not_quadratic(self, en):
        # A 10,000-char digit/separator run used to take ~5s in the
        # measurement pattern, and a plain digit run ~8s in the currency
        # suffix pattern (quadratic backtracking, reachable through the
        # API). Both must be fast now; the bounds are generous to stay
        # robust on slow CI runners.
        import time

        for pathological in ("5" + ",5" * 5000 + "x", "9" * 10000):
            start = time.perf_counter()
            en.normalize(pathological)
            assert time.perf_counter() - start < 2.0

    def test_normal_measurements_still_normalize(self, en):
        assert en.normalize("5 km") == "five kilometers"
        assert en.normalize("38m") == "thirty eight meters"
        assert (
            en.normalize("100 km/h") == "one hundred kilometers per hour"
        )


class TestRussianSentenceFinalNumbers:
    """Russian has no Serbian-style '2023.' ordinal orthography: a period
    after a number is sentence punctuation and must survive, and the number
    must stay cardinal (the year handler used to rewrite it as a genitive
    ordinal and delete the period, merging two sentences)."""

    @pytest.fixture(scope="class")
    def ru(self):
        from app.normalizers.ru.strategy import RussianNormalizerStrategy
        return RussianNormalizerStrategy()

    def test_sentence_final_number_keeps_period_and_stays_cardinal(self, ru):
        assert (
            ru.normalize("Он набрал 1000. Это рекорд.")
            == "Он набрал одна тысяча. Это рекорд."
        )

    def test_mid_text_sentence_break_is_not_merged(self, ru):
        out = ru.normalize("Цена выросла до 1500. Потом упала.")
        assert ". Потом" in out

    def test_v_year_keeps_period(self, ru):
        # "в YYYY." is a year context (implied "году"): prepositional case,
        # but the period is sentence punctuation and must be kept.
        assert (
            ru.normalize("Это было в 2001.")
            == "Это было в две тысячи первом."
        )

    def test_explicit_year_words_still_inflect(self, ru):
        assert (
            ru.normalize("В 1999 году был кризис.")
            == "В тысяча девятьсот девяносто девятом году был кризис."
        )

    def test_genitive_preposition_keeps_elliptical_genitive_year(self, ru):
        # "с 2015." = "с 2015-го [года]" — the genitive-governing
        # prepositions must keep the elliptical genitive year reading.
        assert (
            ru.normalize("Он работал там с 2015.")
            == "Он работал там с две тысячи пятнадцатого."
        )


class TestGuardDoesNotBreakCompactLists:
    """The mid-number guard must only block starts INSIDE a number
    ("1,234.56"), not after list punctuation ("10%,20%,30%")."""

    def test_percent_list(self, en):
        assert (
            en.normalize("10%,20%,30%")
            == "ten percent,twenty percent,thirty percent"
        )

    def test_currency_symbol_list(self, en):
        assert en.normalize("5€,6€") == "five euros,six euros"

    def test_unit_list(self, en):
        assert (
            en.normalize("5km,10km,15km")
            == "five kilometers,ten kilometers,fifteen kilometers"
        )

    def test_mid_number_start_is_still_blocked(self, en):
        # The tail of a grouped number must not be re-read as an amount.
        assert (
            en.normalize("€1.234,56 total")
            == "one thousand, two hundred and thirty four euros "
               "and fifty six cents total"
        )

    def test_space_grouped_currency_run_is_linear(self, fr):
        # fr/ru/pl accept space/NBSP digit grouping; a "1 234 234 …" run
        # used to backtrack quadratically (~1s at the 10k API limit).
        import time

        pathological = "1" + " 234" * 2500
        start = time.perf_counter()
        fr.normalize(pathological)
        assert time.perf_counter() - start < 2.0


class TestRangeHandlerGuards:
    """The range handler runs first in every chain, so its guards decide
    what the whole pipeline treats as a range. Each case below is a real
    input shape a naive "\\d+-\\d+" pattern gets wrong."""

    @pytest.fixture(scope="class")
    def langs(self):
        import app.normalizers  # noqa: F401  (registers strategies)
        from app.normalizers.factory import normalizer_factory

        return {
            code: normalizer_factory.get_strategy(code)
            for code in ("en", "de", "ru", "sr", "hu", "ne", "fr")
        }

    def test_time_of_day_is_not_a_range(self, langs):
        # "10:00-11:30": "00-11" is ascending but spans two clock times.
        for code, strategy in langs.items():
            out = strategy.normalize("10:00-11:30")
            assert "-" not in out, code

    def test_prefix_currency_symbol_is_not_stranded(self, langs):
        # "$5-10" must not leave a bare "$" with no number to attach to.
        for code, strategy in langs.items():
            assert "$" not in strategy.normalize("$5-10"), code

    def test_space_grouped_thousands_are_not_a_range(self, langs):
        # "1 000-2 000": the inner "000-2" must not become a range.
        for code, strategy in langs.items():
            for text in ("1 000-2 000", "1 000-2 000"):
                assert "-" not in strategy.normalize(text), code

    def test_range_does_not_cross_a_line_break(self, langs):
        # A dash starting the next line is a markdown bullet, not a range.
        out = langs["en"].normalize("I have 3\n- 5 apples")
        assert "from" not in out

    def test_chains_are_not_read_pairwise(self, langs):
        for text in ("0-100-200", "1 - 2 - 3 - 4", "2023-12-25"):
            assert "from" not in langs["en"].normalize(text), text

    def test_phone_number_shape_is_not_a_range(self, langs):
        assert "from" not in langs["en"].normalize("call 555-1234")

    def test_decimal_pair_is_not_a_range(self, langs):
        assert "from" not in langs["en"].normalize("range 1.5-2.5")

    def test_descending_pair_is_a_score_not_a_range(self, langs):
        assert "from" not in langs["en"].normalize("final score 3-1")

    def test_sentence_final_range_still_normalizes(self, langs):
        # The trailing guard must not swallow ordinary sentence punctuation
        # — this is exactly the shape the feature exists for.
        assert langs["en"].normalize("Open 9-17.") == "Open from nine to seventeen."
        assert (
            langs["en"].normalize("Open 9-17, closed Sunday.")
            == "Open from nine to seventeen, closed Sunday."
        )

    def test_range_preceded_by_a_number_still_works(self, langs):
        # The grouped-thousands guard must not reject every range that
        # happens to follow a digit ("In 2020 10-15% ...", "Model 3 0-100").
        assert (
            langs["en"].normalize("In 2020 10-15% of people recovered.")
            == "In two thousand and twenty from ten to fifteen percent "
               "of people recovered."
        )
        assert "from zero to one hundred" in langs["en"].normalize("Model 3 0-100 km/h")

    def test_label_colon_after_a_range_is_not_a_time(self, langs):
        assert (
            langs["en"].normalize("Scale 0-100: excellent")
            == "Scale from zero to one hundred: excellent"
        )

    def test_spaced_prefix_currency_symbol_is_not_stranded(self, langs):
        for code, strategy in langs.items():
            for text in ("\u20AC 5-10", "$ 5-10"):
                out = strategy.normalize(text)
                assert "\u20AC" not in out and "$" not in out, f"{code}: {out}"

    def test_core_range_reading_works(self, langs):
        assert (
            langs["en"].normalize("0-100 km/h")
            == "from zero to one hundred kilometers per hour"
        )
        assert (
            langs["de"].normalize("von 0-100 km/h")
            == "von null bis einhundert Kilometer pro Stunde"
        )


class TestRussianCaseAgreementIsScoped:
    """The genitive repair must touch ONLY what the pipeline generated.

    An earlier blanket "inflect every cardinal after от/до" pass corrupted
    compound ordinals (whose leading components are spelled with the same
    cardinal words), rewrote already-correct source text, and crossed
    paragraph breaks."""

    @pytest.fixture(scope="class")
    def ru(self):
        from app.normalizers.ru.strategy import RussianNormalizerStrategy

        return RussianNormalizerStrategy()

    def test_year_ordinal_after_preposition_is_not_re_inflected(self, ru):
        # Only the LAST component of a Russian compound ordinal inflects.
        assert ru.normalize("до 1941 года") == "до тысяча девятьсот сорок первого года"
        assert ru.normalize("до 2023 года") == "до две тысячи двадцать третьего года"

    def test_date_after_preposition_is_not_re_inflected(self, ru):
        assert ru.normalize("до 25 декабря") == "до двадцать пятого декабря"

    def test_already_correct_source_text_is_left_alone(self, ru):
        assert ru.normalize("до тысячи метров") == "до тысячи метров"

    def test_normalization_is_idempotent(self, ru):
        once = ru.normalize("Диапазон 100-200 метров.")
        assert ru.normalize(once) == once

    def test_range_bounds_take_the_genitive(self, ru):
        assert ru.normalize("Диапазон 100-200.") == "Диапазон от ста до двухсот."
        assert ru.normalize("от 2 до 5 минут") == "от двух до пяти минут"

    def test_paragraph_break_survives(self, ru):
        assert "\n\n" in ru.normalize("от 2 до 5 минут.\n\nДальше текст.")

    def test_bound_marker_never_leaks(self, ru):
        from app.normalizers.ru.rules.range_handler import BOUND_MARKER

        for text in ("0-100 км/ч", "Диапазон 100-200.", f"{BOUND_MARKER}0-100"):
            assert BOUND_MARKER not in ru.normalize(text)


class TestNegativeNumbers:
    """A deleted minus inverts meaning in exactly the domains TTS serves
    (weather, finance), so the sign is spoken rather than dropped — but a
    dash that is arithmetic, a score or a range must stay untouched."""

    @pytest.fixture(scope="class")
    def langs(self):
        import app.normalizers  # noqa: F401  (registers strategies)
        from app.normalizers.factory import normalizer_factory

        return {
            code: normalizer_factory.get_strategy(code)
            for code in ("en", "de", "fr", "ru", "sr")
        }

    def test_negative_measurement_is_signed(self, langs):
        assert langs["en"].normalize("-5 °C") == "minus five degrees Celsius"
        assert langs["de"].normalize("-5 °C") == "minus fünf Grad Celsius"

    def test_negative_currency_is_signed_in_both_notations(self, langs):
        # Suffix code and prefix symbol: the symbol must stay adjacent to
        # the digits so the currency handler still reads it.
        assert (
            langs["en"].normalize("-$250") == "minus two hundred and fifty dollars"
        )
        assert (
            langs["en"].normalize("-250 EUR") == "minus two hundred and fifty euros"
        )

    def test_negative_decimal_keeps_its_unit(self, langs):
        assert langs["en"].normalize("-2,5 km") == "minus two point five kilometers"

    def test_scores_subtraction_and_ranges_are_not_signed(self, langs):
        for code, strategy in langs.items():
            for text in ("3-1", "5 - 3", "0-100 km/h", "2023-12-25"):
                assert "minus" not in strategy.normalize(text).lower(), f"{code}/{text}"
                assert "минус" not in strategy.normalize(text).lower(), f"{code}/{text}"


class TestSpaceGroupedThousands:
    """Opt-in per language: real typography in fr/ru/pl/sl/hr/sr/hu, absent
    in en/de — where enabling it would misread two adjacent numbers."""

    @pytest.fixture(scope="class")
    def langs(self):
        import app.normalizers  # noqa: F401  (registers strategies)
        from app.normalizers.factory import normalizer_factory

        return {
            code: normalizer_factory.get_strategy(code)
            for code in ("en", "fr", "ru")
        }

    def test_grouped_language_reads_the_whole_number(self, langs):
        assert langs["fr"].normalize("1 000 km") == "mille kilomètres"
        assert "тысяч" in langs["ru"].normalize("35 000 км")

    def test_nbsp_grouping_works_too(self, langs):
        assert langs["fr"].normalize("1 000 km") == "mille kilomètres"

    def test_ungrouped_language_is_unaffected(self, langs):
        # English does not space-group; "1 000" stays two numbers.
        assert langs["en"].normalize("1 000 km") == "one zero kilometers"


class TestSignGuardAllowlist:
    """A sign is only a sign where a number may START. These shapes each
    slipped through an earlier blocklist-shaped guard."""

    @pytest.fixture(scope="class")
    def langs(self):
        import app.normalizers  # noqa: F401  (registers strategies)
        from app.normalizers.factory import normalizer_factory

        return {
            code: normalizer_factory.get_strategy(code)
            for code in ("en", "de", "sr", "ru")
        }

    def test_ordinal_date_range_is_not_signed(self, langs):
        # "vom 5.-7. Mai": a period before the dash, not a sign.
        for code, strategy in langs.items():
            out = strategy.normalize("5.-7.")
            assert "minus" not in out.lower() and "минус" not in out, f"{code}: {out}"

    def test_unit_symbol_before_dash_is_not_signed(self, langs):
        # "50%-70%" must not become "50%minus 70%" (which also stranded
        # the raw "%" by breaking the percent handler's adjacency).
        out = langs["en"].normalize("50%-70%")
        assert "minus" not in out and "%" not in out

    def test_degree_symbol_before_dash_is_not_signed(self, langs):
        out = langs["en"].normalize("20°-25°")
        assert "minus" not in out

    def test_weather_table_shapes_are_signed(self, langs):
        # "digit space dash digit" IS a signed value — real subtraction is
        # written with a space on both sides.
        assert "minus three" in langs["en"].normalize("06:00 -3 °C")
        assert "minus five" in langs["en"].normalize("2024 -5 °C")
        assert "minus" not in langs["en"].normalize("Calculate 5 - 3 now")


class TestCleanupWhitespaceIsLinear:
    """The paragraph-break-preserving whitespace rules must stay linear:
    a combined "[^\\S\\n]*\\n[^\\S\\n]*" pattern rescanned long horizontal
    runs from every position (40 kB of spaces took 7.5 s)."""

    def test_long_whitespace_run_is_fast(self):
        import time

        from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

        handler = TTSCleanupHandler()
        for payload in (" " * 40000, " \t-" * 13000):
            start = time.perf_counter()
            handler.handle(payload)
            assert time.perf_counter() - start < 1.0

    def test_paragraph_breaks_still_survive(self):
        from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

        handler = TTSCleanupHandler()
        assert handler.handle("p1\n\n\n\np2") == "p1\n\np2"
        assert handler.handle("a  \n  b") == "a\nb"
        assert handler.handle("x   y") == "x y"


class TestMarkupWrappedValues:
    """Markup around a value must never change how the value is read.
    Wrappers that TTSCleanupHandler strips used to hide the value from
    every handler — the sign was deleted with the wrapper (inverting the
    meaning) and "__5 km__" reached the TTS engine as raw digits."""

    @pytest.fixture(scope="class")
    def langs(self):
        import app.normalizers  # noqa: F401  (registers strategies)
        from app.normalizers.factory import normalizer_factory

        return {
            code: normalizer_factory.get_strategy(code)
            for code in ("en", "de", "ru")
        }

    def test_markdown_bold_keeps_the_sign(self, langs):
        assert langs["en"].normalize("**-5 °C**") == "minus five degrees Celsius"
        assert (
            langs["de"].normalize("Es sind **-12 °C** heute.")
            == "Es sind minus zwölf Grad Celsius heute."
        )

    def test_low_quotes_keep_the_sign(self, langs):
        # „ is the standard opening quote in de/pl/hr/hu/sr.
        assert "minus" in langs["de"].normalize("Es sind „-5 °C“ heute.")

    def test_markdown_underline_does_not_hide_the_value(self, langs):
        # "_" is a word character, so "__5 km__" was one token and every
        # \b-anchored handler skipped it.
        assert langs["en"].normalize("__5 km__") == "five kilometers"
        assert langs["en"].normalize("__-5 km__") == "minus five kilometers"

    def test_multiplication_star_still_works(self, langs):
        # "*" must survive preclean — it doubles as the multiply sign.
        assert langs["en"].normalize("5*3") == "five times three"

    def test_url_placeholder_keeps_adjacent_content(self, langs):
        # An unanchored "<url>\S*" ate whatever was glued to it.
        assert langs["en"].normalize("<url>-5") == "minus five"
        assert "minus five degrees" in langs["en"].normalize("See <url>-5 °C today")


class TestNoQuadraticPaths:
    """Every regex applied to whole-request text must stay linear: the
    endpoint is CPU-bound and sync, so a quadratic path is a DoS lever.
    Each shape below was measured in seconds before its fix."""

    @pytest.fixture(scope="class")
    def langs(self):
        import app.normalizers  # noqa: F401  (registers strategies)
        from app.normalizers.factory import normalizer_factory

        return {
            code: normalizer_factory.get_strategy(code)
            for code in ("en", "ru", "hr", "sl", "hu", "fr")
        }

    @pytest.mark.parametrize(
        ("lang", "payload_kind"),
        [
            ("en", "newlines"),   # _bullets: 34 s at 40 kB
            ("ru", "grouped"),    # measurement guard: 3.2 s at 40 kB
            ("hr", "grouped"),
            ("sl", "grouped"),
            ("fr", "grouped"),
            ("hu", "grouped"),
            ("hu", "token"),      # suffix handler: 16 s at 40 kB
            ("hu", "digits"),
        ],
    )
    def test_adversarial_input_is_fast(self, langs, lang, payload_kind):
        import time

        payload = {
            "newlines": "\n" * 40000,
            "grouped": "123 " * 10000,
            "token": "a" * 40000,
            "digits": "1" * 40000,
        }[payload_kind]
        start = time.perf_counter()
        langs[lang].normalize(payload)
        assert time.perf_counter() - start < 2.0


class TestYearHandlerDecimalGuard:
    """The bare-year rule guarded against a following period but not a
    following comma — the decimal separator in these five languages — so
    it split ordinary decimals and leaked a raw comma into the output."""

    @pytest.mark.parametrize(
        ("lang", "text", "must_not_contain"),
        [
            ("sr", "Prosek je 100,5 poena.", ","),
            ("ru", "Курс 100,5 пункта", ","),
            ("hr", "Indeks 1250,75 danas", ","),
            ("pl", "Kurs 450,25 punktu", ","),
            ("sl", "Povprečje je 100,5 točke.", ","),
        ],
    )
    def test_decimal_is_not_split_by_the_year_rule(
        self, lang, text, must_not_contain
    ):
        import app.normalizers  # noqa: F401  (registers strategies)
        from app.normalizers.factory import normalizer_factory

        out = normalizer_factory.get_strategy(lang).normalize(text)
        assert must_not_contain not in out, out


class TestGroupedAmountWithScaleWord:
    """The scale-word pattern runs before the main currency pattern, so it
    needs the same grouped-amount token: "35 000 milijuna €" reproduced
    the exact "trideset pet NULA" bug the grouping work fixed."""

    @pytest.mark.parametrize(
        ("lang", "text", "must_not_contain"),
        [
            ("hr", "35 000 milijuna €", "nula"),
            ("sr", "35 000 miliona €", "nula"),
            ("sl", "35 000 milijonov €", "nič"),
            ("ru", "35 000 миллионов €", "ноль"),
            ("fr", "35 000 millions €", "zéro"),
        ],
    )
    def test_grouped_amount_before_a_scale_word(
        self, lang, text, must_not_contain
    ):
        import app.normalizers  # noqa: F401  (registers strategies)
        from app.normalizers.factory import normalizer_factory

        out = normalizer_factory.get_strategy(lang).normalize(text)
        assert must_not_contain not in out, out


class TestGermanScaleAbbreviations:
    """"Mio."/"Mrd." are the dominant spelling of scale words in German
    financial text but were not in scale_words, so "€2,5 Mrd." fell to the
    cents reading — "zwei Euro und fünfzig Cent Mrd.", two euros fifty in
    place of two and a half billion."""

    def test_abbreviated_billion_prefix_symbol(self, de):
        assert (
            de.normalize("Das Unternehmen ist €2,5 Mrd. wert.")
            == "Das Unternehmen ist zwei Komma fünf Milliarden Euro wert."
        )

    def test_suffix_symbol_keeps_the_sentence_period(self, de):
        # The abbreviation dot is consumed; a separate sentence period stays.
        assert (
            de.normalize("Der Umsatz betrug 2,5 Mrd. €.")
            == "Der Umsatz betrug zwei Komma fünf Milliarden Euro."
        )

    def test_abbreviation_expands_to_singular_after_one(self, de):
        assert de.normalize("€1 Mio.") == "eine Million Euro"

    def test_abbreviation_expands_to_plural(self, de):
        assert de.normalize("€2 Mio. fehlen.") == "zwei Millionen Euro fehlen."

    def test_dotless_headline_variant(self, de):
        assert de.normalize("Umsatz: 3 Mrd €") == "Umsatz: drei Milliarden Euro"

    def test_no_dot_leaks_from_the_abbreviation(self, de):
        # Longest-first alternation: the dotless "Mrd" branch must not win
        # over "Mrd." and leave the dot behind as a false sentence break.
        assert (
            de.normalize("Mit €2 Mrd. bewertet")
            == "Mit zwei Milliarden Euro bewertet"
        )

    def test_spelled_out_forms_unchanged(self, de):
        assert (
            de.normalize("Das kostet €1,5 Millionen.")
            == "Das kostet eins Komma fünf Millionen Euro."
        )

    def test_spelled_out_trillion(self, de):
        # "Billion"/"Billionen" had the same gap as the abbreviations.
        # ("Bio." stays unsupported: "Bio" is a common free-standing word.)
        assert (
            de.normalize("€1,5 Billionen Schulden")
            == "eins Komma fünf Billionen Euro Schulden"
        )


class TestPolishZlotySymbol:
    """"zł" — how Polish text actually writes its own currency — was in
    neither the currency pattern nor symbol_map, so "15 zł" reached the
    engine with the number read but the currency as raw letters."""

    def test_genitive_plural_form(self, pl):
        assert (
            pl.normalize("Bilet kosztuje 15 zł.")
            == "Bilet kosztuje piętnaście złotych."
        )

    def test_paucal_form(self, pl):
        assert pl.normalize("To kosztuje 2 zł.") == "To kosztuje dwa złote."

    def test_singular_form(self, pl):
        assert pl.normalize("Cena: 1 zł") == "Cena: jeden złoty"

    def test_decimal_reads_grosze(self, pl):
        assert (
            pl.normalize("Zapłaciłem 19,99 zł za bilet.")
            == "Zapłaciłem dziewiętnaście złotych"
               " i dziewięćdziesiąt dziewięć groszy za bilet."
        )

    def test_space_grouped_amount(self, pl):
        assert (
            pl.normalize("Nagroda to 1 500 zł.")
            == "Nagroda to tysiąc pięćset złotych."
        )

    def test_scale_word_before_zl(self, pl):
        assert (
            pl.normalize("Firma zainwestowała 2 miliony zł.")
            == "Firma zainwestowała dwa miliony złotych."
        )

    def test_zl_prefix_of_a_word_is_not_a_currency(self, pl):
        # \b keeps "zł" out of "złamane", "złoty" spelled out, "zła", ...
        assert pl.normalize("2 złamane nogi") == "dwa złamane nogi"
