# SPDX-License-Identifier: GPL-3.0-or-later

"""
    Circle -- rounded, palette-driven flat theme for Krita.

    Based on Krita UI Redesign, Copyright (C) 2020 Kapyia, Pedro Reis.
    Based on Krita Morandi UI, Copyright (C) 2026 LanRhyme.
    Modifications Copyright (C) 2026 PEnGora.

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

from .qt_compat import *
from krita import *
Application = Krita.instance()
from .nuTools.nttoolbox import ntToolBox
from .nuTools.nttooloptions import ntToolOptions
from . import variables
from .settings_dialog import MorandiSettingsDialog
from .slider_fix import SliderRounder
from .layer_rows import RoundedRowDelegate
import xml.etree.ElementTree as ET
import weakref

# Delay before the (expensive) application-wide stylesheet is installed, so
# Krita can show its main window first instead of blocking start-up.
STYLE_DELAY_MS = 90
# Re-applying the stylesheet is debounced when the Krita theme changes.
STYLE_DEBOUNCE_MS = 150
# Reading documentInfo() serialises XML; once per second was needlessly hot.
STATUS_REFRESH_MS = 10000



class Redesign(Extension):

    usesFlatTheme = False
    usesBorderlessToolbar = False
    usesThinDocumentTabs = False
    usesNuToolbox = False
    usesNuToolOptions = False
    usesCanvasSync = True
    ntTB = None
    ntTO = None
    timer = None
    statusTimeLabel = None

    def __init__(self, parent):
        super().__init__(parent)
        self._app_qss = None
        self._style_retries = 0
        self._rounding_retries = 0
        self._status_parent_id = None
        self._focus_connected = False
        self._slider_rounder = None
        self._scanned_windows = []
        self._row_entries = []
        self._welcome_views = []
        self._welcome_frames = []
        self._dock_originals = {}
        self._dock_ids = set()
        self.hideDockerTitleBars = False
        self.allowDockerDocking = True
        self._suspend_style = False

    # ------------------------------------------------------------------ setup
    def setup(self):
        self._loadSettings()

        self._style_timer = QTimer(self)
        self._style_timer.setSingleShot(True)
        self._style_timer.timeout.connect(self._applyDeferredStyle)

        app = QApplication.instance()
        if app is not None:
            try:
                app.paletteChanged.connect(self._onPaletteChanged)
            except (AttributeError, TypeError):
                pass

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.updateDocEditTime)
        self.timer.start(STATUS_REFRESH_MS)

    def _loadSettings(self):
        """Read settings and prepare the palette. Safe to call twice."""
        # Assign unconditionally: a re-enable must also pick up a switch that
        # the user turned *off*, not just the ones turned on.
        self.usesFlatTheme = Application.readSetting(
            "Redesign", "usesFlatTheme", "true") == "true"
        self.usesBorderlessToolbar = Application.readSetting(
            "Redesign", "usesBorderlessToolbar", "true") == "true"
        self.usesThinDocumentTabs = Application.readSetting(
            "Redesign", "usesThinDocumentTabs", "true") == "true"
        self.usesNuToolbox = Application.readSetting(
            "Redesign", "usesNuToolbox", "true") == "true"
        self.usesNuToolOptions = Application.readSetting(
            "Redesign", "usesNuToolOptions", "true") == "true"

        self.usesCanvasSync = Application.readSetting("Redesign", "usesCanvasSync", "true") == "true"
        self.hideDockerTitleBars = Application.readSetting("Redesign", "hideDockerTitleBars", "false") == "true"
        self.allowDockerDocking = Application.readSetting("Redesign", "allowDockerDocking", "true") == "true"

        # Colours now come from Krita's active theme, not from the plugin.
        variables.load_theme_from_palette()

        # Style options (colour independent) are cheap to load and let the
        # floating tools be styled correctly while they are being built.
        radius_preset = Application.readSetting("Redesign", "radiusPreset", "标准极简 (8px)")
        scrollbar_preset = Application.readSetting("Redesign", "scrollbarPreset", "极细 Slim (6px)")
        nu_opacity = Application.readSetting("Redesign", "nuOpacity", "90")
        custom_qss = Application.readSetting("Redesign", "customQSS", "")
        rounded_rows = Application.readSetting("Redesign", "roundedLayerRows", "true") == "true"
        try:
            nu_opacity = int(nu_opacity)
        except (TypeError, ValueError):
            nu_opacity = 90

        variables.apply_style_settings(
            radius=variables.RADIUS_PRESETS.get(radius_preset, 8),
            scrollbar=variables.SCROLLBAR_PRESETS.get(scrollbar_preset, 6),
            opacity=nu_opacity,
            user_qss_text=custom_qss,
            rounded_rows=rounded_rows,
        )


    def cleanup(self):
        self._detachRoundedRows()
        if self.timer:
            self.timer.stop()
        app = QApplication.instance()
        if app is not None:
            try:
                app.paletteChanged.disconnect(self._onPaletteChanged)
            except (AttributeError, TypeError, RuntimeError):
                pass
            try:
                app.focusChanged.disconnect(self._onFocusChanged)
            except (AttributeError, TypeError, RuntimeError):
                pass

    # -------------------------------------------------------------- status bar
    # QStatusBar::reformat() always adds 3px above and 2px below its row.
    # 18px was too tight for Krita's default status font (the descenders of
    # "g", "度" were cut), so the row gets 20px.
    # Minimum row height; the real row grows with the UI font so a larger
    # font size cannot push descenders outside the bar.
    STATUS_ROW_HEIGHT = 20
    # QStatusBar::reformat() adds a fixed 3px above and 2px below the row.
    STATUS_BAR_PADDING = 5

    def _compactStatusBar(self, bar):
        """Pin the bar to a compact height that still fits its font.

        Capping the bar alone clips whatever is taller than the row, so the
        children are capped as well: Krita's squeezed labels report a 26px
        minimum while drawing ~11px of text, and the rotation gauge pins
        itself to 21px.
        """
        try:
            # 17px metrics at the default font give 20px, i.e. the measured
            # minimum; a larger UI font grows the row instead of clipping.
            row = max(self.STATUS_ROW_HEIGHT, bar.fontMetrics().height() + 3)
            bar.setContentsMargins(0, 0, 0, 0)
            bar.setSizeGripEnabled(False)
            layout = bar.layout()
            if layout is not None:
                layout.setContentsMargins(0, 0, 0, 0)
                layout.setSpacing(6)
            for child in bar.findChildren(QWidget):
                try:
                    name = child.objectName()
                    kind = child.metaObject().className()
                    if name in ("statsBarStatusLabel", "statsBarProfileLabel") \
                            or kind in ("KisProgressWidget", "KoProgressBar") \
                            or kind in ("KisAngleGauge", "KisAngleSelectorSpinBox",
                                        "QToolButton", "QPushButton"):
                        child.setMinimumHeight(0)
                        child.setMaximumHeight(row)
                except (RuntimeError, AttributeError):
                    continue
            bar.setMaximumHeight(row + self.STATUS_BAR_PADDING)
        except (RuntimeError, AttributeError):
            pass

    def updateDocEditTime(self):
        try:
            if not self.statusTimeLabel:
                return
            doc = Application.activeDocument()
            if not doc:
                self.statusTimeLabel.setText("总编辑时长: --:--:--")
                return

            total_sec = 0
            try:
                info_xml = doc.documentInfo()
                if info_xml:
                    root = ET.fromstring(info_xml)
                    for elem in root.iter():
                        if elem.tag.endswith("editing-time"):
                            try:
                                total_sec = int(elem.text)
                            except (ValueError, TypeError):
                                total_sec = 0
                            break
            except Exception:
                total_sec = 0

            h = total_sec // 3600
            m = (total_sec % 3600) // 60
            s = total_sec % 60
            self.statusTimeLabel.setText(f"总编辑时长: {h:02d}:{m:02d}:{s:02d}")
        except (RuntimeError, AttributeError):
            # The main window was re-created; a new label is attached by the
            # next createActions() call.
            self.statusTimeLabel = None
            self._status_parent_id = None

    # --------------------------------------------------------------- actions
    def _safe_create_action(self, window, name, text, menu=""):
        try:
            return window.createAction(name, text, menu)
        except Exception:
            for act in window.qwindow().actions():
                if act.objectName() == name:
                    return act
            return window.createAction(name, text, menu)

    # Krita re-creates its main window during start-up (and on workspace
    # changes).  A Krita Window wrapper captured earlier can therefore point
    # at a deleted C++ object -- always look the live one up again.
    def _liveWindows(self):
        windows = []
        try:
            active = Application.activeWindow()
            if active is not None:
                windows.append(active)
        except (RuntimeError, AttributeError):
            pass
        try:
            windows.extend(Application.windows() or [])
        except (RuntimeError, AttributeError):
            pass
        return windows

    def _getWindow(self):
        for window in self._liveWindows():
            try:
                if isDeleted(window):
                    continue
                qwin = window.qwindow()
                if qwin is not None and not isDeleted(qwin):
                    return window
            except (RuntimeError, AttributeError):
                continue
        return None

    def _getQWindow(self):
        window = self._getWindow()
        if window is None:
            return None
        try:
            qwin = window.qwindow()
            return None if isDeleted(qwin) else qwin
        except (RuntimeError, AttributeError):
            return None

    def createActions(self, window):
        self._loadSettings()
        try:
            qwin = window.qwindow()
        except (RuntimeError, AttributeError):
            # Window already gone; Krita will call us again for the live one.
            return
        qwin = window.qwindow()

        statusBar = qwin.statusBar()
        if statusBar:
            self._compactStatusBar(statusBar)
        if statusBar and (self.statusTimeLabel is None
                          or isDeleted(self.statusTimeLabel)
                          or self._status_parent_id != id(qwin)):
            label = QLabel("总编辑时长: --:--:--")
            label.setStyleSheet(
                f"color: #{variables.inactive_text_color}; font-size: 11px;"
                " padding: 0 10px; border: none;")
            statusBar.addPermanentWidget(label)
            self.statusTimeLabel = label
            self._status_parent_id = id(qwin)
            QTimer.singleShot(1200, self.updateDocEditTime)

        try:
            qwin.installEventFilter(self)
        except (RuntimeError, AttributeError):
            pass
        menu = qwin.menuBar().addMenu("Circle")

        action_settings = self._safe_create_action(window, "morandiSettings", "设置与外观微调...", "")
        action_settings.triggered.connect(self.openSettingsDialog)
        menu.addAction(action_settings)

        action_dock = self._safe_create_action(window, "dockerLock",
                                               "隐藏 Docker 标题栏", "")
        action_dock.setCheckable(True)
        action_dock.setChecked(self.hideDockerTitleBars)
        action_dock.toggled.connect(self._onDockerLockToggled)
        menu.addAction(action_dock)

        action_docking = self._safe_create_action(
            window, "dockerDocking", "允许 Docker 重新停靠", "")
        action_docking.setCheckable(True)
        action_docking.setChecked(self.allowDockerDocking)
        action_docking.toggled.connect(self._onDockingToggled)
        menu.addAction(action_docking)

        menu.addSeparator()

        actions = []
        actions.append(self._safe_create_action(window, "toolbarBorder", "无边框工具栏", ""))
        actions[0].setCheckable(True)
        actions[0].setChecked(self.usesBorderlessToolbar)

        actions.append(self._safe_create_action(window, "tabHeight", "细长文档标签", ""))
        actions[1].setCheckable(True)
        actions[1].setChecked(self.usesThinDocumentTabs)

        actions.append(self._safe_create_action(window, "flatTheme", "启用扁平外观", ""))
        actions[2].setCheckable(True)
        actions[2].setChecked(self.usesFlatTheme)

        actions.append(self._safe_create_action(window, "nuToolbox", "悬浮工具箱", ""))
        actions[3].setCheckable(True)
        actions[3].setChecked(self.usesNuToolbox)

        actions.append(self._safe_create_action(window, "nuToolOptions", "悬浮工具选项", ""))
        actions[4].setCheckable(True)

        if Application.readSetting("", "ToolOptionsInDocker", "false") == "true":
            actions[4].setChecked(self.usesNuToolOptions)

        for a in actions:
            menu.addAction(a)

        actions[0].toggled.connect(self.toolbarBorderToggled)
        actions[1].toggled.connect(self.tabHeightToggled)
        actions[2].toggled.connect(self.flatThemeToggled)
        actions[3].toggled.connect(self.nuToolboxToggled)
        actions[4].toggled.connect(self.nuToolOptionsToggled)

        if (self.usesNuToolOptions and Application.readSetting("", "ToolOptionsInDocker", "false") == "true"):
            self.ntTO = ntToolOptions(window)

        if self.usesNuToolbox:
            self.ntTB = ntToolBox(window)

        # Defer both the stylesheet and the slider masks: they are the two
        # expensive parts and must not block Krita's first paint.  Both look
        # the live main window up again when they run.
        QTimer.singleShot(STYLE_DELAY_MS, self._applyInitialStyle)
        QTimer.singleShot(STYLE_DELAY_MS + 60, self._installSliderRounding)

    def openSettingsDialog(self):
        qwin = self._getQWindow()
        if qwin is None:
            return
        dlg = MorandiSettingsDialog(qwin, self)
        exec_dialog(dlg)

    # ---------------------------------------------------------------- toggles
    def toolbarBorderToggled(self, toggled):
        Application.writeSetting("Redesign", "usesBorderlessToolbar", str(toggled).lower())
        self.usesBorderlessToolbar = toggled
        self.rebuildStyleSheet()

    def flatThemeToggled(self, toggled):
        Application.writeSetting("Redesign", "usesFlatTheme", str(toggled).lower())
        self.usesFlatTheme = toggled
        self.rebuildStyleSheet()

    def tabHeightToggled(self, toggled):
        Application.writeSetting("Redesign", "usesThinDocumentTabs", str(toggled).lower())
        self.usesThinDocumentTabs = toggled
        self.rebuildStyleSheet()

    def nuToolboxToggled(self, toggled):
        Application.writeSetting("Redesign", "usesNuToolbox", str(toggled).lower())
        self.usesNuToolbox = toggled

        window = self._getWindow()
        if window is None:
            return

        if toggled:
            self.ntTB = ntToolBox(window)
            self.ntTB.pad.show()
            self.ntTB.updateStyleSheet()
        elif self.ntTB:
            self.ntTB.close()
            self.ntTB = None

    def nuToolOptionsToggled(self, toggled):
        if Application.readSetting("", "ToolOptionsInDocker", "false") == "true":
            Application.writeSetting("Redesign", "usesNuToolOptions", str(toggled).lower())
            self.usesNuToolOptions = toggled

            window = self._getWindow()
            if window is None:
                return

            if toggled:
                self.ntTO = ntToolOptions(window)
                self.ntTO.pad.show()
                self.ntTO.updateStyleSheet()
            elif self.ntTO:
                self.ntTO.close()
                self.ntTO = None
        else:
            msg = QMessageBox()
            msg.setText("悬浮工具选项功能需要将工具选项位置设置为'停靠区内'。\n\n" +
                        "您可以在 设置 -> 配置 Krita... -> 常规 -> 工具 -> 工具选项位置 中更改。" +
                        "更改完成后，请重启 Krita。")
            exec_dialog(msg)

    # --------------------------------------------------------------- theming
    def _onPaletteChanged(self, palette):
        if self._suspend_style:
            return
        if variables.load_theme_from_palette(palette):
            self._style_timer.start(STYLE_DEBOUNCE_MS)

    def _applyDeferredStyle(self):
        self.rebuildStyleSheet()

    def _applyInitialStyle(self):
        qwin = self._getQWindow()
        if qwin is None:
            if self._style_retries < 20:
                self._style_retries += 1
                QTimer.singleShot(250, self._applyInitialStyle)
            return
        self._style_retries = 0
        variables.load_theme_from_palette()
        self.rebuildStyleSheet(qwin)
        self._applyDockerLock(qwin)

    def _installSliderRounding(self):
        qwin = self._getQWindow()
        if qwin is None:
            if self._rounding_retries < 20:
                self._rounding_retries += 1
                QTimer.singleShot(250, self._installSliderRounding)
            return
        self._rounding_retries = 0

        if self._slider_rounder is None:
            self._slider_rounder = SliderRounder(self)

        self._scanWindowSliders(qwin)

        # Dockers and workspaces can create their sliders slightly later.
        QTimer.singleShot(1200, self._rescanMainWindow)
        QTimer.singleShot(4000, self._rescanMainWindow)

        # New dialogs (fill layer, brush settings, ...) get scanned when they
        # take focus.  This avoids the very costly application-wide event
        # filter the previous version installed.
        app = QApplication.instance()
        if app is not None and not self._focus_connected:
            try:
                app.focusChanged.connect(self._onFocusChanged)
                self._focus_connected = True
            except (AttributeError, TypeError):
                pass

        # Krita may finish applying its palette a little after plugins load.
        QTimer.singleShot(3000, self._refreshPaletteOnce)

    def _refreshPaletteOnce(self):
        if variables.load_theme_from_palette():
            self.rebuildStyleSheet()

    def _rescanMainWindow(self):
        qwin = self._getQWindow()
        if self._slider_rounder is None or qwin is None:
            return
        self._slider_rounder.installAll(qwin)
        self._applyRoundedRows(qwin)

    def _onFocusChanged(self, old, new):
        if new is None or self._slider_rounder is None:
            return
        try:
            window = new.window()
        except (RuntimeError, AttributeError):
            return
        self._scanWindowSliders(window)

    def _scanWindowSliders(self, window):
        if window is None or self._slider_rounder is None:
            return
        for ref in self._scanned_windows:
            if ref() is window:
                return
        try:
            self._scanned_windows.append(weakref.ref(window))
        except TypeError:
            return
        self._slider_rounder.installAll(window)

    # ------------------------------------------------------ rounded layer rows
    def _detachRoundedRows(self):
        for view, wrapper in self._row_entries:
            try:
                if isDeleted(view):
                    continue
                if view.itemDelegate() is wrapper or getattr(view, "_morandiRowDelegate", None) is wrapper:
                    view.setItemDelegate(wrapper.original())
                view._morandiRowDelegate = None
            except (RuntimeError, AttributeError):
                pass
        self._row_entries = []

    def _applyRoundedRows(self, qwin):
        if qwin is None:
            return
        if not getattr(variables, "enable_rounded_rows", True):
            self._detachRoundedRows()
            return

        self._row_entries = [(view, wrapper) for view, wrapper in self._row_entries
                             if not isDeleted(view)]
        radius = getattr(variables, "border_radius", 8)

        try:
            app = QApplication.instance()
            # Layer dockers can be floating top-level windows, so scan every
            # widget instead of only the main window's children.
            widgets = app.allWidgets() if app is not None else qwin.findChildren(QWidget)
        except RuntimeError:
            return

        for widget in widgets:
            try:
                view_name = widget.metaObject().className()
            except (RuntimeError, AttributeError):
                continue
            if view_name not in ("KisNodeView", "NodeView"):
                continue

            existing = getattr(widget, "_morandiRowDelegate", None)
            if existing is not None and not isDeleted(existing):
                try:
                    if widget.itemDelegate() is existing:
                        existing.setRadius(radius)
                        continue
                except (RuntimeError, AttributeError):
                    continue
                widget._morandiRowDelegate = None

            try:
                current = widget.itemDelegate()
                current_name = current.metaObject().className() if current is not None else ""
            except (RuntimeError, AttributeError):
                continue
            # Another layer-panel plugin owns the delegate: leave it alone.
            if current_name not in ("NodeDelegate", "KisNodeDelegate"):
                continue
            if current is None or isDeleted(current):
                continue

            try:
                wrapper = RoundedRowDelegate(current, widget, radius)
                widget.setItemDelegate(wrapper)
            except RuntimeError:
                continue
            widget._morandiRowDelegate = wrapper
            self._row_entries.append((widget, wrapper))

    def _tuneWelcomePage(self, qwin):
        if qwin is None:
            return
        try:
            views = qwin.findChildren(QAbstractItemView)
        except RuntimeError:
            return
        self._welcome_views = [v for v in self._welcome_views
                               if not isDeleted(v)]
        self._welcome_frames = [w for w in self._welcome_frames
                                if not isDeleted(w)]
        for name, cls_name in (("recentDocsStackedWidget", "QStackedWidget"),
                               ("newsFrame", "QFrame")):
            try:
                frame = qwin.findChild(QWidget, name)
            except (RuntimeError, AttributeError):
                frame = None
            if frame is None or any(w is frame for w in self._welcome_frames):
                continue
            try:
                layout = frame.layout()
                if layout is not None:
                    layout.setContentsMargins(8, 8, 8, 8)
                frame.setStyleSheet(
                    f"{cls_name}#{name} {{ border: 1px solid "
                    f"#{variables.inactive_text_color}; border-radius: 14px;"
                    " background-color: transparent; }")
                self._welcome_frames.append(frame)
            except (RuntimeError, AttributeError):
                continue
        for view in views:
            if any(v is view for v in self._welcome_views):
                continue
            parent = view.parentWidget()
            depth = 0
            is_welcome = False
            while parent is not None and depth < 6:
                try:
                    if "Welcome" in parent.metaObject().className():
                        is_welcome = True
                        break
                except (RuntimeError, AttributeError):
                    break
                parent = parent.parentWidget()
                depth += 1
            if not is_welcome:
                continue
            try:
                view.setMouseTracking(True)
                view.viewport().setMouseTracking(True)
                view.viewport().installEventFilter(self)
                palette = view.palette()
                palette.setColor(Palette_Highlight,
                                 QColor("#" + variables.highlight).lighter(120))
                view.setPalette(palette)
                self._welcome_views.append(view)
            except (RuntimeError, AttributeError):
                continue

    def eventFilter(self, obj, event):
        if event.type() == Event_ChildAdded:
            try:
                child = event.child()
                if isinstance(child, QDockWidget):
                    self._registerDock(child)
                    self._updateDock(child)
            except (RuntimeError, AttributeError):
                pass
        for view in list(self._welcome_views):
            try:
                if obj is not view.viewport():
                    continue
                if event.type() == Event_MouseMove:
                    index = view.indexAt(event.pos())
                    view.viewport().setCursor(
                        Cursor_PointingHand if index.isValid() else Cursor_Arrow)
                elif event.type() == Event_Leave:
                    view.viewport().setCursor(Cursor_Arrow)
            except (RuntimeError, AttributeError):
                continue
        return False

    def _onDockerLockToggled(self, checked):
        self.hideDockerTitleBars = bool(checked)
        Application.writeSetting("Redesign", "hideDockerTitleBars",
                                 "true" if checked else "false")
        self._applyDockerLock()

    def _isTimelineDock(self, dock):
        try:
            title = str(dock.windowTitle() or "")
            obj = str(dock.objectName() or "")
        except (RuntimeError, AttributeError):
            return True
        text = (title + " " + obj).lower()
        return "timeline" in text or "时间轴" in text

    def _registerDock(self, dock):
        dock_id = id(dock)
        if dock_id in self._dock_ids:
            return
        self._dock_ids.add(dock_id)
        try:
            dock.topLevelChanged.connect(
                lambda _floating, d=dock: self._onDockStateChanged(d))
            dock.destroyed.connect(
                lambda _obj=None, i=dock_id: self._forgetDock(i))
        except (RuntimeError, AttributeError):
            pass

    def _forgetDock(self, dock_id):
        self._dock_ids.discard(dock_id)
        self._dock_originals.pop(dock_id, None)

    def _applyDockerLock(self, qwin=None):
        if qwin is None:
            qwin = self._getQWindow()
        if qwin is None:
            return
        try:
            docks = qwin.findChildren(QDockWidget)
        except RuntimeError:
            return
        for dock in docks:
            self._registerDock(dock)
            self._updateDock(dock)
            self._applyDockArea(dock)

    def _updateDock(self, dock):
        try:
            if (self.hideDockerTitleBars and not dock.isFloating()
                    and not self._isTimelineDock(dock)):
                dock_id = id(dock)
                if dock_id not in self._dock_originals:
                    self._dock_originals[dock_id] = dock.titleBarWidget()
                dock.setTitleBarWidget(QWidget())
            else:
                dock_id = id(dock)
                if dock_id in self._dock_originals:
                    dock.setTitleBarWidget(self._dock_originals.pop(dock_id))
        except (RuntimeError, AttributeError):
            pass

    def _onDockingToggled(self, checked):
        self.allowDockerDocking = bool(checked)
        Application.writeSetting("Redesign", "allowDockerDocking",
                                 "true" if checked else "false")
        qwin = self._getQWindow()
        if qwin is None:
            return
        try:
            for dock in qwin.findChildren(QDockWidget):
                self._applyDockArea(dock)
        except RuntimeError:
            pass

    def _onDockStateChanged(self, dock):
        self._updateDock(dock)
        self._applyDockArea(dock)

    def _applyDockArea(self, dock):
        try:
            if not dock.isFloating():
                return
            # Krita's docking toggle only changes where a floating docker may
            # be dropped; docked dockers are untouched.
            if self.allowDockerDocking:
                dock.setAllowedAreas(Qt.AllDockWidgetAreas)
            else:
                dock.setAllowedAreas(Qt.NoDockWidgetArea)
        except (RuntimeError, AttributeError):
            pass

    def _composeStyleSheet(self):
        full_style_sheet = ""

        if self.usesFlatTheme:
            full_style_sheet += f"\n {variables.scrollbar_css} \n"
            full_style_sheet += f"\n {variables.flat_dock_style} \n"
            full_style_sheet += f"\n {variables.flat_button_style} \n"
            full_style_sheet += f"\n {variables.flat_main_window_style} \n"
            full_style_sheet += f"\n {variables.flat_menu_bar_style} \n"
            full_style_sheet += f"\n {variables.flat_combo_box_style} \n"
            full_style_sheet += f"\n {variables.flat_status_bar_style} \n"
            full_style_sheet += f"\n {variables.flat_tree_view_style} \n"
            full_style_sheet += f"\n {variables.flat_layer_docker_style} \n"
            if variables.custom_qss_style:
                full_style_sheet += f"\n {variables.custom_qss_style} \n"

        if self.usesCanvasSync:
            full_style_sheet += f"\n {variables.canvas_sync_style} \n"

        if self.usesFlatTheme:
            full_style_sheet += f"\n {variables.flat_toolbar_style} \n"
        elif self.usesBorderlessToolbar:
            full_style_sheet += f"\n {variables.no_borders_style} \n"

        # Animation timeline exemption (must come after the generic rules).
        full_style_sheet += f"\n {variables.timeline_exempt_style} \n"
        return full_style_sheet

    def rebuildStyleSheet(self, window=None):
        app = QApplication.instance()
        if isDeleted(window):
            window = self._getQWindow()
        if window is None:
            return False

        variables.buildFlatTheme()
        full_style_sheet = self._composeStyleSheet()
        self._app_qss = full_style_sheet

        if self.statusTimeLabel is not None and not isDeleted(self.statusTimeLabel):
            try:
                self.statusTimeLabel.setStyleSheet(
                    f"color: #{variables.inactive_text_color}; font-size: 11px;"
                    " padding: 0 10px; border: none;")
            except RuntimeError:
                self.statusTimeLabel = None

        # The application-wide sheet is what covers popups and dialogs; the
        # window-level one keeps Krita's own per-window styling consistent.
        self._detachRoundedRows()
        try:
            self._suspend_style = True
            try:
                if app is not None:
                    app.setStyleSheet(full_style_sheet)
                window.setStyleSheet(full_style_sheet)
            finally:
                self._suspend_style = False

            overview = window.findChild(QWidget, 'OverviewDocker')
            overview_style = f"\n {variables.flat_overview_docker_style} \n" if self.usesFlatTheme else ""
            if overview:
                overview.setStyleSheet(overview_style)

            canvas_style_sheet = ""
            if self.usesFlatTheme:
                canvas_style_sheet += f"\n {variables.flat_tab_base_style} \n"
                if self.usesThinDocumentTabs:
                    canvas_style_sheet += f"\n {variables.flat_tab_small_style} \n"
                else:
                    canvas_style_sheet += f"\n {variables.flat_tab_big_style} \n"
            elif self.usesThinDocumentTabs:
                canvas_style_sheet += f"\n {variables.small_tab_style} \n"

            canvas = window.centralWidget()
            if canvas:
                canvas.setStyleSheet(canvas_style_sheet)

            try:
                if self.usesNuToolOptions and self.ntTO:
                    self.ntTO.updateStyleSheet()
                if self.usesNuToolbox and self.ntTB:
                    self.ntTB.updateStyleSheet()
            except RuntimeError:
                # Floating tools belonging to a window Krita already replaced.
                self.ntTO = None
                self.ntTB = None

            if self._slider_rounder is not None:
                self._slider_rounder.refresh()
            self._applyRoundedRows(window)
            self._tuneWelcomePage(window)
            self._applyDockerLock(window)
            return True
        except RuntimeError:
            # Main window vanished while styling it; the next deferred call
            # picks up the replacement window.
            return False


Krita.instance().addExtension(Redesign(Krita.instance()))
