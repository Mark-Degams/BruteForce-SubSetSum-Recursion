from PyQt5.QtGui import QColor

BG        = QColor("#0d1117")
PANEL     = QColor("#161b22")
BORDER    = QColor("#30363d")
TEXT      = QColor("#e6edf3")
DIM       = QColor("#8b949e")
GREEN     = QColor("#3fb950")
BLUE      = QColor("#58a6ff")
ORANGE    = QColor("#d29922")
RED       = QColor("#f85149")
PURPLE    = QColor("#bc8cff")
NODE_DEF  = QColor("#21262d")
NODE_ACT  = QColor("#1f4068")
NODE_YES  = QColor("#0d3a1e")
NODE_NO   = QColor("#3a0d0d")
NODE_DONE = QColor("#1a2a1a")
LINE_CLR  = QColor("#30363d")
LINE_ACT  = QColor("#58a6ff")

NODE_H     = 58
NODE_W_MIN = 170  
CHAR_W     = 7   
NODE_PAD   = 20   
H_GAP      = 30    
V_GAP      = 85    
MARG_X     = 40
MARG_Y     = 40

def btn_style(bg: str) -> str:
    return (
        f"QPushButton{{background:{bg};color:{TEXT.name()};"
        f"border:1px solid {BORDER.name()};border-radius:6px;padding:0 16px;}}"
        f"QPushButton:hover{{background:#30363d;}}"
        f"QPushButton:pressed{{background:#0d1117;}}"
    )

def field_style() -> str:
    return (
        f"QLineEdit{{background:#21262d;color:{TEXT.name()};"
        f"border:1px solid {BORDER.name()};border-radius:5px;"
        f"padding:4px 8px;font-family:Consolas;font-size:11px;}}"
        f"QLineEdit:focus{{border:1px solid {BLUE.name()};}}"
    )
