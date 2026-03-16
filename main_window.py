# main_window.py — DFSVisualizer main window

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QSlider, QGraphicsScene,
    QFrame, QSizePolicy, QLineEdit, QSplitter,
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QColor, QFont, QPen, QBrush

from theme import (
    BG, PANEL, BORDER, TEXT, DIM, GREEN, BLUE, ORANGE, RED,
    NODE_DEF, LINE_CLR, LINE_ACT, NODE_H,
    btn_style, field_style,
)
from algorithm import build_tree
from widgets import ZoomableView, NodeItem, CodePanel


class DFSVisualizer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.nums   = [3, 4, 2]
        self.target = 5
        (self.nodes, self.children,
         self.states, self.CW, self.CH) = build_tree(self.nums, self.target)

        self.step        = -1
        self.snodes      = {}
        self.sedges      = {}
        self.node_states = {}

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
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(14, 10, 14, 10)
        root_layout.setSpacing(8)

        hdr = QHBoxLayout()
        title = QLabel("DFS  Subset Sum  —  Tree Visualizer")
        title.setFont(QFont("Consolas", 15, QFont.Bold))
        title.setStyleSheet(f"color:{BLUE.name()};")
        hdr.addWidget(title)
        hdr.addStretch()

        self.btn_pseudo = self._btn("Pseudocode", "#21262d", self._toggle_pseudo)
        self.btn_code   = self._btn("Implementation", "#21262d", self._toggle_impl)
        self.btn_pseudo.setFixedWidth(150)
        self.btn_code.setFixedWidth(170)
        hdr.addWidget(self.btn_pseudo)
        hdr.addWidget(self.btn_code)
        root_layout.addLayout(hdr)

        inp = QHBoxLayout()
        inp.setSpacing(8)

        lbl_arr = QLabel("nums:")
        lbl_arr.setFont(QFont("Consolas", 10, QFont.Bold))
        lbl_arr.setStyleSheet(f"color:{ORANGE.name()};")
        inp.addWidget(lbl_arr)

        fs = field_style()
        self.inp_nums = QLineEdit(", ".join(str(n) for n in self.nums))
        self.inp_nums.setFixedWidth(220)
        self.inp_nums.setStyleSheet(fs)
        self.inp_nums.setPlaceholderText("e.g. 3, 4, 2")
        self.inp_nums.returnPressed.connect(self._apply_input)
        inp.addWidget(self.inp_nums)

        lbl_tgt = QLabel("target:")
        lbl_tgt.setFont(QFont("Consolas", 10, QFont.Bold))
        lbl_tgt.setStyleSheet(f"color:{ORANGE.name()};")
        inp.addWidget(lbl_tgt)

        self.inp_target = QLineEdit(str(self.target))
        self.inp_target.setFixedWidth(80)
        self.inp_target.setStyleSheet(fs)
        self.inp_target.setPlaceholderText("e.g. 5")
        self.inp_target.returnPressed.connect(self._apply_input)
        inp.addWidget(self.inp_target)

        self.btn_apply = self._btn("▶  Apply", "#1f4068", self._apply_input)
        self.btn_apply.setFixedWidth(110)
        inp.addWidget(self.btn_apply)

        self.lbl_err = QLabel("")
        self.lbl_err.setFont(QFont("Consolas", 9))
        self.lbl_err.setStyleSheet(f"color:{RED.name()};")
        inp.addWidget(self.lbl_err)

        inp.addStretch()
        root_layout.addLayout(inp)

        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setStyleSheet(
            "QSplitter::handle{background:#30363d; width:3px;}")

        tree_container = QWidget()
        tree_layout = QVBoxLayout(tree_container)
        tree_layout.setContentsMargins(0, 0, 0, 0)
        tree_layout.setSpacing(4)

        self.scene = QGraphicsScene()
        self.scene.setSceneRect(0, 0, self.CW, self.CH)
        self.scene.setBackgroundBrush(QBrush(PANEL))

        self.view = ZoomableView(self.scene)
        self.view.setRenderHint(QPainter.Antialiasing)
        self.view.setRenderHint(QPainter.TextAntialiasing)
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.view.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.view.setStyleSheet(
            f"border:1px solid {BORDER.name()}; border-radius:6px;")
        self.view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        tree_layout.addWidget(self.view, stretch=1)

        zrow = QHBoxLayout()
        hint = QLabel(
            "🔍  Two-finger swipe to pan  •  Ctrl+scroll to zoom  •  Drag to pan")
        hint.setFont(QFont("Consolas", 8))
        hint.setStyleSheet(f"color:{DIM.name()};")
        zrow.addWidget(hint)
        zrow.addStretch()
        self.btn_zin  = self._btn("＋ Zoom In",  "#21262d", self._zoom_in)
        self.btn_zout = self._btn("－ Zoom Out", "#21262d", self._zoom_out)
        self.btn_fit  = self._btn("⊡  Fit All",  "#21262d", self._fit_all)
        for b in [self.btn_zin, self.btn_zout, self.btn_fit]:
            b.setFixedWidth(110)
            zrow.addWidget(b)
        tree_layout.addLayout(zrow)

        self.splitter.addWidget(tree_container)

        self.code_panel = CodePanel()
        self.code_panel.hide()
        self.splitter.addWidget(self.code_panel)
        self.splitter.setStretchFactor(0, 3)
        self.splitter.setStretchFactor(1, 1)

        root_layout.addWidget(self.splitter, stretch=1)

        irow = QHBoxLayout()
        irow.setSpacing(10)
        self.i_step   = self._ibox("Step",         "—")
        self.i_action = self._ibox("Action",        "—")
        self.i_index  = self._ibox("Index",         "—")
        self.i_sum    = self._ibox("Current Sum",   "—")
        self.i_subset = self._ibox("Subset",        "—")
        self.i_res    = self._ibox("Results Found", "0")
        for w in [self.i_step, self.i_action, self.i_index,
                  self.i_sum, self.i_subset, self.i_res]:
            irow.addWidget(w, stretch=1)
        root_layout.addLayout(irow)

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
        self.slider.setStyleSheet(
            "QSlider::groove:horizontal{height:4px;background:#30363d;border-radius:2px;}"
            "QSlider::handle:horizontal{width:14px;height:14px;margin:-5px 0;"
            "background:#58a6ff;border-radius:7px;}"
            "QSlider::sub-page:horizontal{background:#58a6ff;border-radius:2px;}"
        )
        self.slider.valueChanged.connect(lambda v: setattr(self, "speed", v))
        crow.addWidget(self.slider)

        self.lbl_total = QLabel(f"Total steps: {len(self.states)}")
        self.lbl_total.setFont(QFont("Consolas", 9))
        self.lbl_total.setStyleSheet(f"color:{DIM.name()};")
        crow.addWidget(self.lbl_total)

        root_layout.addLayout(crow)

    def _toggle_pseudo(self):
        self._toggle_panel("Pseudocode")

    def _toggle_impl(self):
        self._toggle_panel("Python") 

    def _toggle_panel(self, default_tab: str):
        if self.code_panel.isVisible():
            self.code_panel.hide()
            self._set_btn_active(self.btn_pseudo, False)
            self._set_btn_active(self.btn_code, False)
        else:
            self.code_panel._switch(default_tab)
            self.code_panel.show()
            is_pseudo = default_tab == "Pseudocode"
            self._set_btn_active(self.btn_pseudo, is_pseudo)
            self._set_btn_active(self.btn_code, not is_pseudo)

    def _set_btn_active(self, btn, active: bool):
        if active:
            btn.setStyleSheet(
                f"QPushButton{{background:{BLUE.name()}22;color:{BLUE.name()};"
                f"border:1px solid {BLUE.name()};border-radius:6px;padding:0 16px;}}"
            )
        else:
            btn.setStyleSheet(btn_style("#21262d"))

    def _ibox(self, title, value):
        f = QFrame()
        f.setStyleSheet(
            f"QFrame{{background:{NODE_DEF.name()};"
            f"border:1px solid {BORDER.name()};border-radius:6px;}}")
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
        b.setStyleSheet(btn_style(bg))
        b.clicked.connect(cb)
        return b

    def _apply_input(self):
        raw = self.inp_nums.text().strip()
        try:
            nums = [int(x.strip())
                    for x in raw.replace("[", "").replace("]", "").split(",")
                    if x.strip()]
            if not nums:
                raise ValueError("empty")
            if len(nums) > 12:
                raise ValueError("max 12 elements")
        except ValueError as e:
            self.lbl_err.setText(f"  ✗ nums: {e}")
            return

        try:
            target = int(self.inp_target.text().strip())
        except ValueError:
            self.lbl_err.setText("  ✗ target must be an integer")
            return

        self.lbl_err.setText("")
        self.nums, self.target = nums, target
        (self.nodes, self.children,
         self.states, self.CW, self.CH) = build_tree(self.nums, self.target)

        self.scene.setSceneRect(0, 0, self.CW, self.CH)
        self.lbl_total.setText(f"Total steps: {len(self.states)}")
        self.setWindowTitle(
            f"DFS Subset Sum Visualizer — nums={self.nums}  target={self.target}")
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
        self._apply_state(self.states[self.step])

    def _prev(self):
        if self.step <= 0:
            self._reset()
            return
        target_step = self.step - 1
        self._reset()
        for i in range(target_step + 1):
            self.step = i
            self._apply_state(self.states[i])

    def _toggle_play(self):
        if self.timer.isActive():
            self.timer.stop()
            self.btn_play.setText("▶  Play")
        else:
            self.btn_play.setText("⏸  Pause")
            self.timer.start(self.speed)

    def _apply_state(self, state):
        action      = state["action"]
        node        = state["node"]
        nid         = node["id"]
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
                pni  = self.snodes[pid]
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

        ac = {"visit": BLUE.name(), "found": GREEN.name(), "miss": RED.name()}
        self._set_ibox(self.i_step,   f"{self.step+1} / {len(self.states)}")
        self._set_ibox(self.i_action, action.upper(), ac.get(action))
        self._set_ibox(self.i_index,  node["index"], ORANGE.name())
        self._set_ibox(
            self.i_sum, node["current_sum"],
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
