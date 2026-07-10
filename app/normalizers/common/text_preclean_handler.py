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
    _url_tag_pattern = re.compile(r"<url>\S*", re.IGNORECASE)

    def handle(self, text: str) -> str:
        text = self._emoji_pattern.sub("", text)
        text = self._url_pattern.sub("", text)
        text = self._url_tag_pattern.sub("", text)
        return super().handle(text)
