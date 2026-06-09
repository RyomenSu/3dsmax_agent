# AI Facade Generator — 3ds Max Plugin

A Python plugin for Autodesk 3ds Max 2025 that uses the Claude AI API to generate procedural building facades and architectural geometry directly inside your scene. Describe what you want in plain language, and the plugin writes and executes the pymxs code for you.

---

## What It Does

You describe a building — style, floors, materials, roof type, windows — and the plugin sends that description to Claude, which generates working pymxs Python code and applies it to your 3ds Max scene automatically. Every object is named, grouped, and assigned multi-sub materials ready for further editing.


---

## Requirements

| Requirement | Version |
|---|---|
| Autodesk 3ds Max | 2025 |
| Python (bundled with Max) | 3.11 |
| Anthropic API key | [Get one here](https://console.anthropic.com) |

No additional Python installation is required. The plugin uses 3ds Max's own Python environment.

---

## Installation

**1. Clone or download this repository**

```
D:\projects\3ds_max_agent\
```

**2. Install the `anthropic` package into 3ds Max's Python**

Open a terminal as Administrator and run:

```powershell
& "C:\Autodesk\3ds Max 2025\Python\python.exe" -m ensurepip --upgrade
& "C:\Autodesk\3ds Max 2025\Python\python.exe" -m pip install anthropic
```

**3. (Optional) Auto-launch on startup**

Copy `start_plugin.py` to 3ds Max's startup scripts folder so the panel opens automatically every time Max starts:

```
C:\Users\<YourUsername>\AppData\Local\Autodesk\3dsMax\2025 - 64bit\ENU\scripts\startup\
```

> `AppData` is a hidden folder. Paste the path directly into Windows Explorer's address bar to navigate there.

---

## Running the Plugin

**Option A — Auto-launch (if you completed step 3 above)**

Simply open 3ds Max. The panel appears automatically.

**Option B — Manual launch**

In 3ds Max, go to **Scripting → Run Script** and select:

```
D:\projects\3ds_max_agent\start_plugin.py
```

**Option C — From the Python Listener / MAXScript Listener**

```python
import sys
sys.path.insert(0, r"D:\projects\3ds_max_agent")
import main; main.launch()
```

---

## First-Time Setup

1. Click the **⚙** button in the top-right corner of the panel
2. Paste your Anthropic API key (`sk-ant-…`)
3. Choose a model (Opus 4.8 for best quality, Sonnet 4.6 for speed)
4. Click **Save**

The status dot in the header turns blue when a key is configured.

---

## Usage

1. **Select a style preset** — Modern, Classical, Industrial, Minimalist, Art Deco, or Contemporary
2. **Describe your building** in the text field, or leave it empty to use the preset alone
3. **Set building parameters** — floors, floor height, width, depth, materials, roof type, windows, balconies
4. **Click ◈ Generate Facade**

The plugin contacts the Claude API, generates pymxs code, and applies it to your scene. All created objects appear in the scene and are grouped under a single named group. Press **Z** in the viewport to zoom to the result.

### Output Panel

After generation the Output section shows:
- A description of what was created
- The list of all named objects
- Token usage (including prompt cache hits)
- Any warnings from the model

Use **Copy Code** to copy the generated pymxs code to the clipboard for inspection or manual editing. Use **✓ Apply to Scene** to re-apply after making changes to the code.

---

## Project Structure

```
3ds_max_agent/
├── main.py                  # Entry point — launch() works inside Max or standalone
├── start_plugin.py          # Thin launcher for Scripting → Run Script
├── requirements.txt         # anthropic, PySide6 (for standalone testing only)
└── client/
    ├── api_client.py        # Claude API integration (streaming, prompt caching)
    ├── config.py            # JSON config loader/saver
    ├── executor.py          # Safe exec() wrapper for generated pymxs code
    ├── panel.py             # PySide6 UI panel
    ├── scene_reader.py      # Reads selected objects / scene context from pymxs
    └── styles.py            # Dark QSS stylesheet matching 3ds Max's visual theme
```

---

## Configuration

Settings are stored in `config.json` at the project root. You can edit them directly or via the Settings dialog in the plugin.

```json
{
  "api_key": "sk-ant-...",
  "model": "claude-opus-4-8",
  "max_tokens": 8192,
  "auto_execute": true
}
```

| Key | Description |
|---|---|
| `api_key` | Your Anthropic API key |
| `model` | Claude model ID (`claude-opus-4-8`, `claude-sonnet-4-6`, `claude-haiku-4-5`) |
| `max_tokens` | Maximum tokens for the generated response (affects code length) |
| `auto_execute` | Automatically apply generated code to scene after each generation |

---

## Standalone Testing

The plugin can run outside 3ds Max for UI development and API testing:

```powershell
pip install anthropic PySide6
python main.py
```

In standalone mode the panel is fully functional except that **Apply to Scene** is disabled (no pymxs available).

---

## Known Limitations

- **Organic / furniture shapes** — Claude reasons about coordinates analytically and may produce incorrect geometry for complex organic forms. The plugin is optimised for box-based architectural elements (facades, walls, roofs, windows).
- **Very high floor counts** — Generating 20+ floors with full window and balcony detail may approach the token limit. Increase `max_tokens` in Settings if output appears truncated.
- **Material assignments** — Generated materials are `StandardMaterial`. Converting to Physical Material for rendering requires manual adjustment in the Material Editor.

---

## License

MIT License. See `LICENSE` for details.
