import sys
import os
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QApplication, QWidget, QLineEdit, QHBoxLayout,
    QVBoxLayout, QPushButton, QFileDialog, QMessageBox
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtGui import QPalette, QColor



HOME_URL = "file:///home/*myuser*/PyCharmProjects/PythonOffice/Dateien/home.html"


class DarkBrowser(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("BrowsePyPro")
        self.resize(1200, 800)

        # --- Web View ---
        self.view = QWebEngineView()
        self.view.setUrl(QUrl(HOME_URL))

        # connect download handler
        profile = self.view.page().profile()
        profile.downloadRequested.connect(self.handle_download)

        profile.downloadRequested.connect(self.handle_download)

        # --- URL Bar ---
        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.load_url)

        # --- Buttons ---
        back_btn = QPushButton("◀")
        back_btn.clicked.connect(self.view.back)

        forward_btn = QPushButton("▶")
        forward_btn.clicked.connect(self.view.forward)

        reload_btn = QPushButton("⟳")
        reload_btn.clicked.connect(self.view.reload)

        home_btn = QPushButton("🏠")
        home_btn.clicked.connect(lambda: self.view.setUrl(QUrl(HOME_URL)))

        # Navigation bar layout
        nav_layout = QHBoxLayout()
        nav_layout.addWidget(back_btn)
        nav_layout.addWidget(forward_btn)
        nav_layout.addWidget(reload_btn)
        nav_layout.addWidget(home_btn)
        nav_layout.addWidget(self.url_bar)

        # Main layout
        layout = QVBoxLayout()
        layout.addLayout(nav_layout)
        layout.addWidget(self.view)
        self.setLayout(layout)

        # Dark Mode
        self.enable_dark_mode()

    # -------------------------------------------------------
    # URL Loader
    # -------------------------------------------------------
    def load_url(self):
        url_text = self.url_bar.text().strip()
        if not url_text.startswith("http"):
            url_text = "https://" + url_text
        self.view.setUrl(QUrl(url_text))

    # -------------------------------------------------------
    # Download Manager
    # -------------------------------------------------------
    def handle_download(self, download_item):
        """open fileChooser dialog & save downloaded file"""

        filename = download_item.suggestedFileName()
        dialog_path, _ = QFileDialog.getSaveFileName(
            self,
            "Download speichern unter",
            filename
        )

        if dialog_path:
            download_item.setPath(dialog_path)
            download_item.accept()

            download_item.finished.connect(
                lambda: QMessageBox.information(
                    self,
                    "Download fertig",
                    f"Datei wurde gespeichert:\n{dialog_path}"
                )
            )
        else:
            download_item.cancel()

    # -------------------------------------------------------
    # Dark Mode
    # -------------------------------------------------------
    def enable_dark_mode(self):
        palette = QPalette()

        palette.setColor(QPalette.Window, QColor(40, 40, 40))
        palette.setColor(QPalette.WindowText, QColor(220, 220, 220))

        palette.setColor(QPalette.Base, QColor(30, 30, 30))
        palette.setColor(QPalette.Text, QColor(240, 240, 240))

        palette.setColor(QPalette.Button, QColor(45, 45, 45))
        palette.setColor(QPalette.ButtonText, QColor(220, 220, 220))

        palette.setColor(QPalette.Highlight, QColor(90, 90, 150))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))

        QApplication.instance().setPalette(palette)


# -------------------------------------------------------
# Main
# -------------------------------------------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    browser = DarkBrowser()
    browser.show()
    sys.exit(app.exec())
