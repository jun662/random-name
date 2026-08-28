"""random-name-type 的公开 API。"""

from .exceptions import NamePoolExhaustedError
from .family import FamilyNameGenerator
from .generator import RandomName
from .types import CustomConfig, GenerateOptions, Language, NameStyle, NickStyle

__version__ = "2.0.0"

random_name = RandomName()

__all__ = [
    "__version__",
    "CustomConfig",
    "FamilyNameGenerator",
    "GenerateOptions",
    "Language",
    "NamePoolExhaustedError",
    "NameStyle",
    "NickStyle",
    "RandomName",
    "random_name",
]
