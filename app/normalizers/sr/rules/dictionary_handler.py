from app.normalizers.common.dictionary_handler import BaseDictionaryHandler

from .base_handler import SerbianBaseHandler


class SerbianDictionaryHandler(SerbianBaseHandler, BaseDictionaryHandler):
    """
    Replaces words/phrases using dictionary.json.

    Matching convention (implemented by BaseDictionaryHandler, which mirrors
    the previous Serbian-local implementation): all-lowercase keys match
    case-insensitively ("bmw" matches BMW/Bmw/bmw); keys containing an
    uppercase letter match exactly ("Wi-Fi" matches only "Wi-Fi",
    never "wi-fi" or "WI-FI").
    """
