from app.normalizers.common.dictionary_handler import BaseDictionaryHandler

from .base_handler import MalteseBaseHandler


class MalteseDictionaryHandler(MalteseBaseHandler, BaseDictionaryHandler):
    """
    Normalizes abbreviations and set phrases from data/dictionary.json.

    All-lowercase keys match case-insensitively; keys with any uppercase
    letter match exactly (see BaseDictionaryHandler). Longer keys win.
    """
