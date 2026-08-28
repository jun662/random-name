"""随机姓名与昵称生成器。"""

import random
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union

from .data import (
    CHINESE_NAME_DATA,
    CHINESE_STYLED_NAME_DATA,
    MULTI_LANGUAGE_NICK_DATA,
)
from .types import (
    ConfigInput,
    CustomConfig,
    GenerateOptions,
    Language,
    NameStyle,
    NickStyle,
    OptionsInput,
    coerce_enum,
    parse_config,
    parse_options,
    validate_gender,
)


class RandomName:
    """生成中文姓名和中、英、日、韩四语昵称。"""

    def __init__(self, config: ConfigInput = None, *, seed: Optional[int] = None) -> None:
        if seed is not None and (not isinstance(seed, int) or isinstance(seed, bool)):
            raise TypeError("seed 必须是整数或 None")
        self._rng = random.Random(seed)
        self._config = parse_config(config)

    @staticmethod
    def _validate_count(count: int) -> int:
        if not isinstance(count, int) or isinstance(count, bool):
            raise TypeError("count 必须是整数")
        if count < 0:
            raise ValueError("count 不能小于 0")
        return count

    @staticmethod
    def _combine(base: Sequence[str], custom: Optional[Sequence[str]], mix: bool) -> Tuple[str, ...]:
        base_values = tuple(base)
        if custom is None:
            return base_values
        custom_values = tuple(custom)
        return base_values + custom_values if mix else custom_values

    def _resolve_name_style(self, style: Optional[Union[NameStyle, str]]) -> Optional[NameStyle]:
        value = self._config.name_style if style is None else style
        return None if value is None else coerce_enum(value, NameStyle, "style")

    def _resolve_nick_style(self, style: Optional[Union[NickStyle, str]]) -> Optional[NickStyle]:
        value = self._config.nick_style if style is None else style
        return None if value is None else coerce_enum(value, NickStyle, "style")

    def _resolve_language(self, language: Optional[Union[Language, str]]) -> Language:
        value = self._config.language if language is None else language
        return coerce_enum(value, Language, "language")

    def _family_name_pool(self, include_compound_surname: bool) -> Tuple[str, ...]:
        base = tuple(CHINESE_NAME_DATA["family_names_single"])
        if include_compound_surname:
            base += tuple(CHINESE_NAME_DATA["family_names_compound"])

        custom = self._config.custom_family_names
        if custom is not None and not include_compound_surname:
            custom = tuple(item for item in custom if len(item) == 1)

        pool = self._combine(base, custom, self._config.mix_with_default)
        if not pool:
            raise ValueError("当前配置下没有可用姓氏")
        return pool

    def _base_given_items(self, gender: str, style: Optional[NameStyle]) -> Tuple[str, ...]:
        if style is not None:
            styled = CHINESE_STYLED_NAME_DATA[style]
            if gender == "mixed":
                return tuple(styled["male"]) + tuple(styled["female"])
            return tuple(styled[gender])

        if gender == "mixed":
            return tuple(CHINESE_NAME_DATA["male"]) + tuple(CHINESE_NAME_DATA["female"])
        return tuple(CHINESE_NAME_DATA[gender])

    def _given_name_candidates(
        self, gender: str, style: Optional[Union[NameStyle, str]] = None
    ) -> Tuple[str, ...]:
        """返回指定条件下所有完整名字候选，供家族去重使用。"""
        gender = validate_gender(gender)
        resolved_style = self._resolve_name_style(style)
        base_items = self._base_given_items(gender, resolved_style)

        if resolved_style is None:
            base_candidates = base_items + tuple(
                first + second for first in base_items for second in base_items
            )
        else:
            base_candidates = base_items

        custom = self._config.custom_given_names
        candidates = self._combine(base_candidates, custom, self._config.mix_with_default)
        if not candidates:
            raise ValueError("当前配置下没有可用名字")
        return candidates

    def _random_given_name(self, gender: str, style: Optional[Union[NameStyle, str]]) -> str:
        gender = validate_gender(gender)
        resolved_style = self._resolve_name_style(style)
        base_items = self._base_given_items(gender, resolved_style)
        custom = self._config.custom_given_names

        if custom is not None and not self._config.mix_with_default:
            return self._rng.choice(tuple(custom))

        if resolved_style is not None:
            return self._rng.choice(self._combine(base_items, custom, True))

        # 默认词库由单字组成，保持旧版约一半单字名、一半双字名的分布。
        if custom and self._rng.randrange(len(base_items) + len(custom)) >= len(base_items):
            return self._rng.choice(tuple(custom))
        first = self._rng.choice(base_items)
        return first if self._rng.randrange(2) else first + self._rng.choice(base_items)

    def _nick_data(
        self,
        style: Optional[Union[NickStyle, str]],
        language: Optional[Union[Language, str]],
    ) -> Tuple[Tuple[str, ...], Tuple[str, ...]]:
        resolved_language = self._resolve_language(language)
        resolved_style = self._resolve_nick_style(style)
        language_data = MULTI_LANGUAGE_NICK_DATA[resolved_language]
        data = language_data["default"] if resolved_style is None else language_data["styled"][resolved_style]
        headers = self._combine(
            data["headers"], self._config.custom_nick_headers, self._config.mix_with_default
        )
        foots = self._combine(
            data["foots"], self._config.custom_nick_foots, self._config.mix_with_default
        )
        if not headers or not foots:
            raise ValueError("当前配置下没有可用昵称数据")
        return headers, foots

    def get_nick_header(
        self,
        style: Optional[Union[NickStyle, str]] = None,
        language: Optional[Union[Language, str]] = None,
    ) -> str:
        return self._rng.choice(self._nick_data(style, language)[0])

    def get_nick_foot(
        self,
        style: Optional[Union[NickStyle, str]] = None,
        language: Optional[Union[Language, str]] = None,
    ) -> str:
        return self._rng.choice(self._nick_data(style, language)[1])

    def get_nick_name(
        self,
        style: Optional[Union[NickStyle, str]] = None,
        language: Optional[Union[Language, str]] = None,
    ) -> str:
        headers, foots = self._nick_data(style, language)
        return self._rng.choice(headers) + self._rng.choice(foots)

    def get_family_name(self, include_compound_surname: bool = True) -> str:
        return self._rng.choice(self._family_name_pool(bool(include_compound_surname)))

    def get_female_name(
        self,
        include_compound_surname: bool = True,
        style: Optional[Union[NameStyle, str]] = None,
    ) -> str:
        return self.get_family_name(include_compound_surname) + self._random_given_name("female", style)

    def get_male_name(
        self,
        include_compound_surname: bool = True,
        style: Optional[Union[NameStyle, str]] = None,
    ) -> str:
        return self.get_family_name(include_compound_surname) + self._random_given_name("male", style)

    def get_name(
        self,
        include_compound_surname: bool = True,
        style: Optional[Union[NameStyle, str]] = None,
    ) -> str:
        gender = "male" if self._rng.randrange(2) == 0 else "female"
        return self.get_family_name(include_compound_surname) + self._random_given_name(gender, style)

    def generate_names(
        self,
        count: int,
        options: OptionsInput = None,
        *,
        gender: Optional[str] = None,
        include_compound_surname: Optional[bool] = None,
        style: Optional[Union[NameStyle, str]] = None,
    ) -> List[str]:
        self._validate_count(count)
        parsed = parse_options(options)
        resolved_gender = validate_gender(parsed.gender if gender is None else gender)
        resolved_include = (
            parsed.include_compound_surname
            if include_compound_surname is None
            else bool(include_compound_surname)
        )
        resolved_style: Optional[Union[NameStyle, str]] = parsed.style if style is None else style

        result: List[str] = []
        for _ in range(count):
            current_gender = resolved_gender
            if current_gender == "mixed":
                current_gender = "male" if self._rng.randrange(2) == 0 else "female"
            if current_gender == "male":
                result.append(self.get_male_name(resolved_include, resolved_style))
            else:
                result.append(self.get_female_name(resolved_include, resolved_style))
        return result

    def generate_nick_names(
        self,
        count: int,
        style: Optional[Union[NickStyle, str]] = None,
        language: Optional[Union[Language, str]] = None,
    ) -> List[str]:
        self._validate_count(count)
        return [self.get_nick_name(style, language) for _ in range(count)]

    def add_custom_data(self, config: ConfigInput) -> None:
        if config is None:
            raise TypeError("config 不能是 None")
        self._config = parse_config(config, self._config)

    def reset_to_default(self) -> None:
        self._config = CustomConfig()

    def get_config(self) -> CustomConfig:
        return self._config

    def get_available_options(self) -> Dict[str, List[str]]:
        return {
            "name_styles": [item.value for item in NameStyle],
            "nick_styles": [item.value for item in NickStyle],
            "languages": [item.value for item in Language],
        }

    @property
    def nick_headers(self) -> Tuple[str, ...]:
        return self._nick_data(None, None)[0]

    @property
    def nick_foots(self) -> Tuple[str, ...]:
        return self._nick_data(None, None)[1]

    @property
    def female_name_items(self) -> Tuple[str, ...]:
        return self._base_given_items("female", None)

    @property
    def male_name_items(self) -> Tuple[str, ...]:
        return self._base_given_items("male", None)

    @property
    def family_name_items_single(self) -> Tuple[str, ...]:
        return tuple(CHINESE_NAME_DATA["family_names_single"])

    @property
    def family_name_items_compound(self) -> Tuple[str, ...]:
        return tuple(CHINESE_NAME_DATA["family_names_compound"])

    @property
    def all_names(self) -> Tuple[str, ...]:
        return self.female_name_items + self.male_name_items

    @property
    def family_name_items_all(self) -> Tuple[str, ...]:
        return self.family_name_items_single + self.family_name_items_compound

    # 旧版 camelCase API 兼容层。
    def getNickHeader(self, style: Any = None, language: Any = None) -> str:
        return self.get_nick_header(style, language)

    def getNickFoot(self, style: Any = None, language: Any = None) -> str:
        return self.get_nick_foot(style, language)

    def getNickName(self, style: Any = None, language: Any = None) -> str:
        return self.get_nick_name(style, language)

    def getFamilyName(self, sur: bool = True) -> str:
        return self.get_family_name(sur)

    def getFemaleName(self, sur: bool = True, style: Any = None) -> str:
        return self.get_female_name(sur, style)

    def getMaleName(self, sur: bool = True, style: Any = None) -> str:
        return self.get_male_name(sur, style)

    def getName(self, sur: bool = True, style: Any = None) -> str:
        return self.get_name(sur, style)

    def generateNames(self, count: int, options: OptionsInput = None) -> List[str]:
        return self.generate_names(count, options)

    def generateNickNames(self, count: int, style: Any = None, language: Any = None) -> List[str]:
        return self.generate_nick_names(count, style, language)

    def addCustomData(self, config: ConfigInput) -> None:
        self.add_custom_data(config)

    def resetToDefault(self) -> None:
        self.reset_to_default()

    def getConfig(self) -> CustomConfig:
        return self.get_config()

    def getAvailableOptions(self) -> Dict[str, List[str]]:
        options = self.get_available_options()
        return {
            "nameStyles": options["name_styles"],
            "nickStyles": options["nick_styles"],
            "languages": options["languages"],
        }

    @property
    def nickHeader(self) -> Tuple[str, ...]:
        return self.nick_headers

    @property
    def nickFoot(self) -> Tuple[str, ...]:
        return self.nick_foots

    @property
    def femaleNameItems(self) -> Tuple[str, ...]:
        return self.female_name_items

    @property
    def maleNameItems(self) -> Tuple[str, ...]:
        return self.male_name_items

    @property
    def familyNameItemsSin(self) -> Tuple[str, ...]:
        return self.family_name_items_single

    @property
    def familyNameItemsSur(self) -> Tuple[str, ...]:
        return self.family_name_items_compound

    @property
    def allName(self) -> Tuple[str, ...]:
        return self.all_names

    @property
    def familyNameItemsAll(self) -> Tuple[str, ...]:
        return self.family_name_items_all

