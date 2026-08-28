"""固定姓氏、实例内避免重名的家族姓名生成器。"""

from typing import Any, List, Optional, Set, Tuple, Union

from .exceptions import NamePoolExhaustedError
from .generator import RandomName
from .types import ConfigInput, NameStyle, validate_gender


class FamilyNameGenerator(RandomName):
    """为同一姓氏的家族成员逐个生成不重复姓名。"""

    def __init__(
        self,
        family_name: str,
        config: ConfigInput = None,
        *,
        seed: Optional[int] = None,
    ) -> None:
        if not isinstance(family_name, str):
            raise TypeError("family_name 必须是字符串")
        normalised = family_name.strip()
        if not normalised:
            raise ValueError("family_name 不能为空")
        self._fixed_family_name = normalised
        self._generated_names: List[str] = []
        self._generated_name_set: Set[str] = set()
        super().__init__(config, seed=seed)

    @property
    def family_name(self) -> str:
        return self._fixed_family_name

    @property
    def generated_names(self) -> Tuple[str, ...]:
        return tuple(self._generated_names)

    def get_family_name(self, include_compound_surname: bool = True) -> str:
        del include_compound_surname
        return self._fixed_family_name

    def generate_name(
        self,
        *,
        gender: str = "mixed",
        style: Optional[Union[NameStyle, str]] = None,
        generation_character: Optional[str] = None,
        generation_position: str = "first",
    ) -> str:
        gender = validate_gender(gender)
        if generation_position not in {"first", "last"}:
            raise ValueError("generation_position 必须是 first 或 last")
        if generation_character is not None:
            if not isinstance(generation_character, str):
                raise TypeError("generation_character 必须是字符串或 None")
            generation_character = generation_character.strip()
            if len(generation_character) != 1:
                raise ValueError("generation_character 必须恰好包含一个字")

        candidates = self._given_name_candidates(gender, style)
        if generation_character is not None:
            if generation_position == "first":
                candidates = tuple(generation_character + candidate[-1] for candidate in candidates)
            else:
                candidates = tuple(candidate[0] + generation_character for candidate in candidates)

        # 多种原始候选可能映射到同一个辈分名，按出现顺序去重。
        full_candidates = tuple(
            dict.fromkeys(self._fixed_family_name + candidate for candidate in candidates)
        )
        available = tuple(
            candidate for candidate in full_candidates if candidate not in self._generated_name_set
        )
        if not available:
            raise NamePoolExhaustedError("当前家族生成条件下已没有未使用的姓名")

        selected = self._rng.choice(available)
        self._generated_name_set.add(selected)
        self._generated_names.append(selected)
        return selected

    def reset_history(self) -> None:
        self._generated_names.clear()
        self._generated_name_set.clear()

    def generateName(
        self,
        gender: str = "mixed",
        style: Any = None,
        generationCharacter: Optional[str] = None,
        generationPosition: str = "first",
    ) -> str:
        return self.generate_name(
            gender=gender,
            style=style,
            generation_character=generationCharacter,
            generation_position=generationPosition,
        )

    def resetHistory(self) -> None:
        self.reset_history()

    @property
    def generatedNames(self) -> Tuple[str, ...]:
        return self.generated_names

