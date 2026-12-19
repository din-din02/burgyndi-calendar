from pathlib import Path
import sys
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer
from PyQt6.QtWidgets import (QApplication, QFileDialog, QHBoxLayout, QLabel, QListWidget, QPushButton, QSlider, QVBoxLayout, QWidget)

STYLESHEET = """
/* Общий фон окон — глубокий тёмный бургунди */
QWidget {
    background-color: #1F0D12;
    color: #F4E6E8;
    font-family: "Segoe UI", "Roboto", sans-serif;
    font-size: 13px;
}

/* Текстовые метки */
QLabel {
    color: #D4B2B8;
    font-weight: 500;
}

/* Кнопки — насыщенный винный с мягкой обводкой */
QPushButton {
    background-color: #36151E;
    color: #F4E6E8;
    border: 1px solid #5C2433;
    border-radius: 6px;
    padding: 6px 14px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #4D1E2B;
    border-color: #B84A62;
}

QPushButton:pressed {
    background-color: #802036;
    color: #FFFFFF;
}

/* Слайдеры (перемотка и громкость) */
QSlider::groove:horizontal {
    border: none;
    height: 6px;
    background: #36151E;
    border-radius: 3px;
}

QSlider::sub-page:horizontal {
    background: #9E2A43;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #F4E6E8;
    border: 2px solid #9E2A43;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 8px;
}

QSlider::handle:horizontal:hover {
    background: #D65A72;
    border-color: #F4E6E8;
}

/* Список треков в плейлисте */
QListWidget {
    background-color: #14070A;
    border: 1px solid #3D1721;
    border-radius: 8px;
    padding: 4px;
    outline: none;
}

QListWidget::item {
    padding: 8px 10px;
    border-radius: 4px;
    color: #E6CED2;
}

QListWidget::item:hover {
    background-color: #2B1017;
}

QListWidget::item:selected {
    background-color: #802036;
    color: #FFFFFF;
    font-weight: bold;
}

/* Полоса прокрутки в списке */
QScrollBar:vertical {
    background: #14070A;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background: #4D1E2B;
    border-radius: 4px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background: #802036;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""


def fmt(ms: int) -> str:
    s = ms // 1000
    return f"{s // 60:02d}:{s % 60:02d}"

class AudioDemo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Минимальный аудиоплеер")
        self.resize(420, 180)

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.audio.setVolume(0.7)
        self.second_window = None

        root = QVBoxLayout(self)
        self.info = QLabel("Откройте аудиофайл")
        root.addWidget(self.info)

        row = QHBoxLayout()
        open_btn = QPushButton("Открыть…")
        self.play_btn = QPushButton("▶")
        stop_btn = QPushButton("⏹")
        playlist_btn = QPushButton("Плейлист")
        row.addWidget(open_btn)
        row.addWidget(self.play_btn)
        row.addWidget(stop_btn)
        row.addWidget(playlist_btn)
        root.addLayout(row)

        self.seek = QSlider(Qt.Orientation.Horizontal)
        root.addWidget(self.seek)

        vol_row = QHBoxLayout()
        vol_row.addWidget(QLabel("Громкость"))
        vol = QSlider(Qt.Orientation.Horizontal)
        vol.setRange(0, 100)
        vol.setValue(70)
        vol_row.addWidget(vol)
        root.addLayout(vol_row)

        playlist_btn.clicked.connect(self.open_playlist)
        open_btn.clicked.connect(self.open_file)
        self.play_btn.clicked.connect(self.toggle)
        stop_btn.clicked.connect(self.player.stop)
        vol.valueChanged.connect(lambda v: self.audio.setVolume(v / 100))

        self.player.positionChanged.connect(self.on_position)
        self.player.durationChanged.connect(
            lambda d: self.seek.setRange(0, max(0, d))
        )
        self.player.playbackStateChanged.connect(self.on_state_changed)
        self.player.mediaStatusChanged.connect(self.on_media_status)
        self.seek.sliderMoved.connect(self.player.setPosition)

    def play_url(self, url: QUrl, title: str):
        self.player.setSource(url)
        self.player.play()
        self.setWindowTitle(f"{title}")

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Аудио", "", "Аудио (*.mp3 *.wav *.ogg *.flac *.m4a);;Все файлы (*)"
        )
        if path:
            self.play_url(QUrl.fromLocalFile(path), Path(path).name)

    def toggle(self):
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        else:
            self.player.play()

    def on_state_changed(self, state):
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.play_btn.setText("⏸")
        else:
            self.play_btn.setText("▶")

    def on_media_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia and self.second_window:
            self.second_window.next()

    def open_playlist(self):
        if self.second_window is None:
            self.second_window = PlaylistDemo(self)
        self.second_window.show()
        self.second_window.raise_()

    def on_position(self, pos):
        self.seek.blockSignals(True)
        self.seek.setValue(pos)
        self.seek.blockSignals(False)
        self.info.setText(f"{fmt(pos)} / {fmt(self.player.duration())}")


class PlaylistDemo(QWidget):
    def __init__(self, main_player: AudioDemo):
        super().__init__()
        self.main_player = main_player
        self.setWindowTitle("Плейлист")
        self.resize(460, 380)
        self.tracks: list[QUrl] = []
        self.index = -1

        root = QVBoxLayout(self)
        self.info = QLabel("Добавьте файлы")
        root.addWidget(self.info)

        self.list = QListWidget()
        root.addWidget(self.list, 1)

        row = QHBoxLayout()
        add_btn = QPushButton("Добавить…")
        prev_btn = QPushButton("⏮")
        next_btn = QPushButton("⏭")
        row.addWidget(add_btn)
        row.addWidget(prev_btn)
        row.addWidget(next_btn)
        root.addLayout(row)

        add_btn.clicked.connect(self.add_files)
        prev_btn.clicked.connect(self.prev)
        next_btn.clicked.connect(self.next)
        self.list.itemDoubleClicked.connect(
            lambda item: self.play_index(self.list.row(item))
        )

    def add_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Аудио", "", "Аудио (*.mp3 *.wav *.ogg *.flac *.m4a);;Все файлы (*)"
        )
        for p in paths:
            self.tracks.append(QUrl.fromLocalFile(p))
            self.list.addItem(Path(p).name)
        if self.index < 0 and self.tracks:
            self.play_index(0)

    def play_index(self, i: int):
        if not self.tracks:
            return
        self.index = i % len(self.tracks)
        title = self.list.item(self.index).text()
        self.list.setCurrentRow(self.index)
        self.info.setText(f"Играет: {title}")
        self.main_player.play_url(self.tracks[self.index], title)

    def next(self):
        self.play_index(self.index + 1)

    def prev(self):
        self.play_index(self.index - 1)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    w = AudioDemo()
    w.show()
    sys.exit(app.exec())
