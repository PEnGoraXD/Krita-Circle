# SPDX-License-Identifier: GPL-3.0-or-later
# Circle -- rounded, palette-driven flat theme for Krita.
# Based on Krita UI Redesign (C) 2020 Kapyia, Pedro Reis and
# Krita Morandi UI (C) 2026 LanRhyme; modifications (C) 2026 PEnGora.
# Distributed under the GNU GPL v3 or later; see LICENSE.

"""
    Circle palette, stylesheet and colour-scheme generation.
"""

from .qt_compat import *
from krita import *
from pathlib import Path

# ---------------------------------------------------------------------------
# The plugin no longer owns the application palette.  All colours below are
# derived from the *current Krita palette*, so the interface follows whatever
# Krita colour theme is active (dark, light or a Morandi scheme).
#
# The plugin never writes into Krita's colour-scheme folder: a theme is chosen
# by the user in Krita's own theme settings.
# ---------------------------------------------------------------------------

# Fallback palette, used only when Krita cannot report a palette.
MORANDI = {
    "background": "21201c",
    "alternate": "2c2b26",
    "highlight": "8c829e",
    "active_text": "f3f3f2",
    "inactive_text": "9f9f9f",
}

highlight = MORANDI["highlight"]
background = MORANDI["background"]
alternate = MORANDI["alternate"]
inactive_text_color = MORANDI["inactive_text"]
active_text_color = MORANDI["active_text"]

# UI tweak variables
border_radius = 8
scrollbar_width = 6
font_size = 0  # 0 means default
nu_opacity = 90  # 50 - 100%

small_tab_size = 14

RADIUS_PRESETS = {
    "极简直角 (0px)": 0,
    "紧凑小圆角 (4px)": 4,
    "标准极简 (8px)": 8,
    "柔和大圆角 (14px)": 14,
}

SCROLLBAR_PRESETS = {
    "极细 Slim (6px)": 6,
    "标准 Standard (8px)": 8,
    "粗体 Large (12px)": 12,
    "隐藏 Hidden (0px)": 0,
}

docker_title_style = "minimalist"  # minimalist, hidden, pill
enable_focus_highlight = True
enable_rounded_rows = True
custom_qss = ""

no_borders_style = " QToolBar { border: none; background: transparent; } "

scrollbar_css = ""
flat_tab_base_style = ""
flat_tab_big_style = ""
flat_tab_small_style = ""
flat_main_window_style = ""
flat_button_style = ""
flat_tool_button_style = ""
flat_push_button_style = ""
flat_dock_style = ""
flat_toolbar_style = ""
flat_menu_bar_style = ""
flat_combo_box_style = ""
flat_toolbox_style = ""
flat_status_bar_style = ""
flat_tree_view_style = ""
flat_overview_docker_style = ""
nu_toolbox_style = ""
nu_toggle_button_style = ""
nu_tool_options_style = ""
small_tab_style = ""
custom_qss_style = ""
canvas_sync_style = ""
flat_layer_docker_style = ""
timeline_exempt_style = ""
def ensureUIAssets(fg_hex, bg_hex):
    res_dir = Path(__file__).resolve().parent / "resources"
    res_dir.mkdir(parents=True, exist_ok=True)

    up_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="10" height="8" viewBox="0 0 10 8">
  <polygon points="5,1 9,7 1,7" fill="#{fg_hex}"/>
</svg>'''

    down_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="10" height="8" viewBox="0 0 10 8">
  <polygon points="5,7 9,1 1,1" fill="#{fg_hex}"/>
</svg>'''

    up_hover_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="10" height="8" viewBox="0 0 10 8">
  <polygon points="5,1 9,7 1,7" fill="#{bg_hex}"/>
</svg>'''

    down_hover_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="10" height="8" viewBox="0 0 10 8">
  <polygon points="5,7 9,1 1,1" fill="#{bg_hex}"/>
</svg>'''

    combo_down_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="10" height="6" viewBox="0 0 10 6">
  <polygon points="0,0 10,0 5,6" fill="#{fg_hex}"/>
</svg>'''

    combo_down_hover_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="10" height="6" viewBox="0 0 10 6">
  <polygon points="0,0 10,0 5,6" fill="#{bg_hex}"/>
</svg>'''

    # Tree guide line SVGs for layer nesting
    lc = fg_hex  # line color
    # vline: vertical line running full height, centered horizontally
    vline_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20">
  <line x1="10" y1="0" x2="10" y2="20" stroke="#{lc}" stroke-width="1" stroke-opacity="0.35"/>
</svg>'''
    # branch-more: vertical line full height + horizontal line from center to right at midpoint
    branch_more_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20">
  <line x1="10" y1="0" x2="10" y2="20" stroke="#{lc}" stroke-width="1" stroke-opacity="0.35"/>
  <line x1="10" y1="10" x2="20" y2="10" stroke="#{lc}" stroke-width="1" stroke-opacity="0.35"/>
</svg>'''
    # branch-end: vertical line from top to midpoint + horizontal from center to right at midpoint
    branch_end_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20">
  <line x1="10" y1="0" x2="10" y2="10" stroke="#{lc}" stroke-width="1" stroke-opacity="0.35"/>
  <line x1="10" y1="10" x2="20" y2="10" stroke="#{lc}" stroke-width="1" stroke-opacity="0.35"/>
</svg>'''

    check_off_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14">
  <rect x="1.5" y="1.5" width="11" height="11" rx="2.5" fill="none" stroke="#{fg_hex}" stroke-width="1.3"/>
</svg>'''

    check_on_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14">
  <rect x="1.5" y="1.5" width="11" height="11" rx="2.5" fill="#{bg_hex}" stroke="#{fg_hex}" stroke-width="1.3"/>
  <path d="M4 7.2 L6.3 9.4 L10.2 4.6" fill="none" stroke="#{fg_hex}" stroke-width="1.6"
        stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''

    p_up = res_dir / "spinbox_up.svg"
    p_down = res_dir / "spinbox_down.svg"
    p_up_h = res_dir / "spinbox_up_hover.svg"
    p_down_h = res_dir / "spinbox_down_hover.svg"
    p_combo_d = res_dir / "combo_down.svg"
    p_combo_dh = res_dir / "combo_down_hover.svg"
    p_vline = res_dir / "tree_vline.svg"
    p_branch_more = res_dir / "tree_branch_more.svg"
    p_branch_end = res_dir / "tree_branch_end.svg"
    p_check_off = res_dir / "check_off.svg"
    p_check_on = res_dir / "check_on.svg"

    assets = {
        p_up: up_svg,
        p_down: down_svg,
        p_up_h: up_hover_svg,
        p_down_h: down_hover_svg,
        p_combo_d: combo_down_svg,
        p_combo_dh: combo_down_hover_svg,
        p_vline: vline_svg,
        p_branch_more: branch_more_svg,
        p_branch_end: branch_end_svg,
        p_check_off: check_off_svg,
        p_check_on: check_on_svg,
    }
    for path, content in assets.items():
        try:
            if path.exists() and path.read_text(encoding="utf-8") == content:
                continue
        except OSError:
            pass
        try:
            path.write_text(content, encoding="utf-8")
        except OSError:
            # Read-only plugin directory: the shipped SVGs stay in use.
            pass

    return (p_up.as_posix(), p_down.as_posix(), p_up_h.as_posix(), p_down_h.as_posix(),
            p_combo_d.as_posix(), p_combo_dh.as_posix(),
            p_vline.as_posix(), p_branch_more.as_posix(), p_branch_end.as_posix(),
            p_check_off.as_posix(), p_check_on.as_posix())

def is_light_color(hex_color):
    try:
        h = str(hex_color).lstrip("#")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
        return lum > 0.55
    except Exception:
        return False

def _normalise_hex(value, fallback):
    """Return a plain ``rrggbb`` string or *fallback* when parsing fails."""
    try:
        text = str(value).strip().lstrip("#")
        if len(text) == 8:  # #aarrggbb
            text = text[2:]
        if len(text) != 6:
            return fallback
        int(text, 16)
        return text.lower()
    except (TypeError, ValueError):
        return fallback


def _mix_hex(hex_a, hex_b, t):
    """Linear blend between two ``#rrggbb`` strings (t=0 -> a, t=1 -> b)."""
    a = _normalise_hex(hex_a, "000000")
    b = _normalise_hex(hex_b, "ffffff")
    channels = []
    for i in (0, 2, 4):
        ca = int(a[i:i + 2], 16)
        cb = int(b[i:i + 2], 16)
        channels.append(f"{int(round(ca + (cb - ca) * t)):02x}")
    return "".join(channels)


def load_theme_from_palette(palette=None):
    """Derive the theme colours from the active Krita palette.

    This is what makes the plugin follow Krita's own colour theme instead of
    forcing a fixed Morandi palette onto the whole application.
    """
    global highlight, background, alternate, active_text_color, inactive_text_color

    app = QApplication.instance()
    pal = palette if palette is not None else (app.palette() if app else None)
    if pal is None:
        return False

    bg = _normalise_hex(pal.color(Palette_Window).name(), MORANDI["background"])
    alt = _normalise_hex(pal.color(Palette_AlternateBase).name(), "")
    base = _normalise_hex(pal.color(Palette_Base).name(), "")
    hl = _normalise_hex(pal.color(Palette_Highlight).name(), "")
    text = _normalise_hex(pal.color(Palette_WindowText).name(), "")

    if not alt or alt == bg:
        alt = base if base and base != bg else _mix_hex(
            bg, "#ffffff" if not is_light_color(bg) else "#000000", 0.07)
    if not hl or hl == bg:
        hl = _mix_hex(bg, "#ffffff" if not is_light_color(bg) else "#000000", 0.34)
    if not text:
        text = "000000" if is_light_color(bg) else "ffffff"

    inact = _normalise_hex(pal.color(Palette_DisabledGroup, Palette_WindowText).name(), "")
    if not inact or inact == text:
        inact = _mix_hex(text, bg, 0.45)

    new_colors = (bg, alt, hl, text, inact)
    if new_colors == (background, alternate, highlight, active_text_color, inactive_text_color):
        return False

    background = bg
    alternate = alt
    highlight = hl
    active_text_color = text
    inactive_text_color = inact
    return True


def apply_style_settings(radius=8, scrollbar=6, opacity=90,
                         title_style="minimalist", focus_hl=True, user_qss_text="",
                         rounded_rows=True):
    """Apply colour-independent UI options and rebuild the generated QSS."""
    global border_radius, scrollbar_width, nu_opacity
    global docker_title_style, enable_focus_highlight, enable_rounded_rows, custom_qss

    border_radius = max(0, int(radius))
    scrollbar_width = max(0, int(scrollbar))
    nu_opacity = max(0, min(100, int(opacity)))
    docker_title_style = str(title_style or "minimalist")
    enable_focus_highlight = bool(focus_hl)
    enable_rounded_rows = bool(rounded_rows)
    custom_qss = str(user_qss_text or "")
    buildFlatTheme()


def slider_fill_radius():
    """Corner radius used to clip Krita's custom-painted slider bars."""
    if border_radius <= 0:
        return 0
    return max(2, min(border_radius, 10))

def buildFlatTheme():
    global scrollbar_css, flat_tab_base_style, flat_tab_big_style, flat_tab_small_style
    global flat_main_window_style, flat_button_style, flat_dock_style
    global flat_toolbar_style, flat_menu_bar_style, flat_combo_box_style
    global flat_toolbox_style, flat_status_bar_style, flat_tree_view_style
    global flat_overview_docker_style, nu_toolbox_style, nu_toggle_button_style
    global nu_tool_options_style, small_tab_style, custom_qss_style
    global canvas_sync_style, flat_layer_docker_style, timeline_exempt_style

    r = border_radius
    sb_w = scrollbar_width
    r_sm = max(2, r // 2)
    r_lg = r + 4

    # When the rounded-row delegate is active it paints the layer highlight
    # itself, so the stylesheet must not paint a square one underneath.
    row_selected_bg = "transparent" if enable_rounded_rows else f"#{highlight}"
    row_hover_bg = "transparent" if enable_rounded_rows else f"#{alternate}"
    # A hover colour equal to the alternating-row colour makes every second
    # row appear to have no hover feedback (shortcut editor, resource lists).
    # Blend the alternate colour with the accent so it differs from both the
    # normal and alternating row backgrounds.
    # Lighten the alternating-row colour first, so the hover stays visible
    # even when a theme's accent is close to AlternateBase, then tint it with
    # the accent so it also differs from the normal row background.
    _hover_base = _mix_hex(alternate, "ffffff", 0.14)
    tree_hover_bg = _mix_hex(_hover_base, highlight, 0.35)
    welcome_border = QColor("#" + highlight).lighter(120).name().lstrip("#")

    (p_up, p_down, p_up_h, p_down_h, p_combo_d, p_combo_dh,
     p_vline, p_branch_more, p_branch_end,
     p_check_off, p_check_on) = ensureUIAssets(active_text_color, background)

    small_tab_style = "QTabBar::tab { height: " + str(small_tab_size) + "px; }"

    scrollbar_css = ""
    if sb_w > 0:
        scrollbar_css = f"""
        QScrollBar:vertical {{ 
            width: {sb_w}px; 
            background: transparent;
            margin: 0px;
            border: none !important;
            border-left: none !important;
            border-right: none !important;
        }}
        QScrollBar::handle:vertical {{
            background: #{alternate};
            min-height: 20px;
            border-radius: {max(2, sb_w // 2)}px;
            border: none !important;
        }}
        QScrollBar::handle:vertical:hover {{
            background: #{highlight};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
            width: 0px;
            background: transparent;
            border: none !important;
        }}
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
            background: transparent;
            border: none !important;
        }}
        QScrollBar:horizontal {{ 
            height: {sb_w}px; 
            background: transparent;
            margin: 0px;
            border: none !important;
            border-top: none !important;
            border-bottom: none !important;
        }}
        QScrollBar::handle:horizontal {{
            background: #{alternate};
            min-width: 20px;
            border-radius: {max(2, sb_w // 2)}px;
            border: none !important;
        }}
        QScrollBar::handle:horizontal:hover {{
            background: #{highlight};
        }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            width: 0px;
            height: 0px;
            background: transparent;
            border: none !important;
        }}
        QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
            background: transparent;
            border: none !important;
        }}
        QAbstractScrollArea::corner {{
            background: transparent;
            border: none !important;
        }}
        """
    else:
        scrollbar_css = """
        QScrollBar:vertical, QScrollBar:horizontal {
            width: 0px;
            height: 0px;
            background: transparent;
            border: none !important;
        }
        QAbstractScrollArea::corner {
            background: transparent;
            border: none !important;
        }
        """

    flat_overview_docker_style = f"""
        * {{
            background: #{background};
            border: none;
        }} 
        * > QSpinBox {{
            border: none;
            background-color: #{alternate};
            border-radius: {r}px;
            padding: 4px;
        }}
        KisZoomWidget QSlider::groove:horizontal {{
            height: 4px;
            border-radius: 2px;
            background: #{alternate};
        }}
        KisZoomWidget QSlider::handle:horizontal {{
            width: 14px;
            height: 14px;
            margin: -5px 0;
            border-radius: 7px;
            background: #{highlight};
            border: none;
        }}
    """

    flat_tab_base_style = scrollbar_css + f"""
        QTabBar {{
            background-color: #{alternate};
            border: none;
            qproperty-drawBase: 0;
            qproperty-expanding: 1;
        }}
        QTabBar::tab:!selected {{
            background: #{alternate};
            border: none;
            margin: 2px 1px 0px 1px;
            color: #{inactive_text_color};
            padding: 4px 12px;
        }}
        QTabBar::tab:selected {{
            background: #{background};
            border-bottom: 2px solid #{highlight};
            border-top: none;
            margin: 2px 1px 0px 1px;
            color: #{active_text_color};
            padding: 4px 12px;
        }}
        QTabBar::tab:hover {{
           color: #{active_text_color};
           background: #{background};
        }}
    """

    flat_tab_big_style = f"""QTabBar::tab {{
            border-top-right-radius: {r}px;
            border-top-left-radius: {r}px;
        }}"""

    flat_tab_small_style = f""" 
        QTabBar::tab {{
            border: 0px;
            border-top-right-radius: {r}px;
            border-top-left-radius: {r}px;
            height: {small_tab_size}px;
        }}"""

    quick_settings_docker_qss = """
        QuickSettingsDocker QListView {
            qproperty-iconSize: 32px 32px;
            qproperty-gridSize: 36px 48px;
            font-size: 10px;
        }
        QuickSettingsDocker QListView::item {
            margin: 0px;
            padding: 0px;
        }
    """

    flat_main_window_style = f"""
        QMainWindow, QMainWindow::separator {{
            background-color: #{background};
            border: none !important;
        }}
        QSplitter::handle {{
            background-color: #{background};
            border: none !important;
        }}
        QSplitter::handle:horizontal {{
            width: 0px !important;
            background: transparent !important;
        }}
        QSplitter::handle:vertical {{
            height: 0px !important;
            background: transparent !important;
        }}
        QFrame, QAbstractScrollArea, #qt_scrollarea_viewport {{
            border: none !important;
            outline: none !important;
        }}
        QHeaderView {{
            background: #{alternate};
            border: none !important;
        }}
        QHeaderView::section {{
            background: #{alternate};
            color: #{active_text_color};
            border: none !important;
            border-right: none !important;
            border-bottom: none !important;
            padding: 4px;
        }}
        QLineEdit {{
            background: #{alternate};
            color: #{active_text_color};
            border: none !important;
            border-radius: {r}px;
            padding: 1px 4px;
            font-size: 12px;
            selection-background-color: #{highlight};
            selection-color: #{background};
        }}
        QSpinBox, QDoubleSpinBox, KisDoubleSliderSpinBox, QAbstractSpinBox {{
            background: #{alternate};
            color: #{active_text_color};
            border: none !important;
            border-radius: {r}px;
            padding: 1px 0px 1px 3px;
            font-size: 12px;
            selection-background-color: #{highlight};
            selection-color: #{background};
        }}
        QSpinBox QLineEdit, QDoubleSpinBox QLineEdit, QAbstractSpinBox QLineEdit {{
            background: transparent;
            padding: 0px;
            margin: 0px;
            border: none;
            font-size: 12px;
        }}
        QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, KisDoubleSliderSpinBox:focus, QAbstractSpinBox:focus {{
            border: 1px solid #{highlight} !important;
        }}
        QSpinBox::up-button, QDoubleSpinBox::up-button, QAbstractSpinBox::up-button {{
            subcontrol-origin: border;
            subcontrol-position: top right;
            width: 14px;
            border: none !important;
            background: transparent;
            margin: 0px;
            border-top-right-radius: {r}px;
        }}
        QSpinBox::down-button, QDoubleSpinBox::down-button, QAbstractSpinBox::down-button {{
            subcontrol-origin: border;
            subcontrol-position: bottom right;
            width: 14px;
            border: none !important;
            background: transparent;
            margin: 0px;
            border-bottom-right-radius: {r}px;
        }}
        QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover, QAbstractSpinBox::up-button:hover,
        QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover, QAbstractSpinBox::down-button:hover {{
            background-color: #{highlight};
        }}
        QSpinBox::up-arrow, QDoubleSpinBox::up-arrow, QAbstractSpinBox::up-arrow {{
            image: url('{p_up}');
            width: 7px;
            height: 5px;
        }}
        QSpinBox::down-arrow, QDoubleSpinBox::down-arrow, QAbstractSpinBox::down-arrow {{
            image: url('{p_down}');
            width: 7px;
            height: 5px;
        }}
        QSpinBox::up-button:hover QSpinBox::up-arrow, QDoubleSpinBox::up-button:hover QDoubleSpinBox::up-arrow {{
            image: url('{p_up_h}');
        }}
        QSpinBox::down-button:hover QSpinBox::down-arrow, QDoubleSpinBox::down-button:hover QDoubleSpinBox::down-arrow {{
            image: url('{p_down_h}');
        }}
        QTabWidget::pane {{
            border: none;
            background: #{background};
            border-radius: {r_lg}px;
        }}
        QSlider::groove:horizontal {{
            background: #{alternate};
            height: 2px;
            border-radius: 1px;
            border: none;
        }}
        QSlider::handle:horizontal {{
            background: #{highlight};
            width: 10px;
            height: 10px;
            margin: -4px 0;
            border-radius: 5px;
            border: none;
        }}
        QSlider::handle:horizontal:hover {{
            background: #{active_text_color};
        }}
        QSlider::sub-page:horizontal {{
            background: #{highlight};
            border-radius: 1px;
        }}
        QSlider::add-page:horizontal {{
            background: #{alternate};
            border-radius: 1px;
        }}
        QSlider::groove:vertical {{
            background: #{alternate};
            width: 2px;
            border-radius: 1px;
            border: none;
        }}
        QSlider::handle:vertical {{
            background: #{highlight};
            width: 10px;
            height: 10px;
            margin: 0 -4px;
            border-radius: 5px;
            border: none;
        }}
        QSlider::handle:vertical:hover {{
            background: #{active_text_color};
        }}
        QSlider::sub-page:vertical {{
            background: #{highlight};
            border-radius: 1px;
        }}
        QSlider::add-page:vertical {{
            background: #{alternate};
            border-radius: 1px;
        }}
        QProgressBar {{
            background: #{alternate};
            border: none;
            border-radius: {r_sm}px;
            text-align: center;
            color: #{active_text_color};
        }}
        QProgressBar::chunk {{
            background: #{highlight};
            border-radius: {r_sm}px;
        }}
        KisDoubleSliderSpinBox, KisSliderSpinBox {{
            background: #{alternate};
            border: none;
            border-radius: {r}px;
            padding: 3px 6px;
        }} 
        KisDoubleSliderSpinBox QProgressBar, KisSliderSpinBox QProgressBar {{
            background-color: #{alternate};
            max-height: 2px;
            border-radius: {r_sm}px;
            border: none;
        }}
        KisDoubleSliderSpinBox QProgressBar::chunk, KisSliderSpinBox QProgressBar::chunk {{
            background-color: #{highlight};
            border-radius: {r_sm}px;
        }} 
        QCheckBox, QRadioButton {{
            color: #{active_text_color};
            spacing: 6px;
        }}
        QCheckBox::indicator, QRadioButton::indicator {{
            width: 14px;
            height: 14px;
            border-radius: {r_sm}px;
            background-color: #{background};
            border: 1px solid #{alternate};
        }}
        QRadioButton::indicator {{
            border-radius: 7px;
        }}
        QCheckBox::indicator:hover, QRadioButton::indicator:hover {{
            border: 1px solid #{highlight};
        }}
        QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
            background-color: #{highlight};
            border: 1px solid #{highlight};
        }}
        QProgressBar {{
            background-color: #{alternate};
            border: none;
            border-radius: 4px;
            text-align: center;
            color: #{background};
        }}
        QProgressBar::chunk {{
            background-color: #{highlight};
            border-radius: 4px;
        }}
        QGroupBox {{
            border: none;
            margin-top: 14px;
            padding-top: 10px;
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 4px;
            left: 10px;
            color: #{inactive_text_color};
        }}
        KisWelcomePageWidget {{
            background-color: #{background};
        }}
        KisWelcomePageWidget QListView {{
            background-color: #{alternate};
            border: none;
        }}
        KisWelcomePageWidget QListView::item:hover,
        KisWelcomePageWidget QListView::item:selected {{
            border: 2px solid #{welcome_border};
            border-radius: {r}px;
            background-color: transparent;
        }}
    """ + quick_settings_docker_qss

    flat_button_style = f"""
        QAbstractButton {{
            background: #{background};
            border: none;
            border-radius: {r}px;
        }}
        QAbstractButton:checked {{
            background: #{alternate};
            color: #{active_text_color};
            border: none;
        }}
        QAbstractButton:hover {{
            background: #{alternate};
            color: #{active_text_color};
            border: none;
        }}
        QAbstractButton[popupMode="1"] {{
            padding-right: 13px;
            border: none;
        }}
        QPushButton {{
            background-color: #{alternate};
            color: #{active_text_color};
            border-radius: {r}px;
            border: none;
            padding: 5px 14px;
        }}
        QPushButton:hover {{
            background-color: #{highlight};
            color: #{background};
        }}
        QPushButton:pressed {{
            background-color: #{background};
            color: #{active_text_color};
        }}
        QToolButton {{
            background-color: #{background};
            border: none;
            border-radius: {r_sm}px;
            padding: 3px;
        }}
        QToolButton:hover {{
            background-color: #{alternate};
        }}
        QToolButton:checked, QToolButton:pressed {{
            background-color: #{highlight};
            color: #{background};
        }}
    """

    flat_dock_style = f""" 
        QAbstractScrollArea {{
            background: #{background};
            border: none;
            border-radius: {r}px;
        }}
        QDockWidget {{
            background: #{background};
            border-radius: {r_lg}px;
            border: none;
            margin: 2px;
            titlebar-close-icon: none;
            titlebar-normal-icon: none;
        }}
        QDockWidget::close-button, QDockWidget::float-button {{
            border: none;
            border-radius: {r_sm}px;
            background: transparent;
        }}
        QDockWidget::close-button:hover, QDockWidget::float-button:hover {{
            background: #{alternate};
        }}
        QDockWidget > * {{
            background-color: #{background};
            border: none;
            border-bottom-right-radius: {r_lg}px;
            border-bottom-left-radius: {r_lg}px;
        }}
        QDockWidget::title {{
            background-color: #{background};
            border: none;
            border-top-left-radius: {r_lg}px;
            border-top-right-radius: {r_lg}px;
            padding: 6px 10px;
            font-weight: bold;
            color: #{inactive_text_color};
        }}
    """

    flat_toolbar_style = f"""
        QToolBar {{
            background-color: #{background};
            border: none;
            border-radius: {r}px;
            margin: 2px;
            padding: 2px;
            spacing: 2px;
        }}
        QToolBar::separator {{
            background-color: #{alternate};
            width: 1px;
            height: 1px;
            margin: 4px;
        }}
        QToolBar > QToolButton {{
            border-radius: {r_sm}px;
            border: none;
            padding: 3px;
            background-color: #{background};
        }}
        QToolBar > QToolButton:hover {{
            background-color: #{alternate};
        }}
        QToolBar > QToolButton:checked, QToolBar > QToolButton:pressed {{
            background-color: #{highlight};
            color: #{background};
        }}
    """

    flat_menu_bar_style = f"""
        QMenuBar {{
            background-color: #{background};
            border: none;
            padding: 2px;
        }}
        QMenuBar::item {{
            background-color: transparent;
            padding: 4px 10px;
            border-radius: {r_sm}px;
            margin: 2px;
            color: #{active_text_color};
        }}
        QMenuBar::item:selected {{
            background-color: #{alternate};
        }}
        QMenu, #KisPopupButtonFrame, .KisPopupPalette, QDialog {{
            background-color: #{background};
            border: none;
            border-radius: {r}px;
        }}
        QToolTip {{
            background-color: #{alternate};
            color: #{active_text_color};
            border: 1px solid #{highlight};
            border-radius: {r_sm}px;
            padding: 4px 8px;
        }}
        QMenu::item {{
            padding: 6px 16px;
            border-radius: {r_sm}px;
            margin: 2px 4px;
            color: #{active_text_color};
        }}
        QMenu::item:selected {{
            background-color: #{highlight};
            color: #{background};
        }}
        QMenu::separator {{
            height: 1px;
            background-color: #{alternate};
            margin: 4px 8px;
        }}
    """

    flat_combo_box_style = f"""
        QComboBox {{ 
            background-color: #{alternate};
            color: #{active_text_color};
            border: none;
            border-radius: {r}px;
            padding: 3px 22px 3px 8px;
        }}
        QComboBox:hover {{
            background-color: #{highlight};
            color: #{background};
        }}
        QComboBox::drop-down {{
            border: none;
            background: transparent;
            subcontrol-origin: padding;
            subcontrol-position: top right;
            width: 18px;
        }}
        QComboBox::down-arrow {{
            image: url('{p_combo_d}');
            width: 8px;
            height: 5px;
        }}
        QComboBox:hover QComboBox::down-arrow {{
            image: url('{p_combo_dh}');
        }}
        QComboBox QAbstractItemView {{
            background-color: #{background};
            border: none;
            border-radius: {r}px;
            selection-background-color: #{highlight};
            selection-color: #{background};
            outline: none;
            padding: 4px;
        }}
        QComboBox QAbstractItemView::item {{
            color: #{active_text_color};
            border: none;
            border-radius: {r}px;
            padding: 3px 8px;
            margin: 1px 2px;
        }}
        QComboBox QAbstractItemView::item:hover {{
            background-color: #{highlight};
            color: #{background};
        }}
        QComboBox QAbstractItemView::item:selected {{
            background-color: #{highlight};
            color: #{background};
        }}
    """

    flat_toolbox_style = "* > QToolButton { border: none; background: transparent; }"

    flat_status_bar_style = f"""
        QStatusBar {{ 
            background-color: #{background}; 
            padding: 0px;
            margin: 0px;
            border: none;
        }}
        QStatusBar::item {{ border: none; }}
        QStatusBar QLabel, QStatusBar QPushButton, QStatusBar QToolButton {{
            font-size: 10px;
            margin: 0px;
            padding: 0px 4px;
            border: none;
        }}
        QStatusBar KSqueezedTextLabel {{
            font-size: 9px;
            margin: 0px;
            padding: 0px 4px;
            border: none;
        }}
        QStatusBar KisAngleSelector, QStatusBar KisAngleGauge, QStatusBar QDial {{
            font-size: 10px;
            min-height: 18px;
            max-height: 18px;
            margin: 0px;
            padding: 0px 2px;
            border: none;
        }}
    """

    flat_tree_view_style = f"""
    QTreeView, QListView, KisResourceItemListView, KisNodeView, QListWidget, QTableView, 
    #WdgPresetChooser, KisPresetChooser, KisLayerBox {{
        background-color: #{background}; 
        color: #{active_text_color};
        border: none !important;
        padding: 4px;
        border-radius: {r_lg}px;
        outline: none !important;
    }}
    QTreeView::branch {{
        background-color: transparent;
        border: none !important;
    }}
    KisResourceItemListView::item, QListView::item, QListWidget::item, QTableView::item, KisNodeView::item, QTreeView::item, QTreeWidget::item {{
        border-radius: {r}px;
        padding: 4px;
        margin: 1px;
        border: none !important;
        background-color: transparent;
        color: #{active_text_color};
    }}
    KisResourceItemListView::item:selected, QListView::item:selected, QListWidget::item:selected, QTableView::item:selected, KisNodeView::item:selected, QTreeView::item:selected, QTreeWidget::item:selected {{
        background-color: #{highlight} !important;
        color: #{background} !important;
        border: none !important;
    }}
    KisResourceItemListView::item:hover, QListView::item:hover, QListWidget::item:hover, QTableView::item:hover:!selected, KisNodeView::item:hover, QTreeView::item:hover:!selected, QTreeWidget::item:hover:!selected {{
        background-color: #{tree_hover_bg} !important;
        color: #{active_text_color} !important;
        border: none !important;
    }}
    QTreeView::item:selected:hover, QTreeWidget::item:selected:hover,
    QTableView::item:selected:hover,
    KisResourceItemListView::item:selected:hover, QListView::item:selected:hover,
    QListWidget::item:selected:hover {{
        background-color: #{highlight} !important;
        color: #{background} !important;
        border: none !important;
    }}
    QTreeView::item:disabled, QTreeWidget::item:disabled,
    KisResourceItemListView::item:disabled, QListView::item:disabled,
    QListWidget::item:disabled, QTableView::item:disabled, KisNodeView::item:disabled {{
        color: #{inactive_text_color} !important;
    }}
    QTreeView::indicator, QTreeWidget::indicator, QListView::indicator,
    QListWidget::indicator, QTableView::indicator {{
        width: 14px;
        height: 14px;
    }}
    QTreeView::indicator:unchecked, QTreeWidget::indicator:unchecked,
    QListView::indicator:unchecked, QListWidget::indicator:unchecked,
    QTableView::indicator:unchecked {{
        image: url({p_check_off});
    }}
    QTreeView::indicator:checked, QTreeWidget::indicator:checked,
    QListView::indicator:checked, QListWidget::indicator:checked,
    QTableView::indicator:checked {{
        image: url({p_check_on});
    }}
    /* The layer view paints its own rounded highlight from the layer's
       colour label; the generic QTreeView selection above must not paint a
       square theme highlight over it. */
    KisNodeView::item:selected, NodeView::item:selected {{
        background-color: {row_selected_bg} !important;
    }}
    KisNodeView::item:hover:!selected, NodeView::item:hover:!selected {{
        background-color: {row_hover_bg} !important;
    }}
    """

    op_hex = f"{int(255 * nu_opacity / 100):02x}"

    nu_toolbox_style = f"""
            QWidget {{ 
                background-color: #{op_hex}{alternate};
                border-radius: {r_lg}px;
                border: none;
            }}
            .QScrollArea {{ 
                background-color: transparent;
                border: none;
            }}
            QScrollArea * {{ 
                background-color: transparent;
                border: none;
            }}
            QScrollArea QToolTip {{
                background-color: #{active_text_color};
                color: #{background};                         
            }}
            QAbstractButton {{
                background-color: transparent;
                border: none;
                border-radius: {r}px;
            }}
            QAbstractButton:checked {{
                background-color: #{highlight};
                color: #{background};
            }}
            QAbstractButton:hover {{
                background-color: #{op_hex}{background};
            }}
            QAbstractButton:pressed {{
                background-color: #{alternate};
            }}
        """

    nu_toggle_button_style = f"""
        QToolButton {{
            background-color: transparent;
            border: none;
            border-radius: {r}px;
        }}
        QToolButton:hover {{
            background-color: #{highlight};
        }}
        QToolButton:pressed {{
            background-color: #{alternate};
        }}
        """

    nu_tool_options_style = f"""
        #toolOptionsPad {{
            background-color: #{op_hex}{background};
            border-radius: {r_lg}px;
            border: 1px solid #{op_hex}{alternate};
        }}
        #toolOptionsPad QWidget, 
        #toolOptionsPad QScrollArea, 
        #toolOptionsPad #qt_scrollarea_viewport,
        #toolOptionsPad QStackedWidget,
        #toolOptionsPad QFrame,
        #toolOptionsPad QDockWidget,
        #toolOptionsPad QDockWidget > * {{
            background-color: transparent;
            border: none !important;
        }}
        #toolOptionsPad QGroupBox {{
            background-color: #{op_hex}{alternate};
            border-radius: {r}px;
            margin-top: 14px;
            padding-top: 10px;
            border: none;
        }}
        #toolOptionsPad QTabWidget::pane {{
            background-color: transparent;
            border: none;
        }}
        #toolOptionsPad QTabBar::tab:!selected {{
            background-color: transparent;
            color: #{inactive_text_color};
            border: none;
        }}
        #toolOptionsPad QTabBar::tab:selected {{
            background-color: #{op_hex}{alternate};
            color: #{active_text_color};
            border-bottom: 2px solid #{highlight};
            border-radius: {r_sm}px;
        }}
        #toolOptionsPad QLineEdit,
        #toolOptionsPad QComboBox,
        #toolOptionsPad QSpinBox,
        #toolOptionsPad QDoubleSpinBox,
        #toolOptionsPad KisDoubleSliderSpinBox,
        #toolOptionsPad QAbstractSpinBox,
        #toolOptionsPad QPushButton {{
            background-color: #{op_hex}{alternate};
            color: #{active_text_color};
            border-radius: {r}px;
            border: none;
        }}
        #toolOptionsPad QLineEdit:focus,
        #toolOptionsPad QComboBox:focus,
        #toolOptionsPad QSpinBox:focus,
        #toolOptionsPad QDoubleSpinBox:focus {{
            border: 1px solid #{highlight} !important;
        }}
        #toolOptionsPad QComboBox {{
            padding: 3px 22px 3px 8px;
        }}
        #toolOptionsPad KisSliderSpinBox,
        #toolOptionsPad KisDoubleSliderSpinBox {{
            background-color: #{alternate};
        }}
        #toolOptionsPad QComboBox::down-arrow {{
            image: url('{p_combo_d}');
            width: 8px;
            height: 5px;
        }}
        #toolOptionsPad QComboBox:hover QComboBox::down-arrow {{
            image: url('{p_combo_dh}');
        }}
        #toolOptionsPad QTreeView, 
        #toolOptionsPad QListView, 
        #toolOptionsPad KisResourceItemListView, 
        #toolOptionsPad KisNodeView, 
        #toolOptionsPad QListWidget, 
        #toolOptionsPad QTableView {{
            background-color: transparent;
            border: none !important;
        }}
        #toolOptionsPad QToolButton {{
            background-color: transparent;
            border-radius: {r_sm}px;
            border: none;
        }}
        #toolOptionsPad QToolButton:hover {{
            background-color: #{op_hex}{alternate};
        }}
        #toolOptionsPad QToolButton:checked {{
            background-color: #{highlight};
            color: #{background};
        }}
    """

    canvas_sync_style = f"""
    KisCanvas2, KisCanvasWidget, QGraphicsView#canvasView, QAbstractScrollArea#canvasContainer, #canvasContainer > QWidget {{
        background-color: #{background} !important;
        border: none !important;
    }}
    """

    flat_layer_docker_style = f"""
    KisLayerBox {{
        background-color: #{background};
        border: none !important;
    }}
    KisLayerBox QToolBar {{
        background-color: transparent;
        border: none;
        spacing: 2px;
        padding: 2px 0px;
    }}
    KisLayerBox QToolBar QToolButton, KisLayerBox QPushButton {{
        background-color: #{alternate};
        color: #{active_text_color};
        border-radius: {r_sm}px;
        padding: 3px;
        margin: 1px;
        border: none !important;
    }}
    KisLayerBox QToolBar QToolButton:hover, KisLayerBox QPushButton:hover {{
        background-color: #{highlight};
        color: #{background};
    }}
    KisLayerBox QComboBox {{
        background-color: #{alternate};
        color: #{active_text_color};
        border-radius: {r_sm}px;
        padding: 2px 20px 2px 8px;
        min-height: 18px;
        border: none;
    }}
    KisLayerBox KisDoubleSliderSpinBox, KisLayerBox KisSliderSpinBox {{
        border-radius: {r}px;
        background: #{alternate};
        border: none;
    }}
    QToolBar KisDoubleSliderSpinBox, QToolBar KisSliderSpinBox {{
        border-radius: {r}px;
        background: #{alternate};
        border: none;
    }}
    KisNodeView {{
        background-color: #{background};
        border: none !important;
        outline: none !important;
        show-decoration-selected: 1;
        padding: 2px;
    }}
    KisNodeView::item {{
        background-color: transparent;
        color: #{active_text_color};
        border-radius: {r_sm}px;
        padding: 3px 6px;
        margin: 1px 2px;
        border: none !important;
    }}
    KisNodeView::item:selected, NodeView::item:selected {{
        background-color: {row_selected_bg} !important;
        border-radius: {r_sm}px;
        border: none !important;
    }}
    KisNodeView::item:selected:hover, NodeView::item:selected:hover {{
        background-color: {row_selected_bg} !important;
    }}
    KisNodeView::item:hover:!selected, NodeView::item:hover:!selected {{
        background-color: {row_hover_bg} !important;
        border-radius: {r_sm}px;
    }}
    KisNodeView::branch {{
        background-color: transparent;
        border: none;
    }}

    /* Morandi Low-Saturation Layer Color Labels */
    KisNodeView::item[colorLabel="0"], QWidget[colorLabel="0"] {{ border-left: none; }}
    KisNodeView::item[colorLabel="1"], QWidget[colorLabel="1"] {{ border-left: 5px solid #7f9bb0 !important; }}
    KisNodeView::item[colorLabel="2"], QWidget[colorLabel="2"] {{ border-left: 5px solid #7b9c90 !important; }}
    KisNodeView::item[colorLabel="3"], QWidget[colorLabel="3"] {{ border-left: 5px solid #bda572 !important; }}
    KisNodeView::item[colorLabel="4"], QWidget[colorLabel="4"] {{ border-left: 5px solid #c88a75 !important; }}
    KisNodeView::item[colorLabel="5"], QWidget[colorLabel="5"] {{ border-left: 5px solid #a67c6d !important; }}
    KisNodeView::item[colorLabel="6"], QWidget[colorLabel="6"] {{ border-left: 5px solid #ba6b6c !important; }}
    KisNodeView::item[colorLabel="7"], QWidget[colorLabel="7"] {{ border-left: 5px solid #8c829e !important; }}
    KisNodeView::item[colorLabel="8"], QWidget[colorLabel="8"] {{ border-left: 5px solid #858580 !important; }}

    #KisColorLabelSelector QToolButton[colorLabel="1"], QToolButton[colorLabel="1"] {{ background-color: #7f9bb0 !important; border-radius: {r_sm}px; }}
    #KisColorLabelSelector QToolButton[colorLabel="2"], QToolButton[colorLabel="2"] {{ background-color: #7b9c90 !important; border-radius: {r_sm}px; }}
    #KisColorLabelSelector QToolButton[colorLabel="3"], QToolButton[colorLabel="3"] {{ background-color: #bda572 !important; border-radius: {r_sm}px; }}
    #KisColorLabelSelector QToolButton[colorLabel="4"], QToolButton[colorLabel="4"] {{ background-color: #c88a75 !important; border-radius: {r_sm}px; }}
    #KisColorLabelSelector QToolButton[colorLabel="5"], QToolButton[colorLabel="5"] {{ background-color: #a67c6d !important; border-radius: {r_sm}px; }}
    #KisColorLabelSelector QToolButton[colorLabel="6"], QToolButton[colorLabel="6"] {{ background-color: #ba6b6c !important; border-radius: {r_sm}px; }}
    #KisColorLabelSelector QToolButton[colorLabel="7"], QToolButton[colorLabel="7"] {{ background-color: #8c829e !important; border-radius: {r_sm}px; }}
    #KisColorLabelSelector QToolButton[colorLabel="8"], QToolButton[colorLabel="8"] {{ background-color: #858580 !important; border-radius: {r_sm}px; }}
    """

    custom_qss_style = custom_qss

    # 动画时间轴豁免：Krita 5.x/6.x 的时间轴是 QTableView（KisAnimTimelineFramesView），
    # 通用 QTableView/QHeaderView 规则的 padding/圆角会改变内容区几何，
    # 导致拖动关键帧时落点与鼠标位置不一致。恢复其默认布局几何。
    timeline_exempt_style = f"""
    KisAnimTimelineFramesView {{
        padding: 0px !important;
        border-radius: 0px !important;
        border: none !important;
        outline: none !important;
        background-color: #{background};
    }}
    KisAnimTimelineFramesView::item {{
        padding: 0px !important;
        margin: 0px !important;
        border-radius: 0px !important;
        border: none !important;
        background-color: transparent;
    }}
    KisAnimTimelineFramesView QHeaderView, 
    KisAnimTimelineTimeHeader, KisAnimTimelineLayersHeader {{
        background: #{alternate};
        border: none !important;
    }}
    KisAnimTimelineFramesView QHeaderView::section,
    KisAnimTimelineTimeHeader::section, KisAnimTimelineLayersHeader::section {{
        padding: 0px !important;
        border: none !important;
    }}
    KisAnimTimelineFramesView::corner {{
        background: #{alternate};
        border: none !important;
    }}
    """
