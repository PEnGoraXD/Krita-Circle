# SPDX-License-Identifier: GPL-3.0-or-later
# Circle -- rounded, palette-driven flat theme for Krita.
# Based on Krita UI Redesign (C) 2020 Kapyia, Pedro Reis and
# Krita Morandi UI (C) 2026 LanRhyme; modifications (C) 2026 PEnGora.
# Distributed under the GNU GPL v3 or later; see LICENSE.

"""Antialiased rounded corners for Krita's custom-painted slider bars.

Krita's ``KisSliderSpinBox`` / ``KisDoubleSliderSpinBox`` paint their progress
bar with ``QPainter`` inside an internal ``QLineEdit``, so stylesheet
``border-radius`` never reaches that bar.  The previous version clipped the
line edit with a widget mask, which is 1-bit and therefore visibly jagged.

This version leaves painting and the value-to-position mapping completely
untouched and simply paints four antialiased corner "cut-outs" in the field's
background colour on top of the line edit.  Result: smooth rounded corners,
while the fill still ends exactly where Krita draws it.
"""

from .qt_compat import *
from . import variables

_SLIDER_CLASS_NAMES = (
    "KisSliderSpinBox",
    "KisDoubleSliderSpinBox",
)


def isSliderWidget(widget):
    """True if *widget* looks like one of Krita's slider spin boxes."""
    try:
        name = widget.metaObject().className()
    except (AttributeError, RuntimeError):
        return False

    if name in _SLIDER_CLASS_NAMES:
        return True
    return name.startswith("Kis") and "SliderSpinBox" in name


class _CornerOverlay(QWidget):
    """Transparent child that erases the square corners of the fill."""

    def __init__(self, line_edit):
        super().__init__(line_edit)
        self.setAttribute(WA_TransparentForMouseEvents)
        self.setAttribute(WA_NoSystemBackground)
        self.setGeometry(line_edit.rect())
        self.raise_()
        self.show()

    def sync(self):
        parent = self.parentWidget()
        if parent is None or isDeleted(parent):
            return
        if self.geometry() != parent.rect():
            self.setGeometry(parent.rect())
        self.raise_()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        # When the main window is inactive, dim the whole slider field.  This
        # is a repaint-only change: no stylesheet rebuild, so other themes are
        # not slowed down.
        try:
            inactive = not self.window().isActiveWindow()
        except (RuntimeError, AttributeError):
            inactive = False
        if inactive:
            painter.fillRect(self.rect(), QColor(0, 0, 0, 42))
            return

        radius = variables.slider_fill_radius()
        if radius <= 0:
            return
        rect = QRectF(self.rect())
        outer = QPainterPath()
        outer.addRect(rect)
        inner = QPainterPath()
        inner.addRoundedRect(rect, float(radius), float(radius))
        painter.fillPath(outer.subtracted(inner), QColor("#" + variables.alternate))


class SliderRounder(QObject):
    """Event filter that keeps the corner overlays in sync."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._entries = []  # [(line_edit, overlay)]

    def installAll(self, root):
        if root is None:
            return
        try:
            candidates = root.findChildren(QWidget)
        except (RuntimeError, AttributeError):
            return
        for widget in candidates:
            if isSliderWidget(widget):
                self.install(widget)

    def install(self, widget):
        try:
            line_edit = widget.findChild(QLineEdit)
        except (RuntimeError, AttributeError):
            return
        if line_edit is None or isDeleted(line_edit):
            return
        if line_edit.property("morandiRoundedSlider"):
            return

        line_edit.setProperty("morandiRoundedSlider", True)
        overlay = _CornerOverlay(line_edit)
        line_edit.installEventFilter(self)
        self._entries.append((line_edit, overlay))
        overlay.sync()

    def eventFilter(self, obj, event):
        event_type = event.type()
        if event_type == Event_Resize or event_type == Event_Show:
            self._syncFor(obj)
        elif event_type == Event_Paint:
            overlay = self._overlayFor(obj)
            if overlay is not None:
                overlay.raise_()
                overlay.update()
        return False

    def refresh(self):
        """Re-apply after a theme or radius change."""
        alive = []
        for line_edit, overlay in self._entries:
            try:
                if isDeleted(line_edit) or isDeleted(overlay):
                    continue
                overlay.sync()
                alive.append((line_edit, overlay))
            except RuntimeError:
                continue
        self._entries = alive

    def _overlayFor(self, line_edit):
        for entry_line_edit, overlay in self._entries:
            if entry_line_edit is line_edit:
                return overlay
        return None

    def _syncFor(self, line_edit):
        overlay = self._overlayFor(line_edit)
        if overlay is not None:
            overlay.sync()
