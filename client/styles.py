MAIN_STYLESHEET = """
/* ── Base ─────────────────────────────────────────────────────────── */
* {
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 12px;
}
QWidget {
    background-color: #1e1e1e;
    color: #d4d4d4;
    border: none;
    outline: none;
}

/* ── Header ──────────────────────────────────────────────────────── */
QFrame#headerBar {
    background-color: #141414;
    border-bottom: 1px solid #2a2a2a;
}
QLabel#headerIcon {
    color: #ff6600;
    font-size: 18px;
    padding-right: 4px;
    background: transparent;
}
QLabel#headerTitle {
    color: #ffffff;
    font-size: 14px;
    font-weight: bold;
    background: transparent;
}

/* ── Status dot ──────────────────────────────────────────────────── */
QLabel#statusDotOnline  { color: #52b788; font-size: 11px; background: transparent; }
QLabel#statusDotReady   { color: #4a9eff; font-size: 11px; background: transparent; }
QLabel#statusDotOffline { color: #555555; font-size: 11px; background: transparent; }

/* ── Icon button ─────────────────────────────────────────────────── */
QPushButton#iconButton {
    background: transparent;
    color: #888888;
    font-size: 16px;
    padding: 4px 8px;
    border-radius: 4px;
    min-width: 0;
}
QPushButton#iconButton:hover { background: #2d2d2d; color: #cccccc; }

/* ── Card ────────────────────────────────────────────────────────── */
QFrame#card {
    background-color: #252525;
    border: 1px solid #2d2d2d;
    border-radius: 6px;
}

/* ── Labels ──────────────────────────────────────────────────────── */
QLabel#sectionLabel {
    color: #777777;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 0.8px;
    background: transparent;
    text-transform: uppercase;
}
QLabel#cardLabel {
    color: #777777;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 0.8px;
    background: transparent;
}
QLabel#sceneInfo {
    color: #bbbbbb;
    font-size: 12px;
    background: transparent;
    line-height: 1.4;
}
QLabel#warningLabel {
    color: #ffb74d;
    font-size: 11px;
    background: transparent;
}

/* ── Small button ────────────────────────────────────────────────── */
QPushButton#smallButton {
    background-color: #2d2d2d;
    color: #999999;
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 4px;
    border: 1px solid #383838;
    min-width: 0;
}
QPushButton#smallButton:hover { background: #363636; color: #cccccc; }
QPushButton#smallButton:pressed { background: #222222; }

/* ── Preset buttons ──────────────────────────────────────────────── */
QPushButton#presetButton {
    background-color: #2a2a2a;
    color: #aaaaaa;
    font-size: 11px;
    font-weight: 600;
    padding: 7px 6px;
    border-radius: 5px;
    border: 1px solid #353535;
    min-width: 0;
}
QPushButton#presetButton:hover {
    background-color: #363636;
    border-color: #505050;
    color: #dddddd;
}
QPushButton#presetButton:checked {
    background-color: #1e2e20;
    border-color: #52b788;
    color: #52b788;
}

/* ── Prompt input ────────────────────────────────────────────────── */
QTextEdit#promptInput {
    background-color: #232323;
    color: #e0e0e0;
    border: 1px solid #363636;
    border-radius: 6px;
    padding: 10px;
    font-size: 12px;
    selection-background-color: #ff6600;
    selection-color: #ffffff;
    line-height: 1.5;
}
QTextEdit#promptInput:focus { border-color: #ff6600; }

/* ── Collapsible section ─────────────────────────────────────────── */
QPushButton#collapsibleHeader {
    background-color: #1e1e1e;
    color: #666666;
    font-size: 10px;
    font-weight: bold;
    text-align: left;
    padding: 7px 4px 5px 0px;
    border: none;
    border-bottom: 1px solid #272727;
    letter-spacing: 0.8px;
}
QPushButton#collapsibleHeader:hover { color: #999999; }

/* ── Generate area ───────────────────────────────────────────────── */
QFrame#generateArea {
    background-color: #191919;
    border-top: 1px solid #272727;
}
QPushButton#generateButton {
    background-color: #ff6600;
    color: #ffffff;
    font-size: 14px;
    font-weight: bold;
    border-radius: 6px;
    border: none;
    padding: 0px;
    letter-spacing: 0.3px;
}
QPushButton#generateButton:hover  { background-color: #ff7a1a; }
QPushButton#generateButton:pressed { background-color: #e05500; }
QPushButton#generateButton:disabled { background-color: #3a2010; color: #6a4020; }

/* ── Progress bar ────────────────────────────────────────────────── */
QProgressBar#progressBar {
    background-color: #2a2a2a;
    border: none;
    border-radius: 1px;
    max-height: 3px;
}
QProgressBar#progressBar::chunk { background-color: #ff6600; border-radius: 1px; }

/* ── Apply button ────────────────────────────────────────────────── */
QPushButton#applyButton {
    background-color: #1a2e1e;
    color: #52b788;
    font-size: 12px;
    font-weight: bold;
    padding: 5px 16px;
    border-radius: 5px;
    border: 1px solid #52b788;
    min-width: 0;
}
QPushButton#applyButton:hover { background-color: #223325; }
QPushButton#applyButton:pressed { background-color: #141f16; }

/* ── Log output ──────────────────────────────────────────────────── */
QTextEdit#logOutput {
    background-color: #141414;
    color: #999999;
    border: 1px solid #252525;
    border-radius: 4px;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 11px;
    padding: 8px;
    selection-background-color: #ff6600;
}

/* ── Form controls ───────────────────────────────────────────────── */
QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #2a2a2a;
    color: #cccccc;
    border: 1px solid #383838;
    border-radius: 4px;
    padding: 3px 6px;
    min-height: 24px;
    selection-background-color: #ff6600;
}
QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus { border-color: #ff6600; }
QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    background: #333333;
    border: none;
    width: 16px;
}
QComboBox::drop-down { border: none; width: 20px; background: transparent; }
QComboBox QAbstractItemView {
    background-color: #2d2d2d;
    color: #cccccc;
    border: 1px solid #3d3d3d;
    selection-background-color: #ff6600;
    selection-color: #ffffff;
}
QCheckBox { color: #bbbbbb; spacing: 6px; background: transparent; }
QCheckBox::indicator {
    width: 14px; height: 14px;
    border: 1px solid #4a4a4a;
    border-radius: 3px;
    background: #2a2a2a;
}
QCheckBox::indicator:checked { background: #ff6600; border-color: #ff6600; }
QCheckBox::indicator:hover { border-color: #666666; }

/* ── Scroll bars ─────────────────────────────────────────────────── */
QScrollArea { background: transparent; border: none; }
QScrollBar:vertical {
    background: #1a1a1a;
    width: 7px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #363636;
    border-radius: 3px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover { background: #4a4a4a; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }

/* ── Dialog ──────────────────────────────────────────────────────── */
QDialog { background-color: #232323; }
QLabel#dialogTitle {
    color: #ffffff;
    font-size: 15px;
    font-weight: bold;
    background: transparent;
}
QLineEdit {
    background-color: #2a2a2a;
    color: #cccccc;
    border: 1px solid #383838;
    border-radius: 4px;
    padding: 5px 8px;
    selection-background-color: #ff6600;
}
QLineEdit:focus { border-color: #ff6600; }
QLabel { background: transparent; }
QPushButton#primaryButton {
    background-color: #ff6600;
    color: #ffffff;
    font-weight: bold;
    padding: 6px 22px;
    border-radius: 4px;
    border: none;
    min-width: 0;
}
QPushButton#primaryButton:hover { background: #ff7a1a; }
QPushButton#primaryButton:pressed { background: #e05500; }
QPushButton {
    background-color: #2d2d2d;
    color: #999999;
    padding: 5px 14px;
    border-radius: 4px;
    border: 1px solid #3a3a3a;
    min-width: 0;
}
QPushButton:hover { background: #363636; color: #cccccc; }
QPushButton:pressed { background: #222222; }
"""
