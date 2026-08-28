def test_public_imports() -> None:
    from random_name_type import (  # noqa: PLC0415
        CustomConfig,
        FamilyNameGenerator,
        GenerateOptions,
        Language,
        NameStyle,
        NickStyle,
        RandomName,
        random_name,
    )

    assert isinstance(random_name, RandomName)
    assert CustomConfig()
    assert GenerateOptions()
    assert FamilyNameGenerator("张")
    assert list(NameStyle) and list(NickStyle) and list(Language)
