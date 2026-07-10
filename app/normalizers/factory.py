from app.core.exceptions import LanguageNotSupportedError
from app.normalizers.base import NormalizerStrategy


class NormalizerFactory:
    """
    Factory for creating and managing language-specific normalizer strategies.
    A single shared instance (`normalizer_factory`) is created at module level.
    """

    def __init__(self) -> None:
        self._strategies: dict[str, type[NormalizerStrategy]] = {}
        self._cache: dict[str, NormalizerStrategy] = {}

    def register(
        self, lang_code: str, strategy_class: type[NormalizerStrategy]
    ) -> None:
        """Registers a new normalizer strategy class for a given language code."""
        self._strategies[lang_code] = strategy_class

    def get_strategy(self, lang_code: str) -> NormalizerStrategy:
        """
        Retrieves an instance of the normalizer strategy for the given language code.
        Instances are cached for performance.

        Args:
            lang_code: The two-letter language code (e.g., 'sr').

        Returns:
            An instance of the NormalizerStrategy.

        Raises:
            LanguageNotSupportedError: If no strategy is registered for the lang_code.
        """
        if lang_code in self._cache:
            return self._cache[lang_code]

        strategy_class = self._strategies.get(lang_code)
        if not strategy_class:
            raise LanguageNotSupportedError(lang_code)

        instance = strategy_class()
        self._cache[lang_code] = instance
        return instance

    @property
    def supported_languages(self) -> list[str]:
        """A sorted list of all registered language codes."""
        return sorted(self._strategies)


normalizer_factory = NormalizerFactory()
