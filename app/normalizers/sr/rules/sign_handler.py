from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import SerbianBaseHandler


class SerbianSignHandler(SerbianBaseHandler, BaseSignHandler):
    """
    Speaks a leading minus sign: "-5 °C" -> "minus pet stepeni Celzijusa".

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "minus" is the everyday Serbian reading of the sign; the number keeps
    its nominative form after it ("minus dva zarez pet kilometara"), so no
    case agreement is needed here.
    """

    minus_word = "minus"
