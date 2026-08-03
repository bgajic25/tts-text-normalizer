from app.normalizers.common.dictionary_handler import BaseDictionaryHandler

from .base_handler import RussianBaseHandler


class RussianDictionaryHandler(RussianBaseHandler, BaseDictionaryHandler):
    """
    Replaces words/phrases using dictionary.json.

    Matching convention (BaseDictionaryHandler): all-lowercase keys match
    case-insensitively; keys containing an uppercase letter match exactly.
    The previous Russian-local handler matched ALL keys case-insensitively;
    the Russian dictionary contains only lowercase keys, so behaviour is
    unchanged for the current data.
    """
