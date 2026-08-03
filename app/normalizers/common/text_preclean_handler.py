"""Language-independent pre-cleaning: emojis, URLs, <url> placeholders.

Runs FIRST in every language chain, before any parsing handler, so that
emojis/URLs can never confuse date/number/currency recognition.
Ported from the project's n8n cleanup workflow.
"""
import re

from app.normalizers.base import NormalizationHandler


class TextPreCleanHandler(NormalizationHandler):
    """Removes emojis/pictographs, raw URLs and ``<url>`` placeholders."""

    # Emoji / pictograph ranges (ported from the n8n workflow):
    # U+1F600-U+1F6FF  emoticons + transport/map symbols
    # U+1F900-U+1F9FF  supplemental symbols and pictographs
    # U+1FA00-U+1FAFF  symbols and pictographs extended-A
    # U+2600-U+27BF    misc symbols + dingbats
    # U+FE00-U+FE0F    variation selectors
    # U+1F000-U+1F02F  mahjong/domino tiles
    # U+1F0A0-U+1F0FF  playing cards
    # U+200D           zero-width joiner, U+20E3 combining keycap
    # U+E0020-U+E007F  tag characters (flag sequences)
    _emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F6FF"
        "\U0001F900-\U0001F9FF"
        "\U0001FA00-\U0001FAFF"
        "\u2600-\u27BF"
        "\uFE00-\uFE0F"
        "\U0001F000-\U0001F02F"
        "\U0001F0A0-\U0001F0FF"
        "\u200D"
        "\u20E3"
        "\U000E0020-\U000E007F"
        "]+"
    )

    _url_pattern = re.compile(r"https?://\S+", re.IGNORECASE)
    #: Only the placeholder itself — an unanchored \S* also ate whatever was
    #: glued to it ("<url>-5 °C" lost the value and stranded "°C", and
    #: "<url>." lost the sentence break).
    _url_tag_pattern = re.compile(r"<url>", re.IGNORECASE)

    #: Markdown UNDERLINE is stripped HERE rather than in
    #: TTSCleanupHandler, because "_" is a word character: "__5 km__" is a
    #: single \w token, so every \b-anchored value handler skipped it and
    #: the raw digits and unit reached the TTS engine. Removing it first
    #: lets the normal handlers see the number.
    #: "*" stays for TTSCleanupHandler: it is NOT a word character (so it
    #: never hid a number), and it doubles as the multiplication sign,
    #: which the multiplication handler still needs ("5*3").
    _md_underline = re.compile(r"__")

    #: Punctuation that, when it trails a URL, belongs to the sentence, not
    #: the URL: "see https://x.co." must keep its sentence-final period and
    #: "(https://x.co)" its closing parenthesis.
    _TRAILING_PUNCTUATION = ".,;:!?)]\"'"

    def _apply(self, text: str) -> str:
        text = self._emoji_pattern.sub("", text)
        text = self._url_pattern.sub(self._drop_url_keep_punctuation, text)
        text = self._url_tag_pattern.sub("", text)
        return self._md_underline.sub("", text)

    @classmethod
    def _drop_url_keep_punctuation(cls, match: "re.Match[str]") -> str:
        url = match.group(0)
        return url[len(url.rstrip(cls._TRAILING_PUNCTUATION)):]
