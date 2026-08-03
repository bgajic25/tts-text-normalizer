from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import SlovenianBaseHandler


class SlovenianSignHandler(SlovenianBaseHandler, BaseSignHandler):
    """
    Speaks a leading minus sign: "-5 °C" -> "minus pet stopinj Celzija".

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "minus" is the everyday Slovenian reading of the sign and it is
    indeclinable, so the quantity behind it keeps the form it would have
    on its own ("minus dve vejica pet kilometrov"): no case or gender
    agreement is needed here.
    """

    minus_word = "minus"
