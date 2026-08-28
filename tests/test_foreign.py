import re

import pytest

from random_name_type import (
    ForeignFamilyNameGenerator,
    ForeignNameGenerator,
    ForeignRegion,
    NamePoolExhaustedError,
)
from random_name_type.data.foreign_zh import FOREIGN_TRANSLATED_NAME_DATA


CONCRETE_REGIONS = tuple(
    region for region in ForeignRegion if region is not ForeignRegion.MIXED
)


@pytest.mark.parametrize("region", CONCRETE_REGIONS)
def test_foreign_data_quality_and_size(region: ForeignRegion) -> None:
    data = FOREIGN_TRANSLATED_NAME_DATA[region]

    assert set(data) == {"family", "male", "female"}
    for values in data.values():
        assert len(values) >= 100
        assert len(values) == len(set(values))
        assert all(value and value == value.strip() for value in values)
        assert all("·" not in value for value in values)
        assert all(re.search(r"[A-Za-z]", value) is None for value in values)


@pytest.mark.parametrize("region", list(ForeignRegion))
@pytest.mark.parametrize("gender", ["male", "female", "mixed"])
def test_foreign_generator_all_regions_and_genders(
    region: ForeignRegion, gender: str
) -> None:
    generator = ForeignNameGenerator(region, seed=15)

    names = generator.generate_names(8, gender)
    assert len(names) == 8
    assert all(name.count("·") == 1 for name in names)

    for name in names:
        given_name, family_name = name.split("·")
        matching_regions = CONCRETE_REGIONS if region is ForeignRegion.MIXED else (region,)
        assert any(
            family_name in FOREIGN_TRANSLATED_NAME_DATA[item]["family"]
            and given_name
            in (
                FOREIGN_TRANSLATED_NAME_DATA[item]["male"]
                + FOREIGN_TRANSLATED_NAME_DATA[item]["female"]
            )
            for item in matching_regions
        )


def test_foreign_seed_reproducibility_and_instance_isolation() -> None:
    first = ForeignNameGenerator(ForeignRegion.MIXED, seed=2026)
    second = ForeignNameGenerator(ForeignRegion.MIXED, seed=2026)
    unrelated = ForeignNameGenerator(ForeignRegion.ENGLISH, seed=9)

    unrelated.generate_names(20)
    assert first.generate_names(30) == second.generate_names(30)


def test_foreign_family_random_and_fixed_surname() -> None:
    random_family = ForeignFamilyNameGenerator(ForeignRegion.FRENCH, seed=7)
    generated = [random_family.generate_name("male") for _ in range(20)]

    assert random_family.region is ForeignRegion.FRENCH
    assert random_family.family_name in FOREIGN_TRANSLATED_NAME_DATA[ForeignRegion.FRENCH]["family"]
    assert all(name.endswith(f"·{random_family.family_name}") for name in generated)
    assert len(generated) == len(set(generated))
    assert random_family.generated_names == tuple(generated)

    fixed = ForeignFamilyNameGenerator("russian", "罗曼诺夫", seed=8)
    assert fixed.generate_name("female").endswith("·罗曼诺夫")


def test_mixed_family_locks_one_concrete_region() -> None:
    family = ForeignFamilyNameGenerator(ForeignRegion.MIXED, seed=5)
    assert family.region in CONCRETE_REGIONS
    assert family.family_name in FOREIGN_TRANSLATED_NAME_DATA[family.region]["family"]

    for _ in range(15):
        given_name, family_name = family.generate_name().split("·")
        assert family_name == family.family_name
        assert given_name in (
            FOREIGN_TRANSLATED_NAME_DATA[family.region]["male"]
            + FOREIGN_TRANSLATED_NAME_DATA[family.region]["female"]
        )


def test_foreign_family_exhaustion_and_reset() -> None:
    family = ForeignFamilyNameGenerator("english", "史密斯", seed=1)
    candidate_count = len(FOREIGN_TRANSLATED_NAME_DATA[ForeignRegion.ENGLISH]["male"])

    generated = [family.generate_name("male") for _ in range(candidate_count)]
    assert len(generated) == len(set(generated))
    with pytest.raises(NamePoolExhaustedError):
        family.generate_name("male")

    family.reset_history()
    assert family.generated_names == ()
    assert family.generate_name("male").endswith("·史密斯")


def test_foreign_camel_case_aliases() -> None:
    generator = ForeignNameGenerator("italian", seed=3)
    assert generator.getName("male").count("·") == 1
    assert generator.getMaleName().count("·") == 1
    assert generator.getFemaleName().count("·") == 1
    assert len(generator.generateNames(2)) == 2
    assert "mixed" in generator.getAvailableRegions()

    family = ForeignFamilyNameGenerator("german", "施密特", seed=3)
    name = family.generateName("female")
    assert family.getFamilyName() == "施密特"
    assert family.generatedNames == (name,)
    family.resetHistory()
    assert family.generatedNames == ()


@pytest.mark.parametrize("region", ["unknown", "", 1, None])
def test_invalid_foreign_region(region) -> None:
    with pytest.raises(ValueError):
        ForeignNameGenerator(region)


@pytest.mark.parametrize("gender", ["", "other", None])
def test_invalid_foreign_gender(gender) -> None:
    with pytest.raises(ValueError):
        ForeignNameGenerator().get_name(gender)


@pytest.mark.parametrize("count", [-1, 1.5, True])
def test_invalid_foreign_count(count) -> None:
    with pytest.raises((TypeError, ValueError)):
        ForeignNameGenerator().generate_names(count)


@pytest.mark.parametrize(
    "family_name, error",
    [("", ValueError), ("   ", ValueError), ("史密斯·", ValueError), ("Smith", ValueError), (1, TypeError)],
)
def test_invalid_foreign_family_name(family_name, error) -> None:
    with pytest.raises(error):
        ForeignFamilyNameGenerator("english", family_name)
