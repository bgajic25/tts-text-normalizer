from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import EnglishBaseHandler


class EnglishCurrencyHandler(EnglishBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1,234.56, $11,230.00, 1,234.56€, or 500 USD."""

    conjunction = "and"
