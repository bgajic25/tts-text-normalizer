from app.normalizers.common.dictionary_handler import BaseDictionaryHandler

from .base_handler import CroatianBaseHandler


class CroatianDictionaryHandler(CroatianBaseHandler, BaseDictionaryHandler):
    """
    Replaces words/phrases using dictionary.json.

    Matching convention (BaseDictionaryHandler): all-lowercase keys match
    case-insensitively; keys containing an uppercase letter match exactly.
    The previous Croatian-local handler matched ALL keys case-insensitively;
    the Croatian dictionary contains only lowercase keys, so behaviour is
    unchanged for the current data.
    """
