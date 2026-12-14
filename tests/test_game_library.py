from app.models.game_library import GameLibrary


def test_first_run_seeding(tmp_path):
    """Creates the data file from bundled seed data when it does not exist yet."""
    data_file = tmp_path / "nested" / "games.json"
    assert not data_file.exists()

    lib = GameLibrary(data_file)

    assert data_file.exists()
    assert "The Legend of Zelda" in lib.get_series_names()
    assert "PC" in lib.get_consoles()


def test_add_save_and_reload(tmp_path):
    """Added series, games, and consoles persist across reloads."""
    data_file = tmp_path / "games.json"
    lib = GameLibrary(data_file)

    lib.add_series("Metroid")
    lib.add_game_to_series("Metroid", "Super Metroid")
    lib.add_standalone_game("Outer Wilds")
    lib.add_console("Steam Deck")

    reloaded = GameLibrary(data_file)
    assert "Metroid" in reloaded.get_series_names()
    assert "Super Metroid" in reloaded.get_games_for_series("Metroid")
    assert "Outer Wilds" in reloaded.get_standalone_games()
    assert "Steam Deck" in reloaded.get_consoles()


def test_duplicates_rejected(tmp_path):
    """Adding an existing item does not create a duplicate entry."""
    data_file = tmp_path / "games.json"
    lib = GameLibrary(data_file)

    lib.add_series("Metroid")
    lib.add_series("Metroid")
    assert lib.get_series_names().count("Metroid") == 1

    lib.add_game_to_series("Metroid", "Metroid Prime")
    lib.add_game_to_series("Metroid", "Metroid Prime")
    assert lib.get_games_for_series("Metroid").count("Metroid Prime") == 1

    lib.add_standalone_game("Outer Wilds")
    lib.add_standalone_game("Outer Wilds")
    assert lib.get_standalone_games().count("Outer Wilds") == 1

    lib.add_console("Steam Deck")
    lib.add_console("Steam Deck")
    assert lib.get_consoles().count("Steam Deck") == 1
