from app.normalizers.common.dictionary_handler import BaseDictionaryHandler

from .base_handler import FrenchBaseHandler


class DictionaryHandler(FrenchBaseHandler, BaseDictionaryHandler):
    """
    Replaces phrases from data/dictionary.json.

    All-lowercase keys match case-insensitively; keys with any uppercase
    letter match exactly (see BaseDictionaryHandler).
    """
