import pytest

from random_name_type import (
    CustomConfig,
    GenerateOptions,
    Language,
    NameStyle,
    NickStyle,
    RandomName,
)


def test_same_seed_produces_same_sequence() -> None:
    first = RandomName(seed=2026)
    second = RandomName(seed=2026)

    assert [first.get_name() for _ in range(20)] == [second.get_name() for _ in range(20)]
    assert first.generate_nick_names(10, NickStyle.COOL, Language.ENGLISH) == second.generate_nick_names(
        10, NickStyle.COOL, Language.ENGLISH
    )


@pytest.mark.parametrize("language", list(Language))
@pytest.mark.parametrize("style", list(NickStyle))
def test_all_nickname_languages_and_styles(language: Language, style: NickStyle) -> None:
    generator = RandomName(seed=4)
    nickname = generator.get_nick_name(style, language)

    assert isinstance(nickname, str)
    assert nickname


@pytest.mark.parametrize("style", list(NameStyle))
@pytest.mark.parametrize("gender", ["male", "female"])
def test_all_name_styles_and_genders(style: NameStyle, gender: str) -> None:
    generator = RandomName(seed=8)
    names = generator.generate_names(
        5,
        GenerateOptions(gender=gender, include_compound_surname=False, style=style),
    )

    assert len(names) == 5
    assert all(len(name) >= 3 for name in names)


def test_custom_data_can_replace_defaults_with_camel_case_mapping() -> None:
    generator = RandomName(
        {
            "customFamilyNames": ["欧阳"],
            "customGivenNames": ["星辰"],
            "customNickHeaders": ["超级"],
            "customNickFoots": ["高手"],
            "mixWithDefault": False,
        },
        seed=1,
    )

    assert generator.get_name() == "欧阳星辰"
    assert generator.get_nick_name() == "超级高手"
    with pytest.raises(ValueError, match="没有可用姓氏"):
        generator.get_family_name(False)


def test_explicit_style_and_language_override_config_defaults() -> None:
    generator = RandomName(
        CustomConfig(name_style=NameStyle.CLASSICAL, nick_style=NickStyle.CUTE, language=Language.ENGLISH),
        seed=7,
    )

    assert generator.get_nick_name().isascii()
    assert not generator.get_nick_name(NickStyle.FUNNY, Language.CHINESE).isascii()
    assert generator.get_name(False, NameStyle.MODERN)


def test_add_and_reset_custom_data_without_resetting_random_state() -> None:
    generator = RandomName(seed=3)
    generator.add_custom_data({"custom_family_names": ["张"], "mix_with_default": False})
    assert generator.get_family_name() == "张"
    assert generator.get_config().custom_family_names == ("张",)

    generator.reset_to_default()
    assert generator.get_config() == CustomConfig()
    assert len(generator.family_name_items_all) > 1


def test_batch_keywords_override_options() -> None:
    generator = RandomName(seed=11)
    names = generator.generate_names(
        4,
        {"gender": "female", "sur": True, "style": "classical", "language": "en"},
        gender="male",
        include_compound_surname=False,
        style=NameStyle.MODERN,
    )

    assert len(names) == 4
    assert all(name[0] in generator.family_name_items_single for name in names)


def test_camel_case_compatibility_api() -> None:
    generator = RandomName(seed=9)

    assert generator.getName(False)
    assert generator.getNickName(NickStyle.CUTE, Language.JAPANESE)
    assert len(generator.generateNames(2, {"gender": "male", "sur": False})) == 2
    assert len(generator.generateNickNames(2, NickStyle.FRESH, Language.KOREAN)) == 2
    assert generator.getAvailableOptions()["languages"] == ["zh", "en", "ja", "ko"]
    assert generator.nickHeader == generator.nick_headers


@pytest.mark.parametrize("count", [-1, -10])
def test_negative_counts_are_rejected(count: int) -> None:
    with pytest.raises(ValueError, match="不能小于"):
        RandomName().generate_names(count)


def test_invalid_configuration_and_arguments_are_rejected() -> None:
    with pytest.raises(ValueError, match="空列表"):
        RandomName({"custom_given_names": []})
    with pytest.raises(ValueError, match="gender"):
        RandomName().generate_names(1, gender="unknown")
    with pytest.raises(ValueError, match="style"):
        RandomName().get_name(style="unknown")
    with pytest.raises(TypeError, match="count"):
        RandomName().generate_nick_names(True)
