import json
import os
import shutil
import tempfile
from pathlib import Path

from PyQt6.QtCore import QStandardPaths

from app.utils import resource_path


def get_default_data_path() -> Path:
    app_data_dir = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.AppDataLocation
    )
    if not app_data_dir:
        app_data_dir = str(Path.home() / ".vp-formatter")
    return Path(app_data_dir) / "games.json"


class GameLibrary:
    """Loads, stores, and saves the user's series, games, and consoles as JSON."""

    def __init__(self, data_file: str | Path | None = None):
        self.data_file = Path(data_file) if data_file is not None else get_default_data_path()
        self._ensure_data_file()
        self._data = self._load()

    def _ensure_data_file(self):
        if self.data_file.exists():
            return

        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        seed_file = Path(resource_path("data/games.json"))
        if seed_file.exists():
            shutil.copy2(seed_file, self.data_file)
        else:
            self._data = {"series": [], "standalone_games": [], "consoles": []}
            self.save()

    def _load(self) -> dict:
        with open(self.data_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def save(self):
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                "w",
                encoding="utf-8",
                dir=self.data_file.parent,
                delete=False,
                suffix=".tmp",
            ) as tmp:
                tmp_path = tmp.name
                json.dump(self._data, tmp, indent=4, ensure_ascii=False)
            os.replace(tmp_path, self.data_file)
        except Exception:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)
            raise

    # series functions

    def get_series_names(self) -> list[str]:
        return [s["name"] for s in self._data["series"]]

    def get_games_for_series(self, series_name: str) -> list[str]:
        for s in self._data["series"]:
            if s["name"] == series_name:
                return s["games"]
        return []

    def add_series(self, series_name: str):
        series_name = series_name.strip()
        if not series_name:
            return
        if series_name not in self.get_series_names():
            self._data["series"].append({"name": series_name, "games": []})
            self.save()

    def add_game_to_series(self, series_name: str, game_title: str):
        series_name = series_name.strip()
        game_title = game_title.strip()
        if not series_name or not game_title:
            return
        for s in self._data["series"]:
            if s["name"] == series_name:
                if game_title not in s["games"]:
                    s["games"].append(game_title)
                    self.save()
                return

    # game functions

    def get_standalone_games(self) -> list[str]:
        return self._data["standalone_games"]

    def add_standalone_game(self, game_title: str):
        game_title = game_title.strip()
        if not game_title:
            return
        if game_title not in self._data["standalone_games"]:
            self._data["standalone_games"].append(game_title)
            self.save()

    # console functions

    def get_consoles(self) -> list[str]:
        return self._data["consoles"]

    def add_console(self, console_name: str):
        console_name = console_name.strip()
        if not console_name:
            return
        if console_name not in self._data["consoles"]:
            self._data["consoles"].append(console_name)
            self.save()
