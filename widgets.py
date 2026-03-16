from PyQt5.QtWidgets import (
    QGraphicsView, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLabel, QFrame,
)
from PyQt5.QtCore import Qt, QPointF
from PyQt5.QtGui import QColor, QFont, QPen, QBrush

from theme import (
    BG, PANEL, BORDER, TEXT, DIM, GREEN, BLUE, ORANGE, RED, PURPLE,
    NODE_DEF, NODE_ACT, NODE_YES, NODE_NO, NODE_DONE, LINE_CLR, LINE_ACT,
    NODE_H, btn_style,
)
from code_content import PSEUDOCODE, IMPLEMENTATIONS

class ZoomableView(QGraphicsView):
    ZOOM_FACTOR = 1.15
    ZOOM_MIN    = 0.05
    ZOOM_MAX    = 8.0

    def __init__(self, scene):
        super().__init__(scene)
        self._zoom = 1.0
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.ScrollHandDrag)

    def wheelEvent(self, event):
        dx = event.angleDelta().x()
        dy = event.angleDelta().y()
        ctrl_held   = bool(event.modifiers() & Qt.ControlModifier)
        has_pixel   = not event.pixelDelta().isNull()
        is_trackpad = (has_pixel
                       or (dy != 0 and abs(dy) % 120 != 0)
                       or (dx != 0 and abs(dx) % 120 != 0))

        if ctrl_held:
            delta = dy if dy != 0 else -dx
            if delta == 0:
                return
            factor = self.ZOOM_FACTOR if delta > 0 else 1.0 / self.ZOOM_FACTOR
            nz = self._zoom * factor
            if self.ZOOM_MIN <= nz <= self.ZOOM_MAX:
                self._zoom = nz
                self.scale(factor, factor)

        elif is_trackpad:
            if has_pixel:
                px = event.pixelDelta()
                sx, sy = px.x(), px.y()
            else:
                sx, sy = dx, dy
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - sx)
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - sy)

        else:
            if dy != 0:
                factor = self.ZOOM_FACTOR if dy > 0 else 1.0 / self.ZOOM_FACTOR
                nz = self._zoom * factor
                if self.ZOOM_MIN <= nz <= self.ZOOM_MAX:
                    self._zoom = nz
                    self.scale(factor, factor)
            if dx != 0:
                self.horizontalScrollBar().setValue(
                    self.horizontalScrollBar().value() - dx // 2)

    def fit_all(self):
        self.resetTransform()
        self._zoom = 1.0
        self.fitInView(self.scene().sceneRect(), Qt.KeepAspectRatio)
        self._zoom = self.transform().m11()

class NodeItem:
    def __init__(self, scene, node):
        self.node = node
        x, y, w = node["x"], node["y"], node["w"]

        self._shadow = scene.addRect(
            x+4, y+4, w, NODE_H,
            QPen(Qt.NoPen), QBrush(QColor(0, 0, 0, 70)))
        self._shadow.setZValue(0)

        self._rect = scene.addRect(
            x, y, w, NODE_H,
            QPen(BORDER, 1.5), QBrush(NODE_DEF))
        self._rect.setZValue(1)

        self._top = scene.addText("", QFont("Consolas", 8, QFont.Bold))
        self._top.setDefaultTextColor(DIM)
        self._top.setPos(x+8, y+5)
        self._top.setZValue(2)

        self._bot = scene.addText("", QFont("Consolas", 9))
        self._bot.setDefaultTextColor(TEXT)
        self._bot.setPos(x+8, y+27)
        self._bot.setZValue(2)

        self._refresh()

    def _refresh(self):
        n = self.node
        self._top.setPlainText(f"idx:{n['index']}  sum:{n['current_sum']}")
        sub = str(n['subset']) if n['subset'] else "[]"
        self._bot.setPlainText(f"sub:{sub}")

    def set_state(self, st):
        pal = {
            "active": (NODE_ACT, BLUE),
            "found":  (NODE_YES, GREEN),
            "miss":   (NODE_NO,  RED),
            "done":   (NODE_DONE, BORDER),
        }
        bg, bd = pal.get(st, (NODE_DEF, BORDER))
        self._rect.setBrush(QBrush(bg))
        self._rect.setPen(QPen(bd, 2.0))

    def bottom_center(self):
        return QPointF(self.node["x"] + self.node["w"] / 2,
                       self.node["y"] + NODE_H)

    def top_center(self):
        return QPointF(self.node["x"] + self.node["w"] / 2,
                       self.node["y"])

class CodePanel(QWidget):
    LANGUAGES = ["Pseudocode", "Python", "C", "C++", "Java"]

    LANG_COLORS = {
        "Pseudocode": "#575757",   
        "Python":     "#3fb950",
        "C":          "#58a6ff",   
        "C++":        "#58a6ff",   
        "Java":       "#d29922", 
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(360)
        self.setMaximumWidth(620)
        self._build_ui()

    def _build_ui(self):
        self.setStyleSheet(f"background:{PANEL.name()};")
        vlay = QVBoxLayout(self)
        vlay.setContentsMargins(10, 10, 10, 10)
        vlay.setSpacing(8)

        title = QLabel("Code Viewer")
        title.setFont(QFont("Consolas", 12, QFont.Bold))
        title.setStyleSheet(f"color:{TEXT.name()};")
        vlay.addWidget(title)

        tab_row = QHBoxLayout()
        tab_row.setSpacing(4)
        self._tab_btns = {}
        for lang in self.LANGUAGES:
            btn = QPushButton(lang)
            btn.setFont(QFont("Consolas", 9, QFont.Bold))
            btn.setFixedHeight(28)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, l=lang: self._switch(l))
            tab_row.addWidget(btn)
            self._tab_btns[lang] = btn
        tab_row.addStretch()
        vlay.addLayout(tab_row)

        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"color:{BORDER.name()};")
        vlay.addWidget(div)

        self._editor = QTextEdit()
        self._editor.setReadOnly(True)
        self._editor.setFont(QFont("Consolas", 10))
        self._editor.setStyleSheet(
            f"QTextEdit{{"
            f"  background:#0d1117;"
            f"  color:{TEXT.name()};"
            f"  border:1px solid {BORDER.name()};"
            f"  border-radius:6px;"
            f"  padding:10px;"
            f"}}"
        )
        self._editor.setLineWrapMode(QTextEdit.NoWrap)
        vlay.addWidget(self._editor, stretch=1)

        self._switch("Pseudocode")

    def _switch(self, lang: str):
        for l, btn in self._tab_btns.items():
            active = l == lang
            color  = self.LANG_COLORS.get(l, BLUE.name())
            btn.setChecked(active)
            if active:
                btn.setStyleSheet(
                    f"QPushButton{{"
                    f"  background:{color}22;"
                    f"  color:{color};"
                    f"  border:1px solid {color};"
                    f"  border-radius:5px;"
                    f"  padding:0 8px;"
                    f"}}"
                )
            else:
                btn.setStyleSheet(
                    f"QPushButton{{"
                    f"  background:{NODE_DEF.name()};"
                    f"  color:{DIM.name()};"
                    f"  border:1px solid {BORDER.name()};"
                    f"  border-radius:5px;"
                    f"  padding:0 8px;"
                    f"}}"
                    f"QPushButton:hover{{background:#30363d;color:{TEXT.name()};}}"
                )

        if lang == "Pseudocode":
            content = PSEUDOCODE
        else:
            content = IMPLEMENTATIONS.get(lang, "")

        self._editor.setPlainText(content)
