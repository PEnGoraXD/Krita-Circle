# Krita Circle

A rounded, flat UI redesign for Krita. Colours follow the active Krita theme; the plugin
never takes over the application palette.

> An unofficial fork of
> [Krita Morandi UI](https://github.com/LanRhyme/Krita-MorandiUI), based on upstream
> **v1.1.2**.

**Since v1.2.0 the plugin no longer forces a palette**: it reads the active Krita theme and
follows it. Any `.colors` scheme works, including Krita's own dark and light themes.

## Screenshots

Same document, same stock Krita theme, with and without the plugin:

| Krita as shipped | With Circle |
| :---: | :---: |
| <img src="docs/screenshots/krita-default.png" width="430"> | <img src="docs/screenshots/circle.png" width="430"> |

Left is a fresh Krita install. On the right, Circle adds the `Circle` menu, rounds the panels
to the theme's own colours, hides the docker title bars, softens the toolbar controls and
tightens the status bar.

## Features

- **Follows the Krita theme** — background, accent and text colours are read from the current
  palette, so switching themes adapts the UI automatically.
- **Rounded, flat surfaces** — rounded panels, flat menus and dockers, borderless toolbar,
  slim document tabs, thin scrollbars.
- **Rounded sliders** — Krita's custom-painted `KisSliderSpinBox` / `KisDoubleSliderSpinBox`
  bars (brush size, opacity, layer opacity) are clipped to the same radius without touching
  Krita's painting, dragging or exponential mapping.
- **Rounded layer highlight** (experimental) — the selected row is drawn with rounded corners
  and follows the layer's colour label.
- **Docker controls** — hide title bars of docked dockers (the Animation Timeline is exempt),
  and optionally block floating dockers from re-docking.
- **Floating toolbox / tool options** (optional) — lightweight overlays on the canvas.
- **Adjustable** — corner radius (0/4/8/14 px), scrollbar size (6/8/12 px or hidden),
  overlay opacity and extra custom QSS.
- **Editing time in the status bar** — refreshed every 10 seconds instead of parsing the
  document XML every second.

## Requirements

- Krita 5.x (PyQt5) or Krita 6.x (PyQt6)
- Windows, Linux or macOS
- No extra Python packages

## Installation

**Option 1 — import the zip**

1. Download the release zip.
2. In Krita: **Tools → Scripts → Import Python Plugin from File…**, pick the zip, choose
   *Overwrite* if asked.
3. Restart Krita and enable **Krita Circle** in **Settings → Configure Krita → Python Plugin
   Manager**.

**Option 2 — copy the files**

1. Copy `krita_circle/` and `krita_circle.desktop` into Krita's `pykrita` directory:
   - Windows: `%APPDATA%\krita\pykrita\`
   - Linux: `~/.local/share/krita/pykrita/`
2. Restart Krita, enable **Krita Circle** in the Python Plugin Manager, restart again.

## Usage

The plugin adds a **Circle** menu to the menu bar:

| Menu item | What it does |
| --- | --- |
| 设置与外观微调… | Opens the settings window (appearance, floating widgets, custom QSS). |
| 隐藏 Docker 标题栏 | Hides title bars of docked dockers; the Animation Timeline is exempt. |
| 允许 Docker 重新停靠 | Off: floating dockers cannot be dragged back into a dock area. |
| 无边框工具栏 | Removes the toolbar frame. |
| 细长文档标签 | Slimmer document tabs. |
| 启用扁平外观 | Master switch for the plugin stylesheet. |
| 悬浮工具箱 | Floating toolbox on the canvas. |
| 悬浮工具选项 | Floating tool options (needs tool options in a docker). |

Menu labels are Chinese; the plugin manual inside Krita explains each entry
(`krita_circle/Manual.en.html` is the English manual).

## Colours

The plugin only **reads** Krita's theme colours. It ships **no theme files** and never writes
into Krita's `color-schemes` directory.

- Krita's built-in schemes work as-is.
- For a custom scheme, drop a `.colors` file into `%APPDATA%\krita\color-schemes\`
  (Linux: `~/.local/share/krita/color-schemes/`), restart Krita and select it under
  **Settings → Themes**.

## Project layout

- `krita_circle/` — the plugin
  - `redesign.py` — extension entry point, menu, stylesheet installation
  - `variables.py` — palette reading and QSS generation
  - `settings_dialog.py` — settings window
  - `slider_fix.py` — rounded clipping for Krita's custom sliders
  - `layer_rows.py` — rounded layer-row highlight
  - `nuTools/` — floating toolbox and tool options
  - `Manual.html` / `Manual.en.html` — manuals (Chinese / English)
- `krita_circle.desktop` — plugin metadata read by Krita
- `tools/build_zip.py` — builds the installable zip into `dist/`

## Credits & licence

- **Krita UI Redesign** — Kapyia, Pedro Reis, Copyright © 2020, GPL-3.0
- **Krita Morandi UI** — LanRhyme, GPL-3.0
- **Changes in this branch** — PEnGora, Copyright © 2026, GPL-3.0

Released under the GNU General Public License version 3 or later; see `LICENSE`.
This branch is not affiliated with the Krita project or the upstream author.

## Behavioural references

Two Docker features are independent implementations written against Qt's public API; their
behaviour was inspired by other plugins:

- **Hiding docker title bars** — inspired by Super Docker Lock, which declares no open-source
  licence. This project re-implements the behaviour with `QDockWidget.setTitleBarWidget()`
  and matches the timeline by `"timeline"` / `"时间轴"` instead of an exact title.
- **Docker re-docking switch** — inspired by Krita UI Tweaks' *Toggle Docking* (CC0-1.0).
  This project re-implements it with `setAllowedAreas()` and only affects floating dockers.
