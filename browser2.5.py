import sys
import os
import json
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QApplication, QWidget, QLineEdit, QHBoxLayout, QVBoxLayout,
    QPushButton, QTabWidget, QFileDialog, QMessageBox, QDialog,
    QListWidget, QLabel, QProgressBar, QHBoxLayout
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtGui import QPalette, QColor

HOME_URL = "https://duckduckgo.com"
HISTORY_FILE = "history.json"


# ----------------------
# Verlauf
# ----------------------
def save_history(url):
    try:
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        else:
            history = []
        history.append(url)
        history = history[-100:]  # nur letzte 100 Einträge
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print("Fehler beim Speichern des Verlaufs:", e)


def show_history_dialog(parent):
    dialog = QDialog(parent)
    dialog.setWindowTitle("Verlauf")
    layout = QVBoxLayout()
    list_widget = QListWidget()
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            urls = json.load(f)
        list_widget.addItems(urls[::-1])  # neueste zuerst
    layout.addWidget(list_widget)

    def open_selected():
        item = list_widget.currentItem()
        if item:
            parent.tabs.currentWidget().setUrl(QUrl(item.text()))
            dialog.close()

    open_btn = QPushButton("Öffnen")
    open_btn.clicked.connect(open_selected)
    layout.addWidget(open_btn)
    dialog.setLayout(layout)
    dialog.exec()


# ----------------------
# Download Manager
# ----------------------
class DownloadItemWidget(QWidget):
    def __init__(self, download_item):
        super().__init__()
        self.download_item = download_item
        self.layout = QHBoxLayout()
        self.label = QLabel(download_item.suggestedFileName())
        self.progress = QProgressBar()
        self.progress.setValue(0)
        self.layout.addWidget(self.label)
        self.layout.addWidget(self.progress)
        self.setLayout(self.layout)

        download_item.downloadProgress.connect(self.update_progress)
        download_item.finished.connect(self.finished)

    def update_progress(self, received, total):
        if total > 0:
            self.progress.setValue(int(received / total * 100))

    def finished(self):
        self.progress.setValue(100)
        QMessageBox.information(self, "Download fertig", f"{self.download_item.path()} wurde gespeichert.")


class DarkBrowser(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Python Browser")
        self.resize(1200, 800)

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_urlbar)

        # Navigation Bar
        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)

        back_btn = QPushButton("◀")
        back_btn.clicked.connect(self.go_back)

        forward_btn = QPushButton("▶")
        forward_btn.clicked.connect(self.go_forward)

        reload_btn = QPushButton("⟳")
        reload_btn.clicked.connect(self.reload_page)

        home_btn = QPushButton("🏠")
        home_btn.clicked.connect(self.go_home)

        new_tab_btn = QPushButton("+")
        new_tab_btn.clicked.connect(lambda: self.add_tab(HOME_URL))

        history_btn = QPushButton("📜")
        history_btn.clicked.connect(lambda: show_history_dialog(self))

        nav_layout = QHBoxLayout()
        nav_layout.addWidget(back_btn)
        nav_layout.addWidget(forward_btn)
        nav_layout.addWidget(reload_btn)
        nav_layout.addWidget(home_btn)
        nav_layout.addWidget(new_tab_btn)
        nav_layout.addWidget(history_btn)
        nav_layout.addWidget(self.url_bar)

        layout = QVBoxLayout()
        layout.addLayout(nav_layout)
        layout.addWidget(self.tabs)
        self.setLayout(layout)

        self.enable_dark_mode()
        self.add_tab(HOME_URL)

    # ----------------------
    # Tabs
    # ----------------------
    def add_tab(self, url=HOME_URL):
        browser = QWebEngineView()
        browser.setUrl(QUrl(url))

        # Download Manager
        browser.page().profile().downloadRequested.connect(self.handle_download)

        index = self.tabs.addTab(browser, "Neuer Tab")
        self.tabs.setCurrentIndex(index)

        browser.urlChanged.connect(lambda qurl, b=browser: self.update_tab_title(b))
        return browser

    def close_tab(self, index):
        if self.tabs.count() > 1:
            self.tabs.removeTab(index)

    def update_tab_title(self, browser):
        index = self.tabs.indexOf(browser)
        if index != -1:
            title = browser.title() or "Neuer Tab"
            self.tabs.setTabText(index, title)
            if browser == self.tabs.currentWidget():
                self.url_bar.setText(browser.url().toString())
                save_history(browser.url().toString())

    def update_urlbar(self, index):
        browser = self.tabs.currentWidget()
        if browser:
            self.url_bar.setText(browser.url().toString())

    # ----------------------
    # Navigation & Suche
    # ----------------------
    def navigate_to_url(self):
        text = self.url_bar.text().strip()
        if text:
            if "." in text:  # einfache URL-Erkennung
                if not text.startswith("http"):
                    text = "https://" + text
                self.tabs.currentWidget().setUrl(QUrl(text))
            else:
                search_url = "https://duckduckgo.com/?q=" + text.replace(" ", "+")
                self.tabs.currentWidget().setUrl(QUrl(search_url))

    def go_back(self):
        self.tabs.currentWidget().back()

    def go_forward(self):
        self.tabs.currentWidget().forward()

    def reload_page(self):
        self.tabs.currentWidget().reload()

    def go_home(self):
        self.tabs.currentWidget().setUrl(QUrl(HOME_URL))

    # ----------------------
    # Download Manager
    # ----------------------
    def handle_download(self, download_item):
        filename = download_item.suggestedFileName()
        dialog_path, _ = QFileDialog.getSaveFileName(self, "Download speichern unter", filename)
        if dialog_path:
            download_item.setPath(dialog_path)
            download_item.accept()
            DownloadItemWidget(download_item)  # Fortschrittsanzeige wird automatisch angezeigt
        else:
            download_item.cancel()

    # ----------------------
    # Dark Mode
    # ----------------------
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


if __name__ == "__main__":
    app = QApplication(sys.argv)
    browser = DarkBrowser()
    browser.show()
    sys.exit(app.exec())
