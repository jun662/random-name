"""直接使用 random-name-type 内置词库生成两组祖孙三代姓名。"""

import argparse
from typing import Optional, Tuple

from random_name_type import (
    FamilyNameGenerator,
    ForeignFamilyNameGenerator,
    ForeignRegion,
    NameStyle,
    RandomName,
)


RELATIONS = ("爷爷", "父亲", "儿子")

FamilyMembers = Tuple[Tuple[str, str], ...]


def generate_xuanhuan_family(seed: Optional[int] = None) -> Tuple[str, FamilyMembers]:
    """从内置中文词库随机选姓，并使用古风名字生成祖孙三代。"""
    surname = RandomName(seed=seed).get_family_name(include_compound_surname=False)
    family = FamilyNameGenerator(surname, seed=seed)
    names = tuple(
        family.generate_name(gender="male", style=NameStyle.CLASSICAL)
        for _ in RELATIONS
    )
    return surname, tuple(zip(RELATIONS, names))


def generate_foreign_family(seed: Optional[int] = None) -> Tuple[str, FamilyMembers]:
    """使用内置英语地区中文译名库生成不重名的祖孙三代。"""
    family = ForeignFamilyNameGenerator(
        region=ForeignRegion.ENGLISH,
        seed=seed,
    )
    names = tuple(family.generate_name(gender="male") for _ in RELATIONS)
    return family.family_name, tuple(zip(RELATIONS, names))


def _print_family(title: str, surname: str, members: FamilyMembers) -> None:
    print(f"\n{title}（家族姓氏：{surname}）")
    for relation, name in members:
        print(f"  {relation}：{name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="指定随机种子以复现结果；省略时每次随机生成",
    )
    args = parser.parse_args()

    xuanhuan_surname, xuanhuan_members = generate_xuanhuan_family(args.seed)
    foreign_surname, foreign_members = generate_foreign_family(args.seed)

    _print_family("玄幻家族", xuanhuan_surname, xuanhuan_members)
    _print_family("国外家族（中文译名）", foreign_surname, foreign_members)


if __name__ == "__main__":
    main()
