"""Language-independent final cleanup for TTS-friendly output.

Runs LAST in every language chain. Ported from the project's n8n cleanup
workflow — the substitution ORDER below is part of the contract.

Deviation from the (Serbian-only) n8n workflow: straight/typographic
apostrophes (' and ’) are removed ONLY when they are NOT between two word
characters, so intra-word elision like "l'heure", "it's" or "dell'acqua"
survives for the Romance/Germanic languages.
"""
import re

from app.normalizers.base import NormalizationHandler


class TTSCleanupHandler(NormalizationHandler):
    """Final text cleanup for TTS: dashes, markdown, bullets, quotes, spacing."""

    _multi_dots = re.compile(r"\.{2,}")
    # All dash types become a space. This intentionally also splits
    # num2words hyphens ("forty-two" -> "forty two") — desired for TTS.
    _dashes = re.compile(r"[-–—]")
    _md_bold = re.compile(r"\*\*?")
    _md_underline = re.compile(r"__")
    _bullets = re.compile(r"^[\s]*[•▪►▸●○◦→⟶☞✓✔✗✘☐☑]\s*", re.MULTILINE)
    _quotes = re.compile(r"[\"“”«»„]")
    # Apostrophe (' or ’) NOT between two word characters. An apostrophe is
    # kept only when it has a word character on BOTH sides (elision).
    _loose_apostrophes = re.compile(r"(?<!\w)['’]|['’](?!\w)")
    _multi_spaces = re.compile(r"\s{2,}")
    _multi_newlines = re.compile(r"\n{3,}")

    def handle(self, text: str) -> str:
        text = self._multi_dots.sub(". ", text)
        text = self._dashes.sub(" ", text)
        text = self._md_bold.sub("", text)
        text = self._md_underline.sub("", text)
        text = self._bullets.sub("", text)
        text = self._quotes.sub("", text)
        text = self._loose_apostrophes.sub("", text)
        text = self._multi_spaces.sub(" ", text)
        text = self._multi_newlines.sub("\n\n", text)
        text = text.strip()
        return super().handle(text)
