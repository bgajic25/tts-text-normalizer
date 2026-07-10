"""
Normalizers package.

Importing this package registers every language strategy with the shared
`normalizer_factory`, so the factory is fully populated at import time —
no ASGI startup required.
"""
from app.normalizers.ca.strategy import CatalanNormalizerStrategy
from app.normalizers.de.strategy import GermanNormalizerStrategy
from app.normalizers.el.strategy import GreekNormalizerStrategy
from app.normalizers.en.strategy import EnglishNormalizerStrategy
from app.normalizers.es.strategy import SpanishNormalizerStrategy
from app.normalizers.factory import normalizer_factory
from app.normalizers.fr.strategy import FrenchNormalizerStrategy
from app.normalizers.hr.strategy import CroatianNormalizerStrategy
from app.normalizers.hu.strategy import HungarianNormalizerStrategy
from app.normalizers.it.strategy import ItalianNormalizerStrategy
from app.normalizers.mt.strategy import MalteseNormalizerStrategy
from app.normalizers.ne.strategy import NepaliNormalizerStrategy
from app.normalizers.pl.strategy import PolishNormalizerStrategy
from app.normalizers.pt.strategy import PortugueseNormalizerStrategy
from app.normalizers.ru.strategy import RussianNormalizerStrategy
from app.normalizers.sl.strategy import SlovenianNormalizerStrategy
from app.normalizers.sr.strategy import SerbianNormalizerStrategy

normalizer_factory.register("ca", CatalanNormalizerStrategy)
normalizer_factory.register("de", GermanNormalizerStrategy)
normalizer_factory.register("el", GreekNormalizerStrategy)
normalizer_factory.register("en", EnglishNormalizerStrategy)
normalizer_factory.register("es", SpanishNormalizerStrategy)
normalizer_factory.register("fr", FrenchNormalizerStrategy)
normalizer_factory.register("hr", CroatianNormalizerStrategy)
normalizer_factory.register("hu", HungarianNormalizerStrategy)
normalizer_factory.register("it", ItalianNormalizerStrategy)
normalizer_factory.register("mt", MalteseNormalizerStrategy)
normalizer_factory.register("ne", NepaliNormalizerStrategy)
normalizer_factory.register("pl", PolishNormalizerStrategy)
normalizer_factory.register("pt", PortugueseNormalizerStrategy)
normalizer_factory.register("ru", RussianNormalizerStrategy)
normalizer_factory.register("sl", SlovenianNormalizerStrategy)
normalizer_factory.register("sr", SerbianNormalizerStrategy)
