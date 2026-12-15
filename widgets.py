from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QFont, QPainterPath
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout, QProgressBar, QWidget

from theme import PANEL, BORDER, ACCENT, ACCENT2, WARN, PURPLE, TEXT, MUTED


class Card(QFrame):
    def __init__(self, title, accent=ACCENT):
        super().__init__()
        self.setObjectName("Card")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(4)

        self.title = QLabel(title)
        self.title.setObjectName("CardTitle")
        self.value = QLabel("--")
        self.value.setObjectName("CardValue")
        self.sub = QLabel("")
        self.sub.setObjectName("CardSub")
        self.bar = QProgressBar()
        self.bar.setObjectName("CardBar")
        self.bar.setRange(0, 100)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(6)
        self.bar.setStyleSheet(
            f"QProgressBar#CardBar::chunk {{ background: {accent}; border-radius: 3px; }}"
        )

        lay.addWidget(self.title)
        lay.addWidget(self.value)
        lay.addWidget(self.sub)
        lay.addWidget(self.bar)
        self.setMinimumHeight(120)

    def set(self, value, percent=None, subtitle=None):
        self.value.setText(value)
        if subtitle is not None:
            self.sub.setText(subtitle)
        if percent is not None:
            self.bar.setValue(int(max(0, min(100, percent))))


class Ring(QWidget):
    def __init__(self, label, size=130):
        super().__init__()
        self.setFixedSize(size, size)
        self.label = label
        self.value_text = "--"
        self.pct = 0
        self.color = QColor(ACCENT)

    def set(self, text, pct, color=None):
        self.value_text = text
        self.pct = max(0, min(100, pct))
        if color:
            self.color = QColor(color)
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        pad = 12
        rect = QRectF(pad, pad, w - 2 * pad, w - 2 * pad)

        p.setPen(QPen(QColor(BORDER), 8))
        p.drawArc(rect, 0, 360 * 16)

        p.setPen(QPen(self.color, 8))
        p.drawArc(rect, 90 * 16, int(-self.pct * 3.6 * 16))

        p.setPen(QColor(TEXT))
        p.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        p.drawText(rect.adjusted(0, -8, 0, -8), Qt.AlignmentFlag.AlignCenter, self.value_text)

        p.setPen(QColor(MUTED))
        p.setFont(QFont("Segoe UI", 8))
        p.drawText(rect.adjusted(0, 28, 0, 28), Qt.AlignmentFlag.AlignCenter, self.label)


class MultiGraph(QWidget):
    SERIES = [
        ("cpu", ACCENT),
        ("ram", ACCENT2),
        ("gpu", WARN),
        ("disk", PURPLE),
    ]

    def __init__(self, height=300):
        super().__init__()
        self.setMinimumHeight(height)
        self.data = {name: [0] * 60 for name, _ in self.SERIES}

    def push(self, cpu, ram, gpu, disk):
        self.data["cpu"] = list(cpu)
        self.data["ram"] = list(ram)
        self.data["gpu"] = list(gpu)
        self.data["disk"] = list(disk)
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        p.setBrush(QColor(PANEL))
        p.setPen(QPen(QColor(BORDER), 1))
        p.drawRoundedRect(0, 0, w - 1, h - 1, 12, 12)

        p.setPen(QPen(QColor(BORDER), 1, Qt.PenStyle.DashLine))
        for i in range(1, 4):
            y = h * i / 4
            p.drawLine(16, int(y), w - 16, int(y))

        margin = 16
        for name, color in self.SERIES:
            vals = self.data[name]
            path = QPainterPath()
            n = len(vals)
            for i, v in enumerate(vals):
                x = margin + i * (w - 2 * margin) / max(n - 1, 1)
                y = h - margin - (v / 100) * (h - 2 * margin)
                if i == 0:
                    path.moveTo(x, y)
                else:
                    path.lineTo(x, y)
            p.setPen(QPen(QColor(color), 2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)

        p.setFont(QFont("Segoe UI", 8))
        x = 18
        for name, color in self.SERIES:
            p.setBrush(QColor(color))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRect(x, 12, 10, 10)
            p.setPen(QColor(MUTED))
            p.drawText(x + 14, 22, name.upper())
            x += 70