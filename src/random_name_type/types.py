"""公开枚举、配置对象与类型辅助函数。"""

from dataclasses import dataclass, fields, replace
from enum import Enum
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple, Type, TypeVar, Union


class NameStyle(str, Enum):
    TRADITIONAL = "traditional"
    MODERN = "modern"
    LITERARY = "literary"
    CLASSICAL = "classical"


class NickStyle(str, Enum):
    CUTE = "cute"
    FUNNY = "funny"
    INTERNET = "internet"
    COOL = "cool"
    FRESH = "fresh"
    ANIME = "anime"


class Language(str, Enum):
    CHINESE = "zh"
    ENGLISH = "en"
    JAPANESE = "ja"
    KOREAN = "ko"


class ForeignRegion(str, Enum):
    ENGLISH = "english"
    FRENCH = "french"
    GERMAN = "german"
    SPANISH = "spanish"
    ITALIAN = "italian"
    RUSSIAN = "russian"
    MIXED = "mixed"


@dataclass(frozen=True)
class CustomConfig:
    custom_family_names: Optional[Sequence[str]] = None
    custom_given_names: Optional[Sequence[str]] = None
    custom_nick_headers: Optional[Sequence[str]] = None
    custom_nick_foots: Optional[Sequence[str]] = None
    name_style: Optional[NameStyle] = None
    nick_style: Optional[NickStyle] = None
    language: Language = Language.CHINESE
    mix_with_default: bool = False


@dataclass(frozen=True)
class GenerateOptions:
    gender: str = "mixed"
    include_compound_surname: bool = True
    style: Optional[NameStyle] = None


ConfigInput = Optional[Union[CustomConfig, Mapping[str, Any]]]
OptionsInput = Optional[Union[GenerateOptions, Mapping[str, Any]]]

_CONFIG_ALIASES = {
    "customFamilyNames": "custom_family_names",
    "customGivenNames": "custom_given_names",
    "customNickHeaders": "custom_nick_headers",
    "customNickFoots": "custom_nick_foots",
    "nameStyle": "name_style",
    "nickStyle": "nick_style",
    "mixWithDefault": "mix_with_default",
}
_OPTIONS_ALIASES = {"sur": "include_compound_surname"}
_E = TypeVar("_E", bound=Enum)


def coerce_enum(value: Any, enum_type: Type[_E], field_name: str) -> _E:
    if isinstance(value, enum_type):
        return value
    try:
        return enum_type(value)
    except (TypeError, ValueError) as exc:
        choices = ", ".join(item.value for item in enum_type)
        raise ValueError(f"{field_name} 必须是以下值之一: {choices}") from exc


def validate_gender(value: str) -> str:
    if value not in {"male", "female", "mixed"}:
        raise ValueError("gender 必须是 male、female 或 mixed")
    return value


def _normalise_strings(value: Optional[Sequence[str]], field_name: str) -> Optional[Tuple[str, ...]]:
    if value is None:
        return None
    if isinstance(value, (str, bytes)):
        raise TypeError(f"{field_name} 必须是字符串序列，不能是单个字符串")
    normalised = tuple(item.strip() for item in value)
    if not normalised or any(not item for item in normalised):
        raise ValueError(f"{field_name} 不能是空列表，也不能包含空字符串")
    return normalised


def parse_config(config: ConfigInput = None, base: Optional[CustomConfig] = None) -> CustomConfig:
    if config is None:
        result = base or CustomConfig()
    elif isinstance(config, CustomConfig):
        result = config if base is None else replace(base, **{
            field.name: getattr(config, field.name) for field in fields(CustomConfig)
        })
    elif isinstance(config, Mapping):
        valid = {field.name for field in fields(CustomConfig)}
        values: Dict[str, Any] = {}
        for key, value in config.items():
            normalised_key = _CONFIG_ALIASES.get(key, key)
            if normalised_key not in valid:
                raise TypeError(f"未知配置项: {key}")
            values[normalised_key] = value
        result = replace(base or CustomConfig(), **values)
    else:
        raise TypeError("config 必须是 CustomConfig、映射或 None")

    return CustomConfig(
        custom_family_names=_normalise_strings(result.custom_family_names, "custom_family_names"),
        custom_given_names=_normalise_strings(result.custom_given_names, "custom_given_names"),
        custom_nick_headers=_normalise_strings(result.custom_nick_headers, "custom_nick_headers"),
        custom_nick_foots=_normalise_strings(result.custom_nick_foots, "custom_nick_foots"),
        name_style=None if result.name_style is None else coerce_enum(result.name_style, NameStyle, "name_style"),
        nick_style=None if result.nick_style is None else coerce_enum(result.nick_style, NickStyle, "nick_style"),
        language=coerce_enum(result.language, Language, "language"),
        mix_with_default=bool(result.mix_with_default),
    )


def parse_options(options: OptionsInput = None) -> GenerateOptions:
    if options is None:
        result = GenerateOptions()
    elif isinstance(options, GenerateOptions):
        result = options
    elif isinstance(options, Mapping):
        valid = {field.name for field in fields(GenerateOptions)}
        values: Dict[str, Any] = {}
        for key, value in options.items():
            if key == "language":
                continue  # 兼容旧版中存在但从未生效的字段。
            normalised_key = _OPTIONS_ALIASES.get(key, key)
            if normalised_key not in valid:
                raise TypeError(f"未知批量选项: {key}")
            values[normalised_key] = value
        result = GenerateOptions(**values)
    else:
        raise TypeError("options 必须是 GenerateOptions、映射或 None")

    return GenerateOptions(
        gender=validate_gender(result.gender),
        include_compound_surname=bool(result.include_compound_surname),
        style=None if result.style is None else coerce_enum(result.style, NameStyle, "style"),
    )
