# SPDX-License-Identifier: GPL-3.0-or-later
# Circle -- rounded, palette-driven flat theme for Krita.
# Based on Krita UI Redesign (C) 2020 Kapyia, Pedro Reis and
# Krita Morandi UI (C) 2026 LanRhyme; modifications (C) 2026 PEnGora.
# Distributed under the GNU GPL v3 or later; see LICENSE.

"""Small compatibility layer so the plugin runs on PyQt5 (Krita 5.x) and
PyQt6 (Krita 6.x) without branching everywhere else.
"""

try:
    from PyQt6.QtCore import (Qt, QObject, QEvent, QPoint, QPointF, QSize, QTimer,
                              QRect, QRectF, QStandardPaths)
    from PyQt6.QtGui import QPalette, QColor, QPainter, QPainterPath, QRegion, QPen, QBrush, QIcon, QPixmap, QImage
    from PyQt6.QtWidgets import (QWidget, QAbstractItemView, QVBoxLayout, QHBoxLayout, QFormLayout, QGridLayout, QScrollArea,
                                 QToolButton, QPushButton, QLabel, QComboBox, QColorDialog,
                                 QCheckBox, QSlider, QGroupBox, QSpinBox, QFileDialog, QTabWidget,
                                 QLineEdit, QPlainTextEdit, QSizePolicy, QMdiArea, QDockWidget, QMessageBox, QApplication,
                                 QStyleOption, QStyleOptionViewItem, QStylePainter, QStyle, QProxyStyle, QStyledItemDelegate, QDialog,
                                 QMenu, QStackedWidget)

    # Enums PyQt6
    MouseButton_LeftButton = Qt.MouseButton.LeftButton
    ToolButtonIconOnly = Qt.ToolButtonStyle.ToolButtonIconOnly
    FocusPolicy_NoFocus = Qt.FocusPolicy.NoFocus
    WindowType_Tool = Qt.WindowType.Tool
    WindowType_FramelessWindowHint = Qt.WindowType.FramelessWindowHint
    WindowType_WindowStaysOnTopHint = Qt.WindowType.WindowStaysOnTopHint
    AlignmentFlag_AlignRight = Qt.AlignmentFlag.AlignRight
    AlignmentFlag_AlignVCenter = Qt.AlignmentFlag.AlignVCenter
    AlignmentFlag_AlignCenter = Qt.AlignmentFlag.AlignCenter
    Orientation_Horizontal = Qt.Orientation.Horizontal
    Orientation_Vertical = Qt.Orientation.Vertical
    ColorRole_WindowText = QPalette.ColorRole.WindowText
    QStyle_PE_Widget = QStyle.PrimitiveElement.PE_Widget

    if not hasattr(QDialog, 'exec_'):
        QDialog.exec_ = QDialog.exec
    if not hasattr(QMessageBox, 'exec_'):
        QMessageBox.exec_ = QMessageBox.exec

except ImportError:
    from PyQt5.QtCore import (Qt, QObject, QEvent, QPoint, QPointF, QSize, QTimer,
                              QRect, QRectF, QStandardPaths)
    from PyQt5.QtGui import QPalette, QColor, QPainter, QPainterPath, QRegion, QPen, QBrush, QIcon, QPixmap, QImage
    from PyQt5.QtWidgets import (QWidget, QAbstractItemView, QVBoxLayout, QHBoxLayout, QFormLayout, QGridLayout, QScrollArea,
                                 QToolButton, QPushButton, QLabel, QComboBox, QColorDialog,
                                 QCheckBox, QSlider, QGroupBox, QSpinBox, QFileDialog, QTabWidget,
                                 QLineEdit, QPlainTextEdit, QSizePolicy, QMdiArea, QDockWidget, QMessageBox, QApplication,
                                 QStyleOption, QStyleOptionViewItem, QStylePainter, QStyle, QProxyStyle, QStyledItemDelegate, QDialog,
                                 QMenu, QStackedWidget)

    # Enums PyQt5
    MouseButton_LeftButton = Qt.LeftButton
    ToolButtonIconOnly = Qt.ToolButtonIconOnly
    FocusPolicy_NoFocus = Qt.NoFocus
    WindowType_Tool = Qt.Tool
    WindowType_FramelessWindowHint = Qt.FramelessWindowHint
    WindowType_WindowStaysOnTopHint = Qt.WindowStaysOnTopHint
    AlignmentFlag_AlignRight = Qt.AlignRight
    AlignmentFlag_AlignVCenter = Qt.AlignVCenter
    AlignmentFlag_AlignCenter = Qt.AlignCenter
    Orientation_Horizontal = Qt.Horizontal
    Orientation_Vertical = Qt.Vertical
    ColorRole_WindowText = QPalette.WindowText
    QStyle_PE_Widget = QStyle.PE_Widget


def _enum_value(owner, scoped_attr, name):
    """Fetch an enum member for both scoped (PyQt6) and unscoped (PyQt5) APIs.

    *scoped_attr* is resolved lazily so importing this module never touches an
    attribute that only exists in one of the two bindings.
    """
    value = getattr(owner, name, None)
    if value is not None:
        return value
    scoped = getattr(owner, scoped_attr, None)
    if scoped is not None:
        return getattr(scoped, name)
    raise AttributeError(f"{owner!r} has no enum member {name!r}")


# QEvent values -------------------------------------------------------------
Event_Show = _enum_value(QEvent, "Type", "Show")
Event_FocusIn = _enum_value(QEvent, "Type", "FocusIn")
Event_FocusOut = _enum_value(QEvent, "Type", "FocusOut")
Event_Resize = _enum_value(QEvent, "Type", "Resize")
Event_Move = _enum_value(QEvent, "Type", "Move")
Event_Polish = _enum_value(QEvent, "Type", "Polish")
Event_Paint = _enum_value(QEvent, "Type", "Paint")
Event_WindowActivate = _enum_value(QEvent, "Type", "WindowActivate")
Event_ChildPolished = _enum_value(QEvent, "Type", "ChildPolished")
Event_ToolTip = _enum_value(QEvent, "Type", "ToolTip")
Event_MouseMove = _enum_value(QEvent, "Type", "MouseMove")
Event_ChildAdded = _enum_value(QEvent, "Type", "ChildAdded")
Event_Leave = _enum_value(QEvent, "Type", "Leave")

# Qt.WidgetAttribute values -------------------------------------------------
WA_DeleteOnClose = _enum_value(Qt, "WidgetAttribute", "WA_DeleteOnClose")
WA_TranslucentBackground = _enum_value(Qt, "WidgetAttribute", "WA_TranslucentBackground")
WA_StyledBackground = _enum_value(Qt, "WidgetAttribute", "WA_StyledBackground")
WA_TransparentForMouseEvents = _enum_value(Qt, "WidgetAttribute", "WA_TransparentForMouseEvents")
WA_NoSystemBackground = _enum_value(Qt, "WidgetAttribute", "WA_NoSystemBackground")

# Qt.ArrowType values -------------------------------------------------------
ArrowType_LeftArrow = _enum_value(Qt, "ArrowType", "LeftArrow")
ArrowType_RightArrow = _enum_value(Qt, "ArrowType", "RightArrow")

# QSizePolicy values --------------------------------------------------------
SizePolicy_Expanding = _enum_value(QSizePolicy, "Policy", "Expanding")
SizePolicy_Maximum = _enum_value(QSizePolicy, "Policy", "Maximum")

# Qt.TextAlignmentFlag values ----------------------------------------------
TextAlignment_AlignCenter = _enum_value(Qt, "AlignmentFlag", "AlignCenter")

# PyQt's sip module, used to detect wrapped C++ objects that were deleted by
# Krita (for example when the main window is re-created during start-up).
try:
    from PyQt5 import sip as _sip
except ImportError:
    try:
        from PyQt6 import sip as _sip
    except ImportError:  # pragma: no cover - not expected in Krita
        _sip = None


def isDeleted(obj):
    """True if *obj* is None or wraps a C++ object Krita already deleted."""
    if obj is None:
        return True
    if _sip is not None:
        try:
            return bool(_sip.isdeleted(obj))
        except (TypeError, RuntimeError):
            return True
    try:
        obj.objectName()
        return False
    except RuntimeError:
        return True

# QStyle values -------------------------------------------------------------
QStyle_PE_Widget = _enum_value(QStyle, "PrimitiveElement", "PE_Widget")
QStyle_PE_PanelItemViewItem = _enum_value(QStyle, "PrimitiveElement", "PE_PanelItemViewItem")
QStyle_State_Selected = _enum_value(QStyle, "StateFlag", "State_Selected")
QStyle_State_MouseOver = _enum_value(QStyle, "StateFlag", "State_MouseOver")
Cursor_Arrow = _enum_value(Qt, "CursorShape", "ArrowCursor")
Cursor_PointingHand = _enum_value(Qt, "CursorShape", "PointingHandCursor")
Qt_DecorationRole = _enum_value(Qt, "ItemDataRole", "DecorationRole")
Qt_DisplayRole = _enum_value(Qt, "ItemDataRole", "DisplayRole")
Qt_CheckStateRole = _enum_value(Qt, "ItemDataRole", "CheckStateRole")
WindowType_ToolTip = _enum_value(Qt, "WindowType", "ToolTip")
WA_ShowWithoutActivating = _enum_value(Qt, "WidgetAttribute", "WA_ShowWithoutActivating")
Qt_NoPen = _enum_value(Qt, "PenStyle", "NoPen")
Qt_UserRole = _enum_value(Qt, "ItemDataRole", "UserRole")

# QPalette roles / groups (scoped in PyQt6, flat in PyQt5) ------------------
Palette_Window = _enum_value(QPalette, "ColorRole", "Window")
Palette_WindowText = _enum_value(QPalette, "ColorRole", "WindowText")
Palette_Base = _enum_value(QPalette, "ColorRole", "Base")
Palette_AlternateBase = _enum_value(QPalette, "ColorRole", "AlternateBase")
Palette_Highlight = _enum_value(QPalette, "ColorRole", "Highlight")
Palette_DisabledGroup = _enum_value(QPalette, "ColorGroup", "Disabled")


def exec_dialog(dialog_or_msg):
    if hasattr(dialog_or_msg, "exec"):
        return dialog_or_msg.exec()
    elif hasattr(dialog_or_msg, "exec_"):
        return dialog_or_msg.exec_()
