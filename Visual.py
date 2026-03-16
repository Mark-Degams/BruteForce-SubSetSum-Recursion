import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                              QHBoxLayout, QPushButton, QLabel, QSlider,
                              QGraphicsView, QGraphicsScene, QFrame, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer, QPointF
from PyQt5.QtGui import QPainter, QColor, QFont, QPen, QBrush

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
        ctrl_held = bool(event.modifiers() & Qt.ControlModifier)

        has_pixel   = not event.pixelDelta().isNull()
        is_trackpad = has_pixel or (dy != 0 and abs(dy) % 120 != 0) \
                                 or (dx != 0 and abs(dx) % 120 != 0)

        if ctrl_held:
            delta = dy if dy != 0 else -dx
            if delta == 0:
                return
            factor = self.ZOOM_FACTOR if delta > 0 else 1.0 / self.ZOOM_FACTOR
            new_zoom = self._zoom * factor
            if self.ZOOM_MIN <= new_zoom <= self.ZOOM_MAX:
                self._zoom = new_zoom
                self.scale(factor, factor)

        elif is_trackpad:
            if has_pixel:
                px = event.pixelDelta()
                scroll_x, scroll_y = px.x(), px.y()
            else:
                scroll_x, scroll_y = dx, dy
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - scroll_x)
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - scroll_y)

        else:
            if dy != 0:
                factor = self.ZOOM_FACTOR if dy > 0 else 1.0 / self.ZOOM_FACTOR
                new_zoom = self._zoom * factor
                if self.ZOOM_MIN <= new_zoom <= self.ZOOM_MAX:
                    self._zoom = new_zoom
                    self.scale(factor, factor)
            if dx != 0:
                self.horizontalScrollBar().setValue(
                    self.horizontalScrollBar().value() - dx // 2)


    def fit_all(self):
        self.resetTransform()
        self._zoom = 1.0
        self.fitInView(self.scene().sceneRect(), Qt.KeepAspectRatio)
        t = self.transform()
        self._zoom = t.m11()

BG        = QColor("#0d1117")
PANEL     = QColor("#161b22")
BORDER    = QColor("#30363d")
TEXT      = QColor("#e6edf3")
DIM       = QColor("#8b949e")
GREEN     = QColor("#3fb950")
BLUE      = QColor("#58a6ff")
ORANGE    = QColor("#d29922")
RED       = QColor("#f85149")
NODE_DEF  = QColor("#21262d")
NODE_ACT  = QColor("#1f4068")
NODE_YES  = QColor("#0d3a1e")
NODE_NO   = QColor("#3a0d0d")
NODE_DONE = QColor("#1a2a1a")
LINE_CLR  = QColor("#30363d")
LINE_ACT  = QColor("#58a6ff")

NODE_H    = 58
NODE_W_MIN = 170   
CHAR_W     = 7   
NODE_PAD   = 20    
H_GAP      = 30     
V_GAP      = 85    
MARG_X     = 40
MARG_Y     = 40


def node_width(subset):
    """Dynamic width based on subset string length."""
    label = f"sub:{subset or '[]'}"
    return max(NODE_W_MIN, len(label) * CHAR_W + NODE_PAD * 2)

def build_tree(nums, target):
    nodes    = {}   # id -> dict
    children = {}   # id -> [child_ids]
    states   = []
    results  = []
    _id      = [0]

    def new_id():
        _id[0] += 1
        return _id[0]

    def dfs(index, cur_sum, subset, parent_id, depth):
        nid = new_id()
        node = dict(id=nid, parent_id=parent_id, index=index,
                    current_sum=cur_sum, subset=list(subset),
                    depth=depth, hit=None, x=0, y=0, col=0.0)
        nodes[nid] = node
        children[nid] = []
        if parent_id is not None:
            children[parent_id].append(nid)

        states.append({"action": "visit", "node": node, "results": list(results)})

        if index == len(nums):
            if cur_sum == target:
                results.append(list(subset))
                node["hit"] = True
                states.append({"action": "found", "node": node, "results": list(results)})
            else:
                node["hit"] = False
                states.append({"action": "miss", "node": node, "results": list(results)})
            return

        subset.append(nums[index])
        dfs(index + 1, cur_sum + nums[index], subset, nid, depth + 1)
        subset.pop()
        dfs(index + 1, cur_sum,               subset, nid, depth + 1)

    dfs(0, 0, [], None, 0)

    leaf_idx = [0]

    def assign_col(nid):
        if not children[nid]:
            nodes[nid]["col"] = float(leaf_idx[0])
            leaf_idx[0] += 1
        else:
            for c in children[nid]:
                assign_col(c)
            cols = [nodes[c]["col"] for c in children[nid]]
            nodes[nid]["col"] = (min(cols) + max(cols)) / 2.0

    assign_col(1)   

    for node in nodes.values():
        node["w"] = node_width(node["subset"])

    col_step = max(n["w"] for n in nodes.values()) + H_GAP
    for node in nodes.values():
        node["x"] = int(MARG_X + node["col"] * col_step)
        node["y"] = int(MARG_Y + node["depth"] * (NODE_H + V_GAP))

    max_col   = max(n["col"]   for n in nodes.values())
    max_depth = max(n["depth"] for n in nodes.values())
    canvas_w  = int(MARG_X * 2 + (max_col + 1) * col_step)
    canvas_h  = int(MARG_Y * 2 + (max_depth + 1) * (NODE_H + V_GAP))

    return nodes, children, states, canvas_w, canvas_h

class NodeItem:
    def __init__(self, scene, node):
        self.node = node
        x, y = node["x"], node["y"]
        w = node["w"]  

        self._shadow = scene.addRect(x+4, y+4, w, NODE_H,
                                      QPen(Qt.NoPen), QBrush(QColor(0,0,0,70)))
        self._shadow.setZValue(0)

        self._rect = scene.addRect(x, y, w, NODE_H,
                                    QPen(BORDER, 1.5), QBrush(NODE_DEF))
        self._rect.setZValue(1)

        fs = QFont("Consolas", 8, QFont.Bold)
        fm = QFont("Consolas", 9)

        self._top = scene.addText("", fs)
        self._top.setDefaultTextColor(DIM)
        self._top.setPos(x+8, y+5)
        self._top.setZValue(2)

        self._bot = scene.addText("", fm)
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
        pal = {"active": (NODE_ACT, BLUE),
               "found":  (NODE_YES, GREEN),
               "miss":   (NODE_NO,  RED),
               "done":   (NODE_DONE, BORDER)}
        bg, bd = pal.get(st, (NODE_DEF, BORDER))
        self._rect.setBrush(QBrush(bg))
        self._rect.setPen(QPen(bd, 2.0))

    def bottom_center(self):
        return QPointF(self.node["x"] + self.node["w"]/2, self.node["y"] + NODE_H)

    def top_center(self):
        return QPointF(self.node["x"] + self.node["w"]/2, self.node["y"])

class DFSVisualizer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.nums   = [3, 4, 2]
        self.target = 5
        (self.nodes, self.children,
         self.states, self.CW, self.CH) = build_tree(self.nums, self.target)

        self.step        = -1
        self.snodes      = {}   # id -> NodeItem
        self.sedges      = {}   # (pid,cid) -> line
        self.node_states = {}   # id -> state str
        self.timer = QTimer()
        self.timer.timeout.connect(self._next)
        self.speed = 600
        self._build_ui()

    def _build_ui(self):
        self.setWindowTitle("DFS Subset Sum Visualizer — nums=[3,4,2]  target=5")
        self.setMinimumSize(1280, 820)
        self.setStyleSheet(f"background:{BG.name()}; color:{TEXT.name()};")

        root = QWidget()
        self.setCentralWidget(root)
        vlay = QVBoxLayout(root)
        vlay.setContentsMargins(14, 10, 14, 10)
        vlay.setSpacing(8)

        hdr = QHBoxLayout()
        t = QLabel("DFS  Subset Sum  —  Tree Visualizer")
        t.setFont(QFont("Consolas", 15, QFont.Bold))
        t.setStyleSheet(f"color:{BLUE.name()};")
        hdr.addWidget(t)
        hdr.addStretch()
        vlay.addLayout(hdr)

        from PyQt5.QtWidgets import QLineEdit
        inp = QHBoxLayout()
        inp.setSpacing(8)

        lbl_arr = QLabel("nums:")
        lbl_arr.setFont(QFont("Consolas", 10, QFont.Bold))
        lbl_arr.setStyleSheet(f"color:{ORANGE.name()};")
        inp.addWidget(lbl_arr)

        field_style = (
            f"QLineEdit{{background:#21262d; color:{TEXT.name()};"
            f"border:1px solid {BORDER.name()}; border-radius:5px;"
            f"padding:4px 8px; font-family:Consolas; font-size:11px;}}"
            f"QLineEdit:focus{{border:1px solid {BLUE.name()};}}"
        )

        self.inp_nums = QLineEdit(", ".join(str(n) for n in self.nums))
        self.inp_nums.setFixedWidth(220)
        self.inp_nums.setStyleSheet(field_style)
        self.inp_nums.setPlaceholderText("e.g. 3, 4, 2")
        self.inp_nums.returnPressed.connect(self._apply_input)
        inp.addWidget(self.inp_nums)

        lbl_tgt = QLabel("target:")
        lbl_tgt.setFont(QFont("Consolas", 10, QFont.Bold))
        lbl_tgt.setStyleSheet(f"color:{ORANGE.name()};")
        inp.addWidget(lbl_tgt)

        self.inp_target = QLineEdit(str(self.target))
        self.inp_target.setFixedWidth(80)
        self.inp_target.setStyleSheet(field_style)
        self.inp_target.setPlaceholderText("e.g. 5")
        self.inp_target.returnPressed.connect(self._apply_input)
        inp.addWidget(self.inp_target)

        self.btn_apply = self._btn("\u25b6  Apply", "#1f4068", self._apply_input)
        self.btn_apply.setFixedWidth(110)
        inp.addWidget(self.btn_apply)

        self.lbl_err = QLabel("")
        self.lbl_err.setFont(QFont("Consolas", 9))
        self.lbl_err.setStyleSheet(f"color:{RED.name()};")
        inp.addWidget(self.lbl_err)

        inp.addStretch()
        vlay.addLayout(inp)

        # Scene
        self.scene = QGraphicsScene()
        self.scene.setSceneRect(0, 0, self.CW, self.CH)
        self.scene.setBackgroundBrush(QBrush(PANEL))

        self.view = ZoomableView(self.scene)
        self.view.setRenderHint(QPainter.Antialiasing)
        self.view.setRenderHint(QPainter.TextAntialiasing)
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.view.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.view.setStyleSheet(f"border:1px solid {BORDER.name()}; border-radius:6px;")
        self.view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        vlay.addWidget(self.view, stretch=1)

        # Zoom toolbar row
        zrow = QHBoxLayout()
        zrow.setSpacing(6)
        hint = QLabel("🔍  Two-finger swipe to pan  •  Ctrl+scroll or buttons to zoom  •  Drag to pan")
        hint.setFont(QFont("Consolas", 8))
        hint.setStyleSheet(f"color:{DIM.name()};")
        zrow.addWidget(hint)
        zrow.addStretch()
        self.btn_zin  = self._btn("＋ Zoom In",   "#21262d", self._zoom_in)
        self.btn_zout = self._btn("－ Zoom Out",  "#21262d", self._zoom_out)
        self.btn_fit  = self._btn("⊡  Fit All",   "#21262d", self._fit_all)
        for b in [self.btn_zin, self.btn_zout, self.btn_fit]:
            b.setFixedWidth(110)
            zrow.addWidget(b)
        vlay.addLayout(zrow)

        # Info boxes
        irow = QHBoxLayout()
        irow.setSpacing(10)
        self.i_step   = self._ibox("Step",         "—")
        self.i_action = self._ibox("Action",        "—")
        self.i_index  = self._ibox("Index",         "—")
        self.i_sum    = self._ibox("Current Sum",   "—")
        self.i_subset = self._ibox("Subset",        "—")
        self.i_res    = self._ibox("Results Found", "0")
        for w in [self.i_step, self.i_action, self.i_index,
                  self.i_sum,  self.i_subset, self.i_res]:
            irow.addWidget(w, stretch=1)
        vlay.addLayout(irow)

        # Controls
        crow = QHBoxLayout()
        crow.setSpacing(8)
        self.btn_reset = self._btn("⟳  Reset", "#21262d", self._reset)
        self.btn_prev  = self._btn("◀  Prev",  "#21262d", self._prev)
        self.btn_next  = self._btn("Next  ▶",  "#1f4068", self._next)
        self.btn_play  = self._btn("▶  Play",  "#0d3a1e", self._toggle_play)
        for b in [self.btn_reset, self.btn_prev, self.btn_next, self.btn_play]:
            crow.addWidget(b)
        crow.addStretch()

        sl = QLabel("Speed:")
        sl.setFont(QFont("Consolas", 9))
        sl.setStyleSheet(f"color:{DIM.name()};")
        crow.addWidget(sl)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(100, 2000)
        self.slider.setValue(600)
        self.slider.setInvertedAppearance(True)
        self.slider.setFixedWidth(160)
        self.slider.setStyleSheet("""
            QSlider::groove:horizontal{height:4px;background:#30363d;border-radius:2px;}
            QSlider::handle:horizontal{width:14px;height:14px;margin:-5px 0;
                background:#58a6ff;border-radius:7px;}
            QSlider::sub-page:horizontal{background:#58a6ff;border-radius:2px;}
        """)
        self.slider.valueChanged.connect(lambda v: setattr(self, "speed", v))
        crow.addWidget(self.slider)

        total = QLabel(f"Total steps: {len(self.states)}")
        total.setFont(QFont("Consolas", 9))
        total.setStyleSheet(f"color:{DIM.name()};")
        crow.addWidget(total)
        vlay.addLayout(crow)

    def _ibox(self, title, value):
        f = QFrame()
        f.setStyleSheet(f"QFrame{{background:{NODE_DEF.name()};border:1px solid "
                        f"{BORDER.name()};border-radius:6px;}}")
        lay = QVBoxLayout(f)
        lay.setContentsMargins(8, 5, 8, 5)
        lay.setSpacing(2)
        tl = QLabel(title)
        tl.setFont(QFont("Consolas", 8))
        tl.setStyleSheet(f"color:{DIM.name()};border:none;")
        vl = QLabel(value)
        vl.setFont(QFont("Consolas", 11, QFont.Bold))
        vl.setStyleSheet(f"color:{TEXT.name()};border:none;")
        vl.setObjectName("val")
        lay.addWidget(tl)
        lay.addWidget(vl)
        return f

    def _set_ibox(self, box, text, color=None):
        lbl = box.findChild(QLabel, "val")
        if lbl:
            lbl.setText(str(text))
            lbl.setStyleSheet(f"color:{color or TEXT.name()};border:none;")

    def _btn(self, label, bg, cb):
        b = QPushButton(label)
        b.setFont(QFont("Consolas", 10, QFont.Bold))
        b.setFixedHeight(36)
        b.setStyleSheet(f"""
            QPushButton{{background:{bg};color:{TEXT.name()};
                border:1px solid {BORDER.name()};border-radius:6px;padding:0 16px;}}
            QPushButton:hover{{background:#30363d;}}
            QPushButton:pressed{{background:#0d1117;}}
        """)
        b.clicked.connect(cb)
        return b

    def _apply_input(self):
        raw = self.inp_nums.text().strip()
        try:
            nums = [int(x.strip()) for x in raw.replace("[","").replace("]","").split(",") if x.strip()]
            if not nums:
                raise ValueError("empty")
            if len(nums) > 12:
                raise ValueError("max 12 elements")
        except ValueError as e:
            self.lbl_err.setText(f"  ✗ nums: {e}")
            self.inp_nums.setStyleSheet(self.inp_nums.styleSheet().replace(
                "border:1px solid #30363d", "border:1px solid #f85149"))
            return

        try:
            target = int(self.inp_target.text().strip())
        except ValueError:
            self.lbl_err.setText("  ✗ target must be an integer")
            self.inp_target.setStyleSheet(self.inp_target.styleSheet().replace(
                "border:1px solid #30363d", "border:1px solid #f85149"))
            return

        self.lbl_err.setText("")
        self.nums   = nums
        self.target = target

        (self.nodes, self.children,
         self.states, self.CW, self.CH) = build_tree(self.nums, self.target)

        self.scene.setSceneRect(0, 0, self.CW, self.CH)

        for w in self.findChildren(__import__('PyQt5.QtWidgets', fromlist=['QLabel']).QLabel):
            if w.text().startswith("Total steps:"):
                w.setText(f"Total steps: {len(self.states)}")
                break

        self.setWindowTitle(f"DFS Subset Sum Visualizer — nums={self.nums}  target={self.target}")

        self._reset()
        self.view.fit_all()

    def _reset(self):
        self.timer.stop()
        self.btn_play.setText("▶  Play")
        self.step = -1
        self.snodes.clear()
        self.sedges.clear()
        self.node_states.clear()
        self.scene.clear()
        for box in [self.i_step, self.i_action, self.i_index,
                    self.i_sum, self.i_subset]:
            self._set_ibox(box, "—")
        self._set_ibox(self.i_res, "0")

    def _next(self):
        if self.step + 1 >= len(self.states):
            self.timer.stop()
            self.btn_play.setText("▶  Play")
            return
        self.step += 1
        self._apply(self.states[self.step])

    def _prev(self):
        if self.step <= 0:
            self._reset()
            return
        target = self.step - 1
        self._reset()
        for i in range(target + 1):
            self.step = i
            self._apply(self.states[i])

    def _toggle_play(self):
        if self.timer.isActive():
            self.timer.stop()
            self.btn_play.setText("▶  Play")
        else:
            self.btn_play.setText("⏸  Pause")
            self.timer.start(self.speed)

    def _apply(self, state):
        action = state["action"]
        node   = state["node"]
        nid    = node["id"]
        cur_results = state["results"]

        for nid2, ns in list(self.node_states.items()):
            if ns == "active":
                self.snodes[nid2].set_state("done")
                self.node_states[nid2] = "done"
                pid2 = self.nodes[nid2]["parent_id"]
                if pid2 and (pid2, nid2) in self.sedges:
                    self.sedges[(pid2, nid2)].setPen(QPen(LINE_CLR, 1.5))

        if nid not in self.snodes:
            ni = NodeItem(self.scene, self.nodes[nid])
            self.snodes[nid] = ni
            pid = node["parent_id"]
            if pid and pid in self.snodes:
                pni = self.snodes[pid]
                line = self.scene.addLine(
                    pni.bottom_center().x(), pni.bottom_center().y(),
                    ni.top_center().x(),     ni.top_center().y(),
                    QPen(LINE_CLR, 1.5))
                line.setZValue(0)
                self.sedges[(pid, nid)] = line

        ni = self.snodes[nid]
        if action == "visit":
            ni.set_state("active")
            self.node_states[nid] = "active"
            pid = node["parent_id"]
            if pid and (pid, nid) in self.sedges:
                self.sedges[(pid, nid)].setPen(QPen(LINE_ACT, 2.5))
        elif action == "found":
            ni.set_state("found")
            self.node_states[nid] = "found"
        elif action == "miss":
            ni.set_state("miss")
            self.node_states[nid] = "miss"

        # Update info panel
        ac = {"visit": BLUE.name(), "found": GREEN.name(), "miss": RED.name()}
        self._set_ibox(self.i_step,   f"{self.step+1} / {len(self.states)}")
        self._set_ibox(self.i_action, action.upper(), ac.get(action))
        self._set_ibox(self.i_index,  node["index"], ORANGE.name())
        self._set_ibox(self.i_sum,    node["current_sum"],
                       GREEN.name() if node["current_sum"] == self.target else TEXT.name())
        sub = str(node["subset"]) if node["subset"] else "[]"
        self._set_ibox(self.i_subset, sub)
        rstr = "  ".join(str(r) for r in cur_results) if cur_results else "none"
        self._set_ibox(self.i_res, f"{len(cur_results)}  {rstr}", GREEN.name())

    def _zoom_in(self):
        f = ZoomableView.ZOOM_FACTOR
        if self.view._zoom * f <= ZoomableView.ZOOM_MAX:
            self.view._zoom *= f
            self.view.scale(f, f)

    def _zoom_out(self):
        f = 1.0 / ZoomableView.ZOOM_FACTOR
        if self.view._zoom * f >= ZoomableView.ZOOM_MIN:
            self.view._zoom *= f
            self.view.scale(f, f)

    def _fit_all(self):
        self.view.fit_all()

    def showEvent(self, event):
        super().showEvent(event)
        self.view.fit_all()

    def resizeEvent(self, event):
        super().resizeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = DFSVisualizer()
    win.show()
    sys.exit(app.exec_())