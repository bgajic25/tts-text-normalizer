from abc import ABC, abstractmethod
from typing import ClassVar, Optional, final


class NormalizationHandler(ABC):
    """
    Base class for one step in a normalization pipeline: a fixed-order chain
    where every handler transforms the text and passes it on.

    Subclasses implement ``_apply`` only. Forwarding to the next handler is
    done by ``handle`` itself, so a handler cannot accidentally break the
    chain by forgetting to forward.
    """
    _next_handler: Optional["NormalizationHandler"] = None

    def set_next(self, handler: "NormalizationHandler") -> "NormalizationHandler":
        """
        Sets the next handler in the chain.

        Args:
            handler: The next handler instance.

        Returns:
            The handler instance, to allow for fluent chaining
            (e.g., h1.set_next(h2).set_next(h3)).
        """
        self._next_handler = handler
        return handler

    @final
    def handle(self, text: str) -> str:
        """
        Applies this handler's rule and passes the result to the next
        handler in the chain. Do not override — implement ``_apply``.

        Args:
            text: The input text to normalize.

        Returns:
            The text after this handler and all following handlers ran.
        """
        text = self._apply(text)
        if self._next_handler:
            return self._next_handler.handle(text)
        return text

    @abstractmethod
    def _apply(self, text: str) -> str:
        """
        Applies this handler's normalization rule and returns the result.
        Must NOT forward to the next handler — ``handle`` does that.
        """


class NormalizerStrategy(ABC):
    """
    Abstract Base Class for a language-specific normalization strategy.
    This class encapsulates the entire normalization algorithm for one language.
    """
    @abstractmethod
    def normalize(self, text: str) -> str:
        """
        Performs normalization for a specific language.

        Args:
            text: The text to normalize.

        Returns:
            The fully normalized text.
        """
        pass


class ChainNormalizerStrategy(NormalizerStrategy):
    """
    Normalizer strategy declared as an ordered tuple of handler classes.

    Subclasses set ``handlers``; instances are created argument-free and
    linked in order at construction time. This replaces 16 near-identical
    hand-written ``_build_chain`` methods with one line per handler.

    Ordering rules every chain follows (enforced by convention, asserted
    by the grammar corpus):
    - ``TextPreCleanHandler`` first — emojis/URLs must never reach parsers.
    - Value handlers from most-specific to most-generic: dates before
      currencies/measurements, those before generic numbers — so specific
      formats are consumed before the generic number handler can eat them.
    - Year-inflecting languages put their year handler after measurement/
      multiplication ("100 km/h" and "5×100" must not be read as years)
      and before the generic number handler.
    - ``TTSCleanupHandler`` last — it splits dashes and strips markup that
      earlier handlers still need intact.
    """

    handlers: ClassVar[tuple[type[NormalizationHandler], ...]] = ()

    def __init__(self) -> None:
        if not self.handlers:
            raise ValueError(
                f"{type(self).__name__}.handlers must list at least one handler"
            )
        instances = [handler_cls() for handler_cls in self.handlers]
        for prev, nxt in zip(instances, instances[1:], strict=False):
            prev.set_next(nxt)
        self._chain_head: NormalizationHandler = instances[0]

    def normalize(self, text: str) -> str:
        """Executes the normalization chain on the input text."""
        return self._chain_head.handle(text)
