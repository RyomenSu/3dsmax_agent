"""
AI Facade Generator — 3ds Max Plugin
=====================================
Run this file from the 3ds Max Python listener, or execute directly for
standalone testing (no pymxs required in that mode).

  Inside 3ds Max:
      import importlib, sys
      sys.path.insert(0, r"D:\\projects\\3ds_max_agent")
      import main; importlib.reload(main)
      main.launch()

  Standalone (for UI development / testing):
      python main.py
"""
from __future__ import annotations

import os
import sys

# Ensure the project root is on the path regardless of how the file is executed.
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


def launch():
    """Create and show the Facade Generator panel."""
    from client.panel import FacadeGeneratorPanel

    try:
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QApplication
    except ImportError as exc:
        raise RuntimeError(
            "PySide6 is required. Install with:  pip install PySide6"
        ) from exc

    app = QApplication.instance()
    standalone = app is None
    if standalone:
        app = QApplication(sys.argv)

    # Try to parent to the 3ds Max main window so the panel floats above it.
    parent = None
    try:
        import pymxs  # noqa: F401 — available only inside 3ds Max

        try:
            import MaxPlus  # type: ignore

            hwnd = MaxPlus.GetMaxHwnd()
            from PySide6.QtWidgets import QWidget

            parent = QWidget.find(hwnd)
        except Exception:
            pass
    except ImportError:
        pass  # running outside 3ds Max

    panel = FacadeGeneratorPanel(parent)

    if parent is None:
        panel.setWindowFlags(
            Qt.Window
            | Qt.WindowCloseButtonHint
            | Qt.WindowMinimizeButtonHint
        )
        panel.resize(380, 760)

    panel.show()
    panel.raise_()
    panel.activateWindow()

    if standalone:
        sys.exit(app.exec())

    return panel


if __name__ == "__main__":
    launch()
