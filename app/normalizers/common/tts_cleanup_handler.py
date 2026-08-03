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
    # [^\S\n] ("whitespace except \n"), not \s: with re.MULTILINE, ^ matches
    # at every line start, so a \s* here rescans the whole following
    # whitespace run from each one looking for a bullet glyph — quadratic
    # (measured: 34 s for 40 kB of newlines, reachable through the API).
    _bullets = re.compile(
        r"^[^\S\n]*[•▪►▸●○◦→⟶☞✓✔✗✘☐☑][^\S\n]*", re.MULTILINE
    )
    _quotes = re.compile(r"[\"“”«»„]")
    # Apostrophe (' or ’) NOT between two word characters. An apostrophe is
    # kept only when it has a word character on BOTH sides (elision).
    _loose_apostrophes = re.compile(r"(?<!\w)['’]|['’](?!\w)")
    # Whitespace is normalized in three steps so PARAGRAPH BREAKS SURVIVE
    # (TTS engines pause on them): [^\S\n] is "whitespace except \n", so
    # collapsing horizontal runs can no longer swallow the newlines the way
    # a plain \s{2,} rule did.
    # Each step is a SINGLE quantifier over a character class, which the
    # regex engine matches in linear time. Combining them into one pattern
    # ("[^\S\n]*\n[^\S\n]*") is quadratic: on a long run of horizontal
    # whitespace with no newline, the leading star rescans the whole run
    # from every position (measured: 7.5 s for 40 kB of spaces).
    _multi_spaces = re.compile(r"[^\S\n]+")
    _space_around_newline = re.compile(r" ?\n ?")
    _multi_newlines = re.compile(r"\n{3,}")

    def _apply(self, text: str) -> str:
        text = self._multi_dots.sub(". ", text)
        text = self._dashes.sub(" ", text)
        text = self._md_bold.sub("", text)
        text = self._md_underline.sub("", text)
        text = self._bullets.sub("", text)
        text = self._quotes.sub("", text)
        text = self._loose_apostrophes.sub("", text)
        text = self._multi_spaces.sub(" ", text)
        text = self._space_around_newline.sub("\n", text)
        text = self._multi_newlines.sub("\n\n", text)
        return text.strip()
