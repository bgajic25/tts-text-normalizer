from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import EnglishBaseHandler


class EnglishSignHandler(EnglishBaseHandler, BaseSignHandler):
    """
    Speaks a leading minus sign: "-5 °C" -> "minus five degrees Celsius".

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).
    """

    minus_word = "minus"
