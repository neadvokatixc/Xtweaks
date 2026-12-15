BG       = "#0b0d1a"
PANEL    = "#141726"
PANEL2   = "#1b1f34"
BORDER   = "#262b45"
ACCENT   = "#22c55e"
ACCENT2  = "#3b82f6"
WARN     = "#f59e0b"
DANGER   = "#ef4444"
PURPLE   = "#a855f7"
TEXT     = "#e7e9f3"
MUTED    = "#8b90a8"

QSS = f"""
QMainWindow, QWidget#Root {{
    background: {BG};
    color: {TEXT};
    font-family: "Segoe UI";
    font-size: 10pt;
}}
QFrame#Sidebar {{
    background: {PANEL};
    border-right: 1px solid {BORDER};
}}
QLabel#SidebarTitle {{
    color: {TEXT};
    font-size: 11pt;
    font-weight: 700;
    padding: 18px 16px 10px 16px;
}}
QLabel#SectionTitle {{
    color: {MUTED};
    font-size: 8pt;
    font-weight: 700;
    padding: 14px 18px 4px 18px;
    letter-spacing: 1px;
}}
QPushButton#NavItem {{
    text-align: left;
    padding: 9px 16px;
    border: none;
    border-radius: 8px;
    background: transparent;
    color: {TEXT};
    margin: 2px 10px;
}}
QPushButton#NavItem:hover {{
    background: {PANEL2};
}}
QPushButton#NavItem:checked {{
    background: {PANEL2};
    color: white;
    border: 1px solid {BORDER};
}}
QLabel#PageTitle {{
    color: {TEXT};
    font-size: 18pt;
    font-weight: 700;
}}
QLabel#PageSubtitle {{
    color: {MUTED};
    font-size: 9pt;
}}
QFrame#Card {{
    background: {PANEL};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QLabel#CardTitle {{
    color: {MUTED};
    font-size: 8pt;
    font-weight: 600;
}}
QLabel#CardValue {{
    color: {TEXT};
    font-size: 18pt;
    font-weight: 700;
}}
QLabel#CardSub {{
    color: {MUTED};
    font-size: 8pt;
}}
QProgressBar#CardBar {{
    background: {BORDER};
    border: none;
    border-radius: 3px;
    height: 6px;
    text-align: center;
}}
QProgressBar#CardBar::chunk {{
    border-radius: 3px;
}}
QFrame#Panel {{
    background: {PANEL};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QLabel#PanelHeader {{
    color: {MUTED};
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 1px;
}}
QLabel#InfoKey {{
    color: {MUTED};
    font-size: 9pt;
}}
QLabel#InfoValue {{
    color: {TEXT};
    font-size: 9pt;
}}
QTableWidget {{
    background: {PANEL};
    color: {TEXT};
    border: 1px solid {BORDER};
    border-radius: 12px;
    gridline-color: {BORDER};
    font-size: 9pt;
}}
QHeaderView::section {{
    background: {PANEL2};
    color: {MUTED};
    border: none;
    padding: 8px;
    font-size: 8pt;
    font-weight: 700;
}}
QTableWidget::item:selected {{
    background: {BORDER};
}}
QLabel#Footer {{
    color: {MUTED};
    font-size: 8pt;
    padding: 12px 18px;
}}
"""
