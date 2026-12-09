# SPDX-License-Identifier: GPL-3.0-or-later
# Circle -- rounded, palette-driven flat theme for Krita.
# Based on Krita UI Redesign (C) 2020 Kapyia, Pedro Reis and
# Krita Morandi UI (C) 2026 LanRhyme; modifications (C) 2026 PEnGora.
# Distributed under the GNU GPL v3 or later; see LICENSE.

"""Rounded row highlight for Krita's layer view.

Krita's ``NodeDelegate`` paints the selection with
``style->drawPrimitive(PE_PanelItemViewItem)`` once per column, so a QSS
``::item`` border-radius does not produce a rounded row.

A QProxyStyle would be the obvious hook, but Qt transfers ownership of the
base style to QProxyStyle -- wrapping a widget's live style would delete a
style Qt still owns.  Instead we wrap the view's item delegate:

* the left-most column paints one rounded rectangle across the whole row;
* the original delegate still paints every thumbnail, label and icon, but
  with the selected/hovered state cleared so it does not repaint a square
  background over our rounded one;
* editor events and signals are forwarded to the original delegate.

Only the layer view gets the wrapper; nothing global changes.
"""

from .qt_compat import *
from . import variables

# KisNodeModel::ColorLabelIndexRole == Qt::UserRole + 7
COLOR_LABEL_ROLE = Qt_UserRole + 7

# Same Morandi label palette the QSS uses for the left border.
LABEL_COLORS = {
    1: "7f9bb0",
    2: "7b9c90",
    3: "bda572",
    4: "c88a75",
    5: "a67c6d",
    6: "ba6b6c",
    7: "8c829e",
    8: "858580",
}


def _blend(color_a, color_b, t):
    """Blend two QColors; t=0 -> a, t=1 -> b."""
    return QColor(
        int(round(color_a.red() + (color_b.red() - color_a.red()) * t)),
        int(round(color_a.green() + (color_b.green() - color_a.green()) * t)),
        int(round(color_a.blue() + (color_b.blue() - color_a.blue()) * t)),
    )


def _saturate(color, saturation_factor=2.0, value_factor=1.15):
    """Same hue as *color*, but more saturated, for a vivid highlight."""
    h, s, v, a = color.getHsv()
    if h < 0:
        return color
    return QColor.fromHsv(
        h,
        min(255, int(round(s * saturation_factor))),
        min(255, int(round(v * value_factor))),
        a,
    )

class RoundedRowDelegate(QStyledItemDelegate):

    def __init__(self, original, view, radius=8):
        super().__init__(view)
        self._original = original
        self._view = view
        self._radius = max(0, int(radius))
        try:
            original.commitData.connect(self.commitData)
            original.closeEditor.connect(self.closeEditor)
        except (AttributeError, TypeError):
            pass
    def original(self):
        return self._original

    def setRadius(self, radius):
        self._radius = max(0, int(radius))

    # -- painting -----------------------------------------------------------
    def paint(self, painter, option, index):
        selected = bool(option.state & QStyle_State_Selected)
        if not selected:
            # The visibility column does not always carry State_Selected, so
            # ask the selection model as well.  This is what lets the rounded
            # highlight reach across the eye-icon column.
            try:
                model = self._view.selectionModel()
                if model is not None:
                    selected = model.isRowSelected(index.row(), index.parent())
            except (RuntimeError, AttributeError):
                selected = False
        hovered = bool(option.state & QStyle_State_MouseOver)

        label_index = 0
        try:
            label_index = int(index.data(COLOR_LABEL_ROLE))
        except (TypeError, ValueError, RuntimeError):
            label_index = 0

        if selected or hovered:
            try:
                painter.save()
                painter.setClipRect(option.rect)
                self._drawRow(painter, option, selected, hovered, label_index)
                painter.restore()
            except Exception:
                try:
                    painter.restore()
                except Exception:
                    pass
                self._original.paint(painter, option, index)
                return

            clean = QStyleOptionViewItem(option)
            try:
                if selected:
                    clean.state |= QStyle_State_Selected
                else:
                    clean.state &= ~QStyle_State_Selected
                transparent = QColor(0, 0, 0, 0)
                clean.palette.setColor(Palette_Highlight, transparent)
                clean.palette.setColor(Palette_AlternateBase, transparent)
            except (AttributeError, RuntimeError):
                pass
            self._original.paint(painter, clean, index)
            if hovered:
                # Draw the hover outline after the original delegate so the
                # layer's native hover/label tint cannot cover it.
                painter.save()
                painter.setClipRect(option.rect)
                self._drawHoverOutline(painter, option)
                painter.restore()
            return

        self._original.paint(painter, option, index)

    def _drawRow(self, painter, option, selected, hovered, label_index=0):
        radius = min(self._radius, max(0, option.rect.height() // 2))
        if radius <= 0:
            return
        try:
            width = self._view.viewport().width()
        except (RuntimeError, AttributeError):
            width = option.rect.right()

        palette = option.palette
        if selected:
            label_hex = LABEL_COLORS.get(label_index)
            if label_hex:
                # Same hue family as the layer's colour label, but more
                # saturated so it reads as a highlight instead of a tint.
                # The sage green label is the least saturated of the set, so
                # it gets a stronger boost to stay visibly green.
                base = QColor("#" + label_hex)
                if label_index == 2:
                    color = _saturate(base, 3.0, 1.12)
                else:
                    color = _saturate(base)
            else:
                color = palette.highlight().color()
        else:
            base = palette.base().color()
            alternate = palette.alternateBase().color()
            color = alternate if alternate != base else base.lighter(112)
            color.setAlpha(110)

        rect = QRectF(2.0, option.rect.y() + 1.0,
                      max(0.0, width - 4.0),
                      max(0.0, option.rect.height() - 2.0))
        painter.setRenderHint(QPainter.Antialiasing, True)
        if selected:
            painter.setPen(Qt_NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(rect, float(radius), float(radius))

    def _drawHoverOutline(self, painter, option):
        try:
            width = self._view.viewport().width()
        except (RuntimeError, AttributeError):
            width = option.rect.right()
        radius = min(self._radius, max(0, option.rect.height() // 2))
        rect = QRectF(2.0, option.rect.y() + 1.0,
                      max(0.0, width - 4.0),
                      max(0.0, option.rect.height() - 2.0))
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setBrush(QBrush(QColor(0, 0, 0, 0)))
        painter.setPen(QPen(option.palette.highlight().color(), 1.6))
        painter.drawRoundedRect(rect.adjusted(0.8, 0.8, -0.8, -0.8),
                                float(radius), float(radius))

    # -- forwarding ---------------------------------------------------------
    def sizeHint(self, option, index):
        return self._original.sizeHint(option, index)

    def editorEvent(self, event, model, option, index):
        return self._original.editorEvent(event, model, option, index)

    def createEditor(self, parent, option, index):
        return self._original.createEditor(parent, option, index)

    def setEditorData(self, editor, index):
        return self._original.setEditorData(editor, index)

    def setModelData(self, editor, model, index):
        return self._original.setModelData(editor, model, index)

    def updateEditorGeometry(self, editor, option, index):
        return self._original.updateEditorGeometry(editor, option, index)

    def helpEvent(self, event, view, option, index):
        return self._original.helpEvent(event, view, option, index)
