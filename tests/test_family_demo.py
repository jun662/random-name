from examples.family_demo import generate_foreign_family, generate_xuanhuan_family


def test_xuanhuan_family_has_one_surname_and_unique_names():
    surname, members = generate_xuanhuan_family(seed=42)
    names = [name for _, name in members]

    assert len(names) == 3
    assert len(set(names)) == 3
    assert all(name.startswith(surname) for name in names)


def test_foreign_family_has_one_surname_and_unique_names():
    surname, members = generate_foreign_family(seed=42)
    names = [name for _, name in members]

    assert len(names) == 3
    assert len(set(names)) == 3
    assert all(name.endswith(f"·{surname}") for name in names)
