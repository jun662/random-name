import pytest

from random_name_type import (
    CustomConfig,
    FamilyNameGenerator,
    NamePoolExhaustedError,
    NameStyle,
)


@pytest.mark.parametrize("family_name", ["张", "欧阳"])
def test_family_generator_always_uses_fixed_surname(family_name: str) -> None:
    family = FamilyNameGenerator(family_name, seed=12)
    generated = [family.generate_name() for _ in range(30)]

    assert all(name.startswith(family_name) for name in generated)
    assert len(generated) == len(set(generated))
    assert family.generated_names == tuple(generated)


@pytest.mark.parametrize("gender", ["male", "female", "mixed"])
@pytest.mark.parametrize("style", list(NameStyle))
def test_family_supports_gender_and_style(gender: str, style: NameStyle) -> None:
    family = FamilyNameGenerator("张", seed=5)

    assert family.generate_name(gender=gender, style=style).startswith("张")


def test_generation_character_position() -> None:
    first = FamilyNameGenerator("张", seed=2).generate_name(
        gender="male", generation_character="建", generation_position="first"
    )
    last = FamilyNameGenerator("欧阳", seed=2).generate_name(
        gender="female", generation_character="淑", generation_position="last"
    )

    assert first[1] == "建"
    assert last[-1] == "淑"


def test_custom_family_names_do_not_override_fixed_family_name() -> None:
    family = FamilyNameGenerator(
        "张",
        CustomConfig(
            custom_family_names=["李"],
            custom_given_names=["星辰", "月影"],
            mix_with_default=False,
        ),
        seed=1,
    )

    assert {family.generate_name(), family.generate_name()} == {"张星辰", "张月影"}


def test_exhaustion_and_history_reset() -> None:
    family = FamilyNameGenerator(
        "张",
        CustomConfig(custom_given_names=["明"], mix_with_default=False),
        seed=1,
    )

    assert family.generate_name() == "张明"
    with pytest.raises(NamePoolExhaustedError):
        family.generate_name()

    family.reset_history()
    assert family.generated_names == ()
    assert family.generate_name() == "张明"


def test_family_camel_case_compatibility() -> None:
    family = FamilyNameGenerator("张", seed=4)
    name = family.generateName(
        gender="male", generationCharacter="建", generationPosition="first"
    )

    assert name.startswith("张建")
    assert family.generatedNames == (name,)
    family.resetHistory()
    assert family.generatedNames == ()


@pytest.mark.parametrize("family_name", ["", "   "])
def test_invalid_family_name(family_name: str) -> None:
    with pytest.raises(ValueError, match="不能为空"):
        FamilyNameGenerator(family_name)


def test_invalid_generation_arguments() -> None:
    family = FamilyNameGenerator("张")
    with pytest.raises(ValueError, match="恰好"):
        family.generate_name(generation_character="建设")
    with pytest.raises(ValueError, match="generation_position"):
        family.generate_name(generation_position="middle")
