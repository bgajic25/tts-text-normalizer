from app.normalizers.common.dictionary_handler import BaseDictionaryHandler

from .base_handler import SlovenianBaseHandler


class DictionaryHandler(SlovenianBaseHandler, BaseDictionaryHandler):
    """
    Replaces words/phrases using dictionary.json.

    Matching convention (BaseDictionaryHandler): all-lowercase keys match
    case-insensitively; keys containing an uppercase letter match exactly.
    The Slovenian dictionary is currently empty, so this handler is a no-op.
    """
