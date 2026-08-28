"""国外姓名中文译名生成器。"""

import random
import re
from typing import Any, Dict, List, Optional, Set, Tuple, Union

from .data.foreign_zh import FOREIGN_TRANSLATED_NAME_DATA
from .exceptions import NamePoolExhaustedError
from .types import ForeignRegion, coerce_enum, validate_gender


RegionInput = Union[ForeignRegion, str]
CONCRETE_FOREIGN_REGIONS = tuple(
    region for region in ForeignRegion if region is not ForeignRegion.MIXED
)


def _validate_seed(seed: Optional[int]) -> None:
    if seed is not None and (not isinstance(seed, int) or isinstance(seed, bool)):
        raise TypeError("seed 必须是整数或 None")


def _validate_count(count: int) -> int:
    if not isinstance(count, int) or isinstance(count, bool):
        raise TypeError("count 必须是整数")
    if count < 0:
        raise ValueError("count 不能小于 0")
    return count


def _coerce_region(region: RegionInput) -> ForeignRegion:
    return coerce_enum(region, ForeignRegion, "region")


def _given_pool(region: ForeignRegion, gender: str) -> Tuple[str, ...]:
    data = FOREIGN_TRANSLATED_NAME_DATA[region]
    if gender == "mixed":
        return tuple(dict.fromkeys(data["male"] + data["female"]))
    return data[gender]


class ForeignNameGenerator:
    """生成统一为“名字·姓氏”格式的国外姓名中文译名。"""

    def __init__(
        self,
        region: RegionInput = ForeignRegion.MIXED,
        *,
        seed: Optional[int] = None,
    ) -> None:
        _validate_seed(seed)
        self._region = _coerce_region(region)
        self._rng = random.Random(seed)

    @property
    def region(self) -> ForeignRegion:
        return self._region

    def _resolve_region(self, region: Optional[RegionInput]) -> ForeignRegion:
        resolved = self._region if region is None else _coerce_region(region)
        if resolved is ForeignRegion.MIXED:
            return self._rng.choice(CONCRETE_FOREIGN_REGIONS)
        return resolved

    def get_family_name(self, region: Optional[RegionInput] = None) -> str:
        resolved = self._resolve_region(region)
        return self._rng.choice(FOREIGN_TRANSLATED_NAME_DATA[resolved]["family"])

    def get_name(
        self,
        gender: str = "mixed",
        region: Optional[RegionInput] = None,
    ) -> str:
        gender = validate_gender(gender)
        resolved = self._resolve_region(region)
        if gender == "mixed":
            gender = "male" if self._rng.randrange(2) == 0 else "female"
        given_name = self._rng.choice(_given_pool(resolved, gender))
        family_name = self._rng.choice(FOREIGN_TRANSLATED_NAME_DATA[resolved]["family"])
        return f"{given_name}·{family_name}"

    def get_male_name(self, region: Optional[RegionInput] = None) -> str:
        return self.get_name("male", region)

    def get_female_name(self, region: Optional[RegionInput] = None) -> str:
        return self.get_name("female", region)

    def generate_names(
        self,
        count: int,
        gender: str = "mixed",
        region: Optional[RegionInput] = None,
    ) -> List[str]:
        _validate_count(count)
        validate_gender(gender)
        if region is not None:
            _coerce_region(region)
        return [self.get_name(gender, region) for _ in range(count)]

    def get_available_regions(self) -> List[str]:
        return [region.value for region in ForeignRegion]

    # 与项目其他生成器一致的 camelCase 便捷别名。
    def getFamilyName(self, region: Optional[RegionInput] = None) -> str:
        return self.get_family_name(region)

    def getName(self, gender: str = "mixed", region: Optional[RegionInput] = None) -> str:
        return self.get_name(gender, region)

    def getMaleName(self, region: Optional[RegionInput] = None) -> str:
        return self.get_male_name(region)

    def getFemaleName(self, region: Optional[RegionInput] = None) -> str:
        return self.get_female_name(region)

    def generateNames(
        self,
        count: int,
        gender: str = "mixed",
        region: Optional[RegionInput] = None,
    ) -> List[str]:
        return self.generate_names(count, gender, region)

    def getAvailableRegions(self) -> List[str]:
        return self.get_available_regions()


class ForeignFamilyNameGenerator:
    """固定一个中文译姓，逐个生成不重名的国外姓名中文译名。"""

    def __init__(
        self,
        region: RegionInput = ForeignRegion.MIXED,
        family_name: Optional[str] = None,
        *,
        seed: Optional[int] = None,
    ) -> None:
        _validate_seed(seed)
        self._rng = random.Random(seed)
        requested_region = _coerce_region(region)
        self._region = (
            self._rng.choice(CONCRETE_FOREIGN_REGIONS)
            if requested_region is ForeignRegion.MIXED
            else requested_region
        )

        if family_name is None:
            family_name = self._rng.choice(
                FOREIGN_TRANSLATED_NAME_DATA[self._region]["family"]
            )
        elif not isinstance(family_name, str):
            raise TypeError("family_name 必须是字符串或 None")
        else:
            family_name = family_name.strip()
            if not family_name:
                raise ValueError("family_name 不能为空")
            if "·" in family_name:
                raise ValueError("family_name 不能包含中文间隔号 ·")
            if re.search(r"[A-Za-z]", family_name):
                raise ValueError("family_name 不能包含英文字母")

        self._family_name = family_name
        self._generated_names: List[str] = []
        self._generated_name_set: Set[str] = set()

    @property
    def region(self) -> ForeignRegion:
        return self._region

    @property
    def family_name(self) -> str:
        return self._family_name

    @property
    def generated_names(self) -> Tuple[str, ...]:
        return tuple(self._generated_names)

    def get_family_name(self) -> str:
        return self._family_name

    def generate_name(self, gender: str = "mixed") -> str:
        gender = validate_gender(gender)
        candidates = tuple(
            f"{given_name}·{self._family_name}"
            for given_name in _given_pool(self._region, gender)
        )
        available = tuple(
            candidate for candidate in candidates if candidate not in self._generated_name_set
        )
        if not available:
            raise NamePoolExhaustedError("当前国外家族生成条件下已没有未使用的姓名")

        selected = self._rng.choice(available)
        self._generated_name_set.add(selected)
        self._generated_names.append(selected)
        return selected

    def reset_history(self) -> None:
        self._generated_names.clear()
        self._generated_name_set.clear()

    def getFamilyName(self) -> str:
        return self.get_family_name()

    def generateName(self, gender: str = "mixed") -> str:
        return self.generate_name(gender)

    def resetHistory(self) -> None:
        self.reset_history()

    @property
    def generatedNames(self) -> Tuple[str, ...]:
        return self.generated_names
