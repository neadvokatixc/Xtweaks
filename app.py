import sys
import os
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QFrame, QLabel, QPushButton, QButtonGroup, QStackedWidget,
)

from theme import QSS
from monitor import Monitor
from pages import (
    Dashboard, CpuPage, GpuPage, RamPage,
    ProcessesPage, FpsPage, PerformancePage,
)
import autostart


APP_NAME = "XTweaksEssential"
ORG_NAME = "XTweaks"


class NavItem(QPushButton):
    def __init__(self, text):
        super().__init__(f"  {text}")
        self.setObjectName("NavItem")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("X Tweaks Essential")
        self.resize(1280, 800)

        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(240)
        sl = QVBoxLayout(sidebar)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.setSpacing(0)

        title = QLabel("X Tweaks Essential")
        title.setObjectName("SidebarTitle")
        sl.addWidget(title)

        self.pages = QStackedWidget()
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_buttons = []

        def add_section(name):
            l = QLabel(name)
            l.setObjectName("SectionTitle")
            sl.addWidget(l)

        def add_item(label, page_widget, key):
            b = NavItem(label)
            self.nav_group.addButton(b)
            b.clicked.connect(lambda _, k=key: self.show_page(k))
            sl.addWidget(b)
            self.pages.addWidget(page_widget)
            self.nav_buttons.append((key, b))

        add_section("MAIN")
        add_item("Dashboard", Dashboard(), "dashboard")

        add_section("TWEAKS")
        add_item("CPU", CpuPage(), "cpu")
        add_item("GPU", GpuPage(), "gpu")
        add_item("RAM", RamPage(), "ram")

        add_section("TOOLS")
        add_item("Processes", ProcessesPage(), "proc")
        add_item("FPS Monitor", FpsPage(), "fps")
        add_item("Performance", PerformancePage(), "perf")

        add_section("SYSTEM")
        self.autostart_btn = NavItem("Автозапуск при входе")
        self.autostart_btn.setChecked(autostart.is_enabled())
        self.autostart_btn.clicked.connect(self._toggle_autostart)
        sl.addWidget(self.autostart_btn)

        sl.addStretch(1)
        footer = QLabel("Version 1.0.0\nXTweaks")
        footer.setObjectName("Footer")
        sl.addWidget(footer)

        layout.addWidget(sidebar)
        layout.addWidget(self.pages, 1)

        self.monitor = Monitor(history=60)
        self.page_map = {
            self.nav_buttons[i][0]: self.pages.widget(i)
            for i in range(len(self.nav_buttons))
        }
        self.current_key = None

        self.show_page("dashboard")
        self.nav_buttons[0][1].setChecked(True)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(1000)
        self.tick()

    def _toggle_autostart(self):
        autostart.toggle()
        self.autostart_btn.setChecked(autostart.is_enabled())

    def show_page(self, key):
        self.current_key = key
        self.pages.setCurrentWidget(self.page_map[key])
        for k, b in self.nav_buttons:
            b.setChecked(k == key)

    def tick(self):
        data = self.monitor.sample()
        data["_monitor"] = self.monitor
        if self.current_key:
            self.page_map[self.current_key].refresh(data)
        self.page_map["perf"].refresh(data)


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(QSS)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORG_NAME)

    icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()