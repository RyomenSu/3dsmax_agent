from __future__ import annotations

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from .api_client import ClaudeAPIClient, GenerationResult
from .config import load_config, save_config
from .executor import PYMXS_AVAILABLE, PyMXSExecutor
from .scene_reader import SceneContext, SceneReader
from .styles import MAIN_STYLESHEET


# ─── Worker thread ────────────────────────────────────────────────────────────

class GenerationWorker(QThread):
    finished = Signal(object)   # GenerationResult
    progress = Signal(str)

    def __init__(
        self,
        prompt: str,
        scene_ctx: SceneContext,
        params: dict,
        parent=None,
    ):
        super().__init__(parent)
        self._prompt = prompt
        self._scene_ctx = scene_ctx
        self._params = params

    def run(self) -> None:
        self.progress.emit("Connecting to Claude API…")
        client = ClaudeAPIClient()
        self.progress.emit("Generating facade code…")
        result = client.generate(self._prompt, self._scene_ctx, self._params)
        self.finished.emit(result)


# ─── Settings dialog ──────────────────────────────────────────────────────────

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Plugin Settings")
        self.setMinimumWidth(420)
        self.setStyleSheet(parent.styleSheet() if parent else MAIN_STYLESHEET)
        self._cfg = load_config()
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setSpacing(16)
        root.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Plugin Settings")
        title.setObjectName("dialogTitle")
        root.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)

        self._key_input = QLineEdit()
        self._key_input.setEchoMode(QLineEdit.Password)
        self._key_input.setText(self._cfg.get("api_key", ""))
        self._key_input.setPlaceholderText("sk-ant-…")
        form.addRow("Anthropic API Key:", self._key_input)

        self._model_combo = QComboBox()
        _models = [
            ("claude-opus-4-8",   "Claude Opus 4.8  (Most capable)"),
            ("claude-sonnet-4-6", "Claude Sonnet 4.6  (Balanced)"),
            ("claude-haiku-4-5",  "Claude Haiku 4.5  (Fastest)"),
        ]
        for mid, label in _models:
            self._model_combo.addItem(label, mid)
        current = self._cfg.get("model", "claude-opus-4-8")
        for i in range(self._model_combo.count()):
            if self._model_combo.itemData(i) == current:
                self._model_combo.setCurrentIndex(i)
                break
        form.addRow("Model:", self._model_combo)

        self._tokens_spin = QSpinBox()
        self._tokens_spin.setRange(1024, 16384)
        self._tokens_spin.setValue(self._cfg.get("max_tokens", 8192))
        self._tokens_spin.setSingleStep(1024)
        form.addRow("Max Output Tokens:", self._tokens_spin)

        root.addLayout(form)

        self._auto_check = QCheckBox("Auto-apply generated code to scene")
        self._auto_check.setChecked(self._cfg.get("auto_execute", True))
        root.addWidget(self._auto_check)
        root.addStretch()

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        save_btn = QPushButton("Save")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        root.addLayout(btn_row)

    def _save(self) -> None:
        cfg = load_config()
        cfg["api_key"] = self._key_input.text().strip()
        cfg["model"] = self._model_combo.currentData()
        cfg["max_tokens"] = self._tokens_spin.value()
        cfg["auto_execute"] = self._auto_check.isChecked()
        save_config(cfg)
        self.accept()


# ─── Collapsible section ──────────────────────────────────────────────────────

class CollapsibleSection(QWidget):
    def __init__(self, title: str, collapsed: bool = False, parent=None):
        super().__init__(parent)
        self._collapsed = collapsed
        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        self._toggle = QPushButton()
        self._toggle.setObjectName("collapsibleHeader")
        self._toggle.clicked.connect(self.toggle)
        layout.addWidget(self._toggle)

        self._body = QWidget()
        body_layout = QVBoxLayout(self._body)
        body_layout.setSpacing(8)
        body_layout.setContentsMargins(0, 8, 0, 4)
        self._body_layout = body_layout
        layout.addWidget(self._body)

        self._title = title
        self._apply_state()

    def _apply_state(self) -> None:
        arrow = "▸" if self._collapsed else "▾"
        self._toggle.setText(f"{arrow}   {self._title.upper()}")
        self._body.setVisible(not self._collapsed)

    def toggle(self) -> None:
        self._collapsed = not self._collapsed
        self._apply_state()

    def add_widget(self, w: QWidget) -> None:
        self._body_layout.addWidget(w)

    def add_layout(self, lay) -> None:
        self._body_layout.addLayout(lay)


# ─── Preset button ────────────────────────────────────────────────────────────

class PresetButton(QPushButton):
    def __init__(self, name: str, description: str, parent=None):
        super().__init__(name, parent)
        self.preset_name = name
        self.preset_description = description
        self.setObjectName("presetButton")
        self.setCheckable(True)
        self.setToolTip(description)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)


# ─── Main panel ───────────────────────────────────────────────────────────────

class FacadeGeneratorPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("AI Facade Generator")
        self.setMinimumWidth(340)
        self.setMinimumHeight(620)

        self._worker: GenerationWorker | None = None
        self._scene_ctx: SceneContext = SceneContext()
        self._last_result: GenerationResult | None = None
        self._preset_buttons: list[PresetButton] = []

        self.setStyleSheet(MAIN_STYLESHEET)
        self._build_ui()
        self._refresh_scene()
        self._update_status_dot()

    # ── Layout construction ──────────────────────────────────────────────────

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setSpacing(0)
        root.setContentsMargins(0, 0, 0, 0)

        root.addWidget(self._make_header())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content = QWidget()
        cl = QVBoxLayout(content)
        cl.setSpacing(10)
        cl.setContentsMargins(12, 12, 12, 12)
        cl.addWidget(self._make_scene_card())
        cl.addWidget(self._make_presets_section())
        cl.addWidget(self._make_prompt_section())
        self._params_section = self._make_params_section()
        cl.addWidget(self._params_section)
        cl.addStretch()
        scroll.setWidget(content)
        root.addWidget(scroll, 1)

        root.addWidget(self._make_generate_area())
        self._output_section = self._make_output_section()
        root.addWidget(self._output_section)

    def _make_header(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("headerBar")
        bar.setFixedHeight(52)
        row = QHBoxLayout(bar)
        row.setContentsMargins(14, 0, 10, 0)
        row.setSpacing(6)

        icon = QLabel("◈")
        icon.setObjectName("headerIcon")
        title = QLabel("AI Facade Generator")
        title.setObjectName("headerTitle")
        row.addWidget(icon)
        row.addWidget(title)
        row.addStretch()

        self._status_dot = QLabel("●")
        self._status_dot.setObjectName("statusDotOffline")
        self._status_dot.setToolTip("No API key")
        row.addWidget(self._status_dot)

        settings_btn = QPushButton("⚙")
        settings_btn.setObjectName("iconButton")
        settings_btn.setToolTip("Settings")
        settings_btn.clicked.connect(self._open_settings)
        row.addWidget(settings_btn)
        return bar

    def _make_scene_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("card")
        lay = QVBoxLayout(card)
        lay.setSpacing(6)
        lay.setContentsMargins(12, 10, 12, 10)

        row = QHBoxLayout()
        lbl = QLabel("SCENE CONTEXT")
        lbl.setObjectName("cardLabel")
        refresh_btn = QPushButton("↻ Refresh")
        refresh_btn.setObjectName("smallButton")
        refresh_btn.clicked.connect(self._refresh_scene)
        row.addWidget(lbl)
        row.addStretch()
        row.addWidget(refresh_btn)
        lay.addLayout(row)

        self._scene_label = QLabel("Scanning scene…")
        self._scene_label.setObjectName("sceneInfo")
        self._scene_label.setWordWrap(True)
        lay.addWidget(self._scene_label)

        if not PYMXS_AVAILABLE:
            warn = QLabel("⚠  Running outside 3ds Max — geometry cannot be applied to scene.")
            warn.setObjectName("warningLabel")
            warn.setWordWrap(True)
            lay.addWidget(warn)

        return card

    def _make_presets_section(self) -> QWidget:
        section = QWidget()
        lay = QVBoxLayout(section)
        lay.setSpacing(8)
        lay.setContentsMargins(0, 0, 0, 0)

        lbl = QLabel("STYLE PRESETS")
        lbl.setObjectName("sectionLabel")
        lay.addWidget(lbl)

        presets = [
            ("Modern",      "Clean lines, floor-to-ceiling glass, steel & concrete"),
            ("Classical",   "Columns, arched windows, decorative cornices"),
            ("Industrial",  "Exposed brick, steel beams, large factory windows"),
            ("Minimalist",  "Simple volumes, flat surfaces, monochromatic palette"),
            ("Art Deco",    "Geometric ornament, metallic accents, vertical emphasis"),
            ("Contemporary","Mixed materials, cantilevered volumes, irregular facades"),
        ]

        for row_start in range(0, len(presets), 3):
            row = QHBoxLayout()
            row.setSpacing(6)
            for name, desc in presets[row_start:row_start + 3]:
                btn = PresetButton(name, desc)
                btn.clicked.connect(lambda _checked, b=btn: self._on_preset(b))
                self._preset_buttons.append(btn)
                row.addWidget(btn)
            lay.addLayout(row)

        return section

    def _make_prompt_section(self) -> QWidget:
        section = QWidget()
        lay = QVBoxLayout(section)
        lay.setSpacing(6)
        lay.setContentsMargins(0, 0, 0, 0)

        row = QHBoxLayout()
        lbl = QLabel("DESCRIBE THE FACADE")
        lbl.setObjectName("sectionLabel")
        clear_btn = QPushButton("Clear")
        clear_btn.setObjectName("smallButton")
        clear_btn.clicked.connect(lambda: self._prompt_edit.clear())
        row.addWidget(lbl)
        row.addStretch()
        row.addWidget(clear_btn)
        lay.addLayout(row)

        self._prompt_edit = QTextEdit()
        self._prompt_edit.setObjectName("promptInput")
        self._prompt_edit.setPlaceholderText(
            "Describe the building facade you want to generate…\n\n"
            "Examples:\n"
            "• A 6-storey modern office tower with full-height curtain-wall glazing\n"
            "• Classical European apartment building with arched windows and iron balconies\n"
            "• Industrial loft conversion with exposed concrete and steel facade"
        )
        self._prompt_edit.setMinimumHeight(110)
        self._prompt_edit.setMaximumHeight(180)
        lay.addWidget(self._prompt_edit)
        return section

    def _make_params_section(self) -> CollapsibleSection:
        sec = CollapsibleSection("Building Parameters", collapsed=False)

        form = QFormLayout()
        form.setSpacing(8)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        form.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)

        self._floors_spin = QSpinBox()
        self._floors_spin.setRange(1, 60)
        self._floors_spin.setValue(4)
        self._floors_spin.setSuffix("  floors")
        form.addRow("Floors:", self._floors_spin)

        self._floor_h_spin = QDoubleSpinBox()
        self._floor_h_spin.setRange(200, 700)
        self._floor_h_spin.setValue(320)
        self._floor_h_spin.setSuffix("  cm")
        self._floor_h_spin.setDecimals(0)
        form.addRow("Floor Height:", self._floor_h_spin)

        self._width_spin = QDoubleSpinBox()
        self._width_spin.setRange(200, 20000)
        self._width_spin.setValue(2000)
        self._width_spin.setSuffix("  cm")
        self._width_spin.setDecimals(0)
        form.addRow("Width:", self._width_spin)

        self._depth_spin = QDoubleSpinBox()
        self._depth_spin.setRange(200, 10000)
        self._depth_spin.setValue(800)
        self._depth_spin.setSuffix("  cm")
        self._depth_spin.setDecimals(0)
        form.addRow("Depth:", self._depth_spin)

        form_widget = QWidget()
        form_widget.setLayout(form)
        sec.add_widget(form_widget)

        # Material
        mat_row = QHBoxLayout()
        mat_row.setSpacing(8)
        mat_lbl = QLabel("Primary Material:")
        mat_lbl.setFixedWidth(130)
        self._material_combo = QComboBox()
        self._material_combo.addItems(
            ["Concrete", "Brick", "Glass & Steel", "Stone", "Metal Cladding", "Timber"]
        )
        mat_row.addWidget(mat_lbl)
        mat_row.addWidget(self._material_combo)
        sec.add_layout(mat_row)

        # Roof
        roof_row = QHBoxLayout()
        roof_row.setSpacing(8)
        roof_lbl = QLabel("Roof Type:")
        roof_lbl.setFixedWidth(130)
        self._roof_combo = QComboBox()
        self._roof_combo.addItems(["Flat", "Pitched", "Hip", "Mansard", "Green Roof"])
        roof_row.addWidget(roof_lbl)
        roof_row.addWidget(self._roof_combo)
        sec.add_layout(roof_row)

        # Windows
        win_row = QHBoxLayout()
        win_row.setSpacing(8)
        win_lbl = QLabel("Window Style:")
        win_lbl.setFixedWidth(130)
        self._window_combo = QComboBox()
        self._window_combo.addItems(
            ["Grid (regular)", "Ribbon (horizontal)", "Panoramic", "Vertical strips", "None"]
        )
        win_row.addWidget(win_lbl)
        win_row.addWidget(self._window_combo)
        sec.add_layout(win_row)

        # Checkboxes
        check_row = QHBoxLayout()
        check_row.setSpacing(16)
        self._balconies_check = QCheckBox("Balconies")
        self._entrance_check = QCheckBox("Main Entrance")
        self._entrance_check.setChecked(True)
        check_row.addWidget(self._balconies_check)
        check_row.addWidget(self._entrance_check)
        check_row.addStretch()
        sec.add_layout(check_row)

        return sec

    def _make_generate_area(self) -> QFrame:
        area = QFrame()
        area.setObjectName("generateArea")
        lay = QVBoxLayout(area)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(5)

        self._gen_btn = QPushButton("◈   Generate Facade")
        self._gen_btn.setObjectName("generateButton")
        self._gen_btn.setFixedHeight(44)
        self._gen_btn.clicked.connect(self._on_generate)
        lay.addWidget(self._gen_btn)

        self._progress_bar = QProgressBar()
        self._progress_bar.setObjectName("progressBar")
        self._progress_bar.setTextVisible(False)
        self._progress_bar.setFixedHeight(3)
        self._progress_bar.hide()
        lay.addWidget(self._progress_bar)

        return area

    def _make_output_section(self) -> CollapsibleSection:
        sec = CollapsibleSection("Output", collapsed=False)

        self._log = QTextEdit()
        self._log.setObjectName("logOutput")
        self._log.setReadOnly(True)
        self._log.setMinimumHeight(70)
        self._log.setMaximumHeight(180)
        sec.add_widget(self._log)

        self._result_row = QWidget()
        btn_lay = QHBoxLayout(self._result_row)
        btn_lay.setContentsMargins(0, 4, 0, 0)
        btn_lay.setSpacing(8)

        self._copy_btn = QPushButton("Copy Code")
        self._copy_btn.setObjectName("smallButton")
        self._copy_btn.clicked.connect(self._copy_code)

        self._apply_btn = QPushButton("✓  Apply to Scene")
        self._apply_btn.setObjectName("applyButton")
        self._apply_btn.clicked.connect(self._apply_to_scene)

        btn_lay.addWidget(self._copy_btn)
        btn_lay.addStretch()
        btn_lay.addWidget(self._apply_btn)
        self._result_row.hide()
        sec.add_widget(self._result_row)

        return sec

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _log_line(self, text: str, clear: bool = False) -> None:
        if clear:
            self._log.clear()
        self._log.append(text)
        cursor = self._log.textCursor()
        cursor.movePosition(QTextCursor.End)
        self._log.setTextCursor(cursor)

    def _set_busy(self, busy: bool) -> None:
        self._gen_btn.setEnabled(not busy)
        self._gen_btn.setText("Generating…" if busy else "◈   Generate Facade")
        if busy:
            self._progress_bar.setRange(0, 0)
            self._progress_bar.show()
        else:
            self._progress_bar.hide()

    def _update_status_dot(self) -> None:
        cfg = load_config()
        if cfg.get("api_key"):
            self._status_dot.setObjectName("statusDotReady")
            self._status_dot.setToolTip("API key configured — ready")
        else:
            self._status_dot.setObjectName("statusDotOffline")
            self._status_dot.setToolTip("No API key — open Settings")
        # Force stylesheet re-evaluation
        self._status_dot.style().unpolish(self._status_dot)
        self._status_dot.style().polish(self._status_dot)

    def _get_params(self) -> dict:
        params: dict = {
            "floors": self._floors_spin.value(),
            "floor_height_cm": int(self._floor_h_spin.value()),
            "width_cm": int(self._width_spin.value()),
            "depth_cm": int(self._depth_spin.value()),
            "primary_material": self._material_combo.currentText(),
            "roof_type": self._roof_combo.currentText(),
            "window_style": self._window_combo.currentText(),
            "include_balconies": self._balconies_check.isChecked(),
            "include_entrance": self._entrance_check.isChecked(),
        }
        selected = next((b for b in self._preset_buttons if b.isChecked()), None)
        if selected:
            params["architectural_style"] = selected.preset_name
        return params

    # ── Actions ──────────────────────────────────────────────────────────────

    def _refresh_scene(self) -> None:
        reader = SceneReader()
        self._scene_ctx = reader.read()

        if not PYMXS_AVAILABLE:
            self._scene_label.setText("Standalone mode — no live scene data")
            return

        ctx = self._scene_ctx
        if ctx.selected_objects:
            obj = ctx.selected_objects[0]
            extra = (
                f" <small>(+{len(ctx.selected_objects) - 1} more)</small>"
                if len(ctx.selected_objects) > 1
                else ""
            )
            s = obj.size
            self._scene_label.setText(
                f"<b>{obj.name}</b>{extra}<br>"
                f"<small>{s['x']:.0f} × {s['y']:.0f} × {s['z']:.0f} cm</small>"
            )
            self._scene_label.setTextFormat(Qt.RichText)
        else:
            self._scene_label.setText(
                f"No selection — {ctx.scene_objects_count} objects in scene\n"
                "Select a wall/plane to use as facade base, or generate freely."
            )

    def _on_preset(self, clicked: PresetButton) -> None:
        for btn in self._preset_buttons:
            if btn is not clicked:
                btn.setChecked(False)

    def _on_generate(self) -> None:
        cfg = load_config()
        if not cfg.get("api_key"):
            self._log_line("⚠  No API key set. Opening settings…")
            dlg = SettingsDialog(self)
            if dlg.exec() == QDialog.Accepted:
                self._update_status_dot()
            return

        prompt = self._prompt_edit.toPlainText().strip()
        selected = next((b for b in self._preset_buttons if b.isChecked()), None)

        if not prompt and not selected:
            self._log_line("⚠  Enter a description or select a style preset first.")
            return

        if not prompt and selected:
            prompt = f"Create a {selected.preset_name} style building facade."

        if self._worker and self._worker.isRunning():
            return

        self._refresh_scene()
        self._set_busy(True)
        self._result_row.hide()
        self._log_line("Starting generation…", clear=True)

        self._worker = GenerationWorker(prompt, self._scene_ctx, self._get_params(), self)
        self._worker.progress.connect(self._log_line)
        self._worker.finished.connect(self._on_done)
        self._worker.start()

    def _on_done(self, result: GenerationResult) -> None:
        self._set_busy(False)
        self._last_result = result

        if not result.success:
            self._log_line(f"✗  {result.error}")
            self._status_dot.setObjectName("statusDotOffline")
            self._status_dot.setToolTip("Last generation failed")
            self._status_dot.style().unpolish(self._status_dot)
            self._status_dot.style().polish(self._status_dot)
            return

        self._log_line(f"✓  {result.description}")
        if result.notes:
            self._log_line(f"ℹ  {result.notes}")
        if result.objects:
            self._log_line(f"Objects: {', '.join(result.objects)}")
        cached = f"  |  {result.cache_read_tokens} cached" if result.cache_read_tokens else ""
        self._log_line(
            f"Tokens: {result.input_tokens} in / {result.output_tokens} out{cached}"
        )

        self._status_dot.setObjectName("statusDotOnline")
        self._status_dot.setToolTip("Generation successful")
        self._status_dot.style().unpolish(self._status_dot)
        self._status_dot.style().polish(self._status_dot)

        self._result_row.show()
        if self._output_section._collapsed:
            self._output_section.toggle()

        if load_config().get("auto_execute", True) and PYMXS_AVAILABLE:
            self._apply_to_scene()

    def _apply_to_scene(self) -> None:
        if not self._last_result or not self._last_result.code:
            self._log_line("⚠  No code to apply.")
            return
        if not PYMXS_AVAILABLE:
            self._log_line("⚠  Cannot apply — not running inside 3ds Max.")
            return
        exe = PyMXSExecutor()
        res = exe.execute(self._last_result.code)
        if res.success:
            self._log_line("✓  Applied to scene successfully.")
            if res.output.strip():
                self._log_line(res.output.strip())
        else:
            self._log_line(f"✗  Execution error:\n{res.error}")

    def _copy_code(self) -> None:
        if self._last_result and self._last_result.code:
            QApplication.clipboard().setText(self._last_result.code)
            self._log_line("✓  Code copied to clipboard.")

    def _open_settings(self) -> None:
        dlg = SettingsDialog(self)
        if dlg.exec() == QDialog.Accepted:
            self._log_line("✓  Settings saved.")
        self._update_status_dot()
