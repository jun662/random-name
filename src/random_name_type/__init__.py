"""random-name-type 的公开 API。"""

from .exceptions import NamePoolExhaustedError
from .family import FamilyNameGenerator
from .foreign import ForeignFamilyNameGenerator, ForeignNameGenerator
from .generator import RandomName
from .types import (
    CustomConfig,
    ForeignRegion,
    GenerateOptions,
    Language,
    NameStyle,
    NickStyle,
)

__version__ = "2.1.0"

random_name = RandomName()

__all__ = [
    "__version__",
    "CustomConfig",
    "FamilyNameGenerator",
    "ForeignFamilyNameGenerator",
    "ForeignNameGenerator",
    "ForeignRegion",
    "GenerateOptions",
    "Language",
    "NamePoolExhaustedError",
    "NameStyle",
    "NickStyle",
    "RandomName",
    "random_name",
]
