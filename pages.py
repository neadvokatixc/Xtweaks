import platform
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView,
)

from theme import PANEL, BORDER, TEXT, MUTED, ACCENT, ACCENT2, WARN, DANGER, PURPLE
from widgets import Card, Ring, MultiGraph
import sensors
import fps_source


class Page(QWidget):
    def __init__(self, title, subtitle=""):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)
        t = QLabel(title)
        t.setObjectName("PageTitle")
        lay.addWidget(t)
        if subtitle:
            s = QLabel(subtitle)
            s.setObjectName("PageSubtitle")
            lay.addWidget(s)
        self.body = QVBoxLayout()
        self.body.setSpacing(12)
        lay.addLayout(self.body, 1)

    def refresh(self, data):
        pass


class Dashboard(Page):
    def __init__(self):
        super().__init__("Dashboard", "System overview and live monitoring")

        row = QHBoxLayout()
        self.c_cpu = Card("CPU Usage", ACCENT)
        self.c_mem = Card("Memory", DANGER)
        self.c_gpu = Card("GPU Usage", ACCENT2)
        self.c_dsk = Card("Disk Usage", PURPLE)
        for c in (self.c_cpu, self.c_mem, self.c_gpu, self.c_dsk):
            row.addWidget(c)
        self.body.addLayout(row)

        mid = QHBoxLayout()

        info = QFrame()
        info.setObjectName("Panel")
        il = QVBoxLayout(info)
        il.setContentsMargins(16, 14, 16, 14)
        il.setSpacing(8)
        hdr = QLabel("SYSTEM INFORMATION")
        hdr.setObjectName("PanelHeader")
        il.addWidget(hdr)
        self.info_rows = {}
        for key in ("CPU", "Cores", "Total RAM", "Platform", "Hostname", "Uptime"):
            rowf = QHBoxLayout()
            k = QLabel(key)
            k.setObjectName("InfoKey")
            v = QLabel("--")
            v.setObjectName("InfoValue")
            rowf.addWidget(k)
            rowf.addStretch(1)
            rowf.addWidget(v)
            il.addLayout(rowf)
            self.info_rows[key] = v
        il.addStretch(1)
        mid.addWidget(info, 1)

        tp = QFrame()
        tp.setObjectName("Panel")
        tl = QVBoxLayout(tp)
        tl.setContentsMargins(16, 14, 16, 14)
        tl.setSpacing(8)
        h2 = QLabel("TEMPERATURES")
        h2.setObjectName("PanelHeader")
        tl.addWidget(h2)
        rings = QHBoxLayout()
        self.r_cpu = Ring("CPU")
        self.r_gpu = Ring("GPU")
        rings.addStretch(1)
        rings.addWidget(self.r_cpu)
        rings.addWidget(self.r_gpu)
        rings.addStretch(1)
        tl.addLayout(rings)
        tl.addStretch(1)
        mid.addWidget(tp, 1)

        self.body.addLayout(mid, 1)

    def refresh(self, d):
        self.c_cpu.set(f"{d['cpu']:.0f}%", percent=d["cpu"])
        self.c_mem.set(f"{d['ram_percent']:.0f}%", percent=d["ram_percent"])
        g = d["gpu"]
        gu = g["util"] if g["util"] is not None else 0
        self.c_gpu.set(f"{gu:.0f}%" if g["util"] is not None else "н/д", percent=gu)
        self.c_dsk.set(f"{d['disk_percent']:.0f}%", percent=d["disk_percent"])

        self.info_rows["CPU"].setText((sensors.cpu_name() or "CPU")[:40])
        freq = sensors.cpu_frequency() or 0
        self.info_rows["Cores"].setText(f"{sensors.cpu_cores()[0]} Cores @ {freq} MHz")
        self.info_rows["Total RAM"].setText(f"{d['ram_total_mb'] / 1024:.2f} GB")
        self.info_rows["Platform"].setText(f"{platform.system()} {platform.release()}")
        self.info_rows["Hostname"].setText(platform.node())
        up = d["uptime"]
        h, m = up // 3600, (up % 3600) // 60
        self.info_rows["Uptime"].setText(f"{h}h {m}m")

        t = d["cpu_temp"]
        self.r_cpu.set(
            f"{t:.0f}°C" if t is not None else "н/д",
            pct=t or 0,
            color=ACCENT if (t or 0) < 70 else DANGER,
        )
        gt = g["temp"]
        self.r_gpu.set(
            f"{gt:.0f}°C" if gt is not None else "н/д",
            pct=gt or 0,
            color=ACCENT if (gt or 0) < 75 else DANGER,
        )


class CpuPage(Page):
    def __init__(self):
        super().__init__("CPU", "Загрузка, температура, частота")
        row = QHBoxLayout()
        self.c_util = Card("Загрузка", ACCENT)
        self.c_temp = Card("Температура", WARN)
        self.c_freq = Card("Частота", ACCENT2)
        for c in (self.c_util, self.c_temp, self.c_freq):
            row.addWidget(c)
        self.body.addLayout(row)
        self.graph = MultiGraph(320)
        self.body.addWidget(self.graph, 1)

    def refresh(self, d):
        self.c_util.set(f"{d['cpu']:.1f}%", percent=d["cpu"])
        t = d["cpu_temp"]
        self.c_temp.set(
            f"{t:.1f}°C" if t is not None else "н/д",
            percent=t or 0,
            subtitle="WMI/LHM" if t is not None else "нужен LHM/OHM",
        )
        f = d["cpu_freq"]
        self.c_freq.set(
            f"{f} MHz" if f else "н/д",
            percent=0,
            subtitle=f"{sensors.cpu_cores()[0]} phys / {sensors.cpu_cores()[1]} log",
        )


class GpuPage(Page):
    def __init__(self):
        super().__init__("GPU", "Загрузка, температура, видеопамять")
        self.sub = QLabel("")
        self.sub.setObjectName("PageSubtitle")
        self.body.addWidget(self.sub)
        row = QHBoxLayout()
        self.c_util = Card("Загрузка", ACCENT2)
        self.c_temp = Card("Температура", WARN)
        self.c_vram = Card("Видеопамять", ACCENT)
        self.c_fan = Card("Вентилятор", PURPLE)
        for c in (self.c_util, self.c_temp, self.c_vram, self.c_fan):
            row.addWidget(c)
        self.body.addLayout(row)
        self.body.addStretch(1)

    def refresh(self, d):
        g = d["gpu"]
        self.sub.setText(f"{g['name']}  ·  источник: {g['source']}")
        self.c_util.set(
            f"{g['util']}%" if g["util"] is not None else "н/д",
            percent=g["util"] or 0,
        )
        self.c_temp.set(
            f"{g['temp']}°C" if g["temp"] is not None else "н/д",
            percent=g["temp"] or 0,
        )
        if g["vram_total_mb"]:
            pct = 100 * g["vram_used_mb"] / g["vram_total_mb"]
            self.c_vram.set(f"{g['vram_used_mb']} / {g['vram_total_mb']} MB", percent=pct)
        else:
            self.c_vram.set("н/д", percent=0)
        self.c_fan.set(
            f"{g['fan']}%" if g["fan"] is not None else "н/д",
            percent=g["fan"] or 0,
        )


class RamPage(Page):
    def __init__(self):
        super().__init__("RAM", "Использование оперативной памяти")
        row = QHBoxLayout()
        self.c_used = Card("Использовано", DANGER)
        self.c_total = Card("Всего", ACCENT2)
        self.c_pct = Card("Процент", ACCENT)
        for c in (self.c_used, self.c_total, self.c_pct):
            row.addWidget(c)
        self.body.addLayout(row)
        self.body.addStretch(1)

    def refresh(self, d):
        self.c_used.set(f"{d['ram_used_mb']} MB", percent=d["ram_percent"])
        self.c_total.set(f"{d['ram_total_mb']} MB", percent=0)
        self.c_pct.set(f"{d['ram_percent']:.1f}%", percent=d["ram_percent"])


class ProcessesPage(Page):
    def __init__(self):
        super().__init__("Processes", "Список запущенных процессов")
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["PID", "NAME", "CPU %", "MEM %"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setShowGrid(False)
        self.body.addWidget(self.table, 1)

    def refresh(self, d):
        procs = d["_monitor"].processes(limit=80)
        self.table.setRowCount(len(procs))
        for r, p in enumerate(procs):
            self.table.setItem(r, 0, QTableWidgetItem(str(p["pid"])))
            self.table.setItem(r, 1, QTableWidgetItem(str(p["name"])))
            self.table.setItem(r, 2, QTableWidgetItem(f"{p['cpu_percent']:.1f}"))
            self.table.setItem(r, 3, QTableWidgetItem(f"{p['memory_percent']:.1f}"))


class FpsPage(Page):
    def __init__(self):
        super().__init__("FPS Monitor", "RTSS shared memory")
        self.status = QLabel("Ожидание RTSS...")
        self.status.setObjectName("PageSubtitle")
        self.body.addWidget(self.status)
        self.big = QLabel("--")
        self.big.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.big.setStyleSheet(f"color: {ACCENT}; font-size: 72pt; font-weight: 800;")
        self.body.addWidget(self.big, 1)
        self.proc = QLabel("")
        self.proc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.proc.setStyleSheet(f"color: {TEXT}; font-size: 14pt;")
        self.body.addWidget(self.proc)

    def refresh(self, d):
        if not fps_source.available():
            self.status.setText("RTSS не обнаружен — установите/запустите RivaTuner Statistics Server")
            self.big.setText("--")
            self.big.setStyleSheet(f"color: {MUTED}; font-size: 72pt; font-weight: 800;")
            self.proc.setText("")
            return
        info = fps_source.read_fps()
        if info:
            self.status.setText("Источник: RTSS shared memory")
            self.big.setText(str(info["fps"]))
            self.big.setStyleSheet(f"color: {ACCENT}; font-size: 72pt; font-weight: 800;")
            self.proc.setText(info["process"])
        else:
            self.status.setText("RTSS запущен, активной игры нет")
            self.big.setText("--")
            self.big.setStyleSheet(f"color: {MUTED}; font-size: 72pt; font-weight: 800;")
            self.proc.setText("")


class PerformancePage(Page):
    def __init__(self):
        super().__init__("Performance", "Графики нагрузки в реальном времени (60 c)")
        self.graph = MultiGraph(360)
        self.body.addWidget(self.graph, 1)

    def refresh(self, d):
        m = d["_monitor"]
        self.graph.push(m.cpu_hist, m.ram_hist, m.gpu_hist, m.disk_hist)