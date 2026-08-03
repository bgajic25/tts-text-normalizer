from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import RussianBaseHandler

#: Marks a range bound this handler generated, so the strategy's
#: post-chain pass inflects EXACTLY those bounds and nothing else.
#:
#: The case repair cannot happen here (the bounds are still digits at this
#: point — the measurement/year/number handlers verbalize them later), and
#: it must not be done by matching "от/до + cardinal words" in the finished
#: text: that also rewrites compound ordinals whose leading components are
#: spelled with the same words ("до тысяча девятьсот сорок первого года")
#: and hand-written, already-correct Russian ("до тысячи метров").
#:
#: U+E000 is a Private Use Area code point: it cannot occur in real text,
#: it is not a word character (so ``\b`` still sees the digits behind it),
#: and the strategy strips any stray marker unconditionally.
BOUND_MARKER = ""

#: Same idea for a "между X и Y" bound, which needs a DIFFERENT case: между
#: governs the instrumental ("между десятью и двадцатью"), от/до/с the
#: genitive. Two markers keep the two post-chain passes from stealing each
#: other's bounds. U+E001 is the neighbouring Private Use code point.
INSTR_MARKER = ""


class RussianRangeHandler(RussianBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "от ... до ...":
    - "0-100 km/h"   -> "от 0 до 100 km/h"
    - "с 0-100 km/h" -> "с 0 до 100 km/h" (existing "с"/"от" kept)

    "между" is a "between"-class opener: Russian pairs it with "и", not with
    "до" ("между десятью и двадцатью"), and it must not collect a second
    opener ("между от десяти до двадцати"):
    - "между 10-20%" -> "между 10 и 20%"

    The numbers stay digits here; the measurement/year/number handlers
    verbalize them later, and ``RussianNormalizerStrategy.normalize`` then
    repairs the case of the marked bounds — от/до/с govern the genitive
    ("от нуля до ста километров в час"), между the instrumental ("между
    десятью и двадцатью"). Guards come from BaseRangeHandler (scores,
    times, ISO dates, chains, phone numbers, grouped thousands).

    KNOWN GAP: между also puts the UNIT NOUN in the instrumental ("между
    десятью и двадцатью процентами"), but the noun comes from the
    measurement data, which only carries nominative/genitive forms — the
    output keeps "процентов". The numerals, which carry the range meaning,
    are correct.
    """

    from_word = "от"
    to_word = "до"
    from_word_alternatives = ("от", "с")
    between_words = ("между",)
    between_to_word = "и"

    def _format_range(self, a: str, b: str, pre: str) -> str:
        opener = pre.strip()
        if opener.lower() in {w.lower() for w in self.between_words}:
            marker, joiner = INSTR_MARKER, self.between_to_word
        else:
            opener = opener or self.from_word
            marker, joiner = BOUND_MARKER, self.to_word
        return f"{opener} {marker}{a} {joiner} {marker}{b}"
