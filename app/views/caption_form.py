import re

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
)
from PyQt6.QtCore import pyqtSignal

from app.models.game_library import GameLibrary


class CaptionForm(QWidget):
    """Form with Series, Game, Console, and Decade inputs to generate hashtag captions."""

    caption_generated = pyqtSignal(str)

    def __init__(self, library: GameLibrary):
        super().__init__()
        self.library = library
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # series
        layout.addWidget(QLabel("Series"))
        self.series_combo = QComboBox()
        self.series_combo.setEditable(True)
        self.series_combo.addItem("")
        self.series_combo.addItems(self.library.get_series_names())
        self.series_combo.currentIndexChanged.connect(self._on_series_changed)
        layout.addWidget(self.series_combo)

        # game
        layout.addWidget(QLabel("Game"))
        self.game_combo = QComboBox()
        self.game_combo.setEditable(True)
        self._populate_games()
        layout.addWidget(self.game_combo)

        # console
        layout.addWidget(QLabel("Console"))
        self.console_combo = QComboBox()
        self.console_combo.setEditable(True)
        self.console_combo.addItems(self.library.get_consoles())
        layout.addWidget(self.console_combo)

        # decade
        layout.addWidget(QLabel("Decade"))
        self.decade_combo = QComboBox()
        self.decade_combo.setEditable(True)
        self.decade_combo.addItems(self._generate_decades())
        layout.addWidget(self.decade_combo)

        # generate button
        layout.addSpacing(8)
        self.generate_btn = QPushButton("Generate")
        self.generate_btn.clicked.connect(self._on_generate)
        layout.addWidget(self.generate_btn)

        layout.addStretch()

    # slots

    def _on_series_changed(self, _index: int):
        self._populate_games(self.series_combo.currentText().strip())

    def _on_generate(self):
        series_raw = self.series_combo.currentText().strip()
        game_raw = self.game_combo.currentText().strip()
        console_raw = self.console_combo.currentText().strip()
        decade_raw = self.decade_combo.currentText().strip()

        if not game_raw or not console_raw or not decade_raw:
            self.caption_generated.emit("Please fill in Game, Console, and Decade.")
            return

        if series_raw:
            self.library.add_series(series_raw)
            self.library.add_game_to_series(series_raw, game_raw)
        else:
            self.library.add_standalone_game(game_raw)
        self.library.add_console(console_raw)

        self._refresh_combos(series_raw, game_raw, console_raw)

        series_tag = self._to_hashtag(series_raw)
        game_tag = self._to_hashtag(game_raw)
        console_tag = self._to_hashtag(console_raw)
        decade_tag = self._to_hashtag(decade_raw)

        lines = []
        if series_tag:
            lines.append(f"#{series_tag} #{game_tag}")
        else:
            lines.append(f"#{game_tag}")
        lines.append(f"#{console_tag}")
        lines.append(f"#{decade_tag}")
        lines.append("#virtualphotography")

        self.caption_generated.emit("\n".join(lines))

    # helpers

    def _to_hashtag(self, text: str) -> str:
        return re.sub(r"[\W_]+", "", text.lower())

    def _refresh_combos(self, series_raw: str, game_raw: str, console_raw: str):
        self.series_combo.blockSignals(True)
        self.series_combo.clear()
        self.series_combo.addItem("")
        self.series_combo.addItems(self.library.get_series_names())
        self.series_combo.setCurrentText(series_raw)
        self.series_combo.blockSignals(False)

        self._populate_games(series_raw)
        self.game_combo.setCurrentText(game_raw)

        self.console_combo.clear()
        self.console_combo.addItems(self.library.get_consoles())
        self.console_combo.setCurrentText(console_raw)

    def _populate_games(self, series_name: str = ""):
        self.game_combo.clear()
        if series_name:
            games = self.library.get_games_for_series(series_name)
        else:
            games = self.library.get_standalone_games()
        self.game_combo.addItems(games)

    def _generate_decades(self) -> list[str]:
        return ["1980s", "1990s", "2000s", "2010s", "2020s"]
