# SPDX-License-Identifier: GPL-3.0-or-later
# Circle -- rounded, palette-driven flat theme for Krita.
# Based on Krita UI Redesign (C) 2020 Kapyia, Pedro Reis and
# Krita Morandi UI (C) 2026 LanRhyme; modifications (C) 2026 PEnGora.
# Distributed under the GNU GPL v3 or later; see LICENSE.

"""
    Circle settings dialog.

    Only colour-independent options live here.  Interface colours are read
    from Krita's active colour theme (a Morandi scheme can be picked in
    Krita's own theme settings), so the old live recolouring UI is gone.
"""

from .qt_compat import *
from krita import Krita
Application = Krita.instance()
from . import variables


class MorandiSettingsDialog(QDialog):

    def __init__(self, parent, redesign_extension):
        super().__init__(parent)
        self.ext = redesign_extension
        self.setWindowTitle("Circle 设置 (Circle Settings)")
        self.resize(560, 580)

        self.radius_preset = Application.readSetting("Redesign", "radiusPreset", "标准极简 (8px)")
        self.scrollbar_preset = Application.readSetting("Redesign", "scrollbarPreset", "极细 Slim (6px)")
        try:
            self.nu_opacity = int(Application.readSetting("Redesign", "nuOpacity", "90"))
        except (TypeError, ValueError):
            self.nu_opacity = 90
        self.user_qss = Application.readSetting("Redesign", "customQSS", "")

        self.init_ui()

    # ------------------------------------------------------------------- UI
    def init_ui(self):
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)

        tabs = QTabWidget()
        main_layout.addWidget(tabs)

        # ---------------------------------------------------------- appearance
        style_tab = QWidget()
        style_layout = QVBoxLayout()
        style_tab.setLayout(style_layout)

        note = QLabel(
            "界面颜色会自动跟随 Krita 当前主题；需要莫兰迪配色时，"
            "在 Krita 的 设置 → 主题 中选择已安装的 Morandi 即可。"
        )
        note.setWordWrap(True)
        style_layout.addWidget(note)

        ui_group = QGroupBox("外观与布局")
        ui_form = QFormLayout()
        ui_group.setLayout(ui_form)

        self.cb_flat = QCheckBox("启用 Circle 扁平外观")
        self.cb_flat.setChecked(self.ext.usesFlatTheme)

        self.cb_borderless = QCheckBox("无边框工具栏")
        self.cb_borderless.setChecked(self.ext.usesBorderlessToolbar)

        self.cb_thin_tabs = QCheckBox("细长文档标签页")
        self.cb_thin_tabs.setChecked(self.ext.usesThinDocumentTabs)

        self.cb_canvas_sync = QCheckBox("画布背景/围栏颜色自动同步")
        self.cb_canvas_sync.setChecked(getattr(self.ext, 'usesCanvasSync', True))

        self.cb_rounded_rows = QCheckBox("图层选中高亮圆角（实验）")
        self.cb_rounded_rows.setChecked(
            Application.readSetting("Redesign", "roundedLayerRows", "true") == "true")

        self.radius_combo = QComboBox()
        for r_name in variables.RADIUS_PRESETS.keys():
            self.radius_combo.addItem(r_name)
        if self.radius_preset in variables.RADIUS_PRESETS:
            self.radius_combo.setCurrentText(self.radius_preset)

        self.scrollbar_combo = QComboBox()
        for s_name in variables.SCROLLBAR_PRESETS.keys():
            self.scrollbar_combo.addItem(s_name)
        if self.scrollbar_preset in variables.SCROLLBAR_PRESETS:
            self.scrollbar_combo.setCurrentText(self.scrollbar_preset)

        ui_form.addRow("扁平外观:", self.cb_flat)
        ui_form.addRow("工具栏:", self.cb_borderless)
        ui_form.addRow("文档标签:", self.cb_thin_tabs)
        ui_form.addRow("画布围栏:", self.cb_canvas_sync)
        ui_form.addRow("图层高亮:", self.cb_rounded_rows)
        ui_form.addRow("圆角弧度:", self.radius_combo)
        ui_form.addRow("滚动条规格:", self.scrollbar_combo)

        style_layout.addWidget(ui_group)
        style_layout.addStretch(1)
        tabs.addTab(style_tab, "外观")

        # ------------------------------------------------------------- floating
        nu_tab = QWidget()
        nu_layout = QVBoxLayout()
        nu_tab.setLayout(nu_layout)

        nu_group = QGroupBox("悬浮部件")
        nu_form = QFormLayout()
        nu_group.setLayout(nu_form)

        self.cb_nutoolbox = QCheckBox("悬浮工具箱 (Nu Toolbox)")
        self.cb_nutoolbox.setChecked(self.ext.usesNuToolbox)

        self.cb_nutooloptions = QCheckBox("悬浮工具选项 (Nu Tool Options)")
        self.cb_nutooloptions.setChecked(self.ext.usesNuToolOptions)

        self.opacity_slider = QSlider(Orientation_Horizontal)
        self.opacity_slider.setRange(40, 100)
        self.opacity_slider.setValue(max(40, self.nu_opacity))

        self.opacity_label = QLabel(f"{self.opacity_slider.value()}%")
        self.opacity_slider.valueChanged.connect(lambda v: self.opacity_label.setText(f"{v}%"))

        op_box = QHBoxLayout()
        op_box.addWidget(self.opacity_slider)
        op_box.addWidget(self.opacity_label)

        nu_form.addRow("悬浮工具箱:", self.cb_nutoolbox)
        nu_form.addRow("悬浮工具选项:", self.cb_nutooloptions)
        nu_form.addRow("悬浮窗不透明度:", op_box)

        nu_layout.addWidget(nu_group)
        nu_layout.addStretch(1)
        tabs.addTab(nu_tab, "悬浮部件")

        # ----------------------------------------------------------- advanced
        advanced_tab = QWidget()
        advanced_layout = QVBoxLayout()
        advanced_tab.setLayout(advanced_layout)

        qss_group = QGroupBox("自定义 QSS（叠加在主题样式之后）")
        qss_box_layout = QVBoxLayout()
        qss_group.setLayout(qss_box_layout)

        self.qss_editor = QPlainTextEdit()
        self.qss_editor.setPlaceholderText(
            "例如：\nQGraphicsView { background-color: #21201c; }")
        self.qss_editor.setPlainText(self.user_qss)
        qss_box_layout.addWidget(self.qss_editor)

        advanced_layout.addWidget(qss_group, 1)
        tabs.addTab(advanced_tab, "高级")

        # ---------------------------------------------------------- buttons
        btn_box = QHBoxLayout()
        self.btn_apply = QPushButton("应用")
        self.btn_apply.clicked.connect(self.apply_changes)

        self.btn_save = QPushButton("保存并关闭")
        self.btn_save.clicked.connect(self.save_and_close)

        self.btn_cancel = QPushButton("取消")
        self.btn_cancel.clicked.connect(self.reject)

        btn_box.addStretch()
        btn_box.addWidget(self.btn_apply)
        btn_box.addWidget(self.btn_save)
        btn_box.addWidget(self.btn_cancel)
        main_layout.addLayout(btn_box)

    # -------------------------------------------------------------- actions
    def apply_changes(self):
        self.ext.usesFlatTheme = self.cb_flat.isChecked()
        self.ext.usesBorderlessToolbar = self.cb_borderless.isChecked()
        self.ext.usesThinDocumentTabs = self.cb_thin_tabs.isChecked()
        self.ext.usesCanvasSync = self.cb_canvas_sync.isChecked()

        if self.ext.usesNuToolbox != self.cb_nutoolbox.isChecked():
            self.ext.nuToolboxToggled(self.cb_nutoolbox.isChecked())
        if self.ext.usesNuToolOptions != self.cb_nutooloptions.isChecked():
            self.ext.nuToolOptionsToggled(self.cb_nutooloptions.isChecked())

        radius = variables.RADIUS_PRESETS.get(self.radius_combo.currentText(), 8)
        scrollbar = variables.SCROLLBAR_PRESETS.get(self.scrollbar_combo.currentText(), 6)

        variables.apply_style_settings(
            radius=radius,
            scrollbar=scrollbar,
            opacity=self.opacity_slider.value(),
            user_qss_text=self.qss_editor.toPlainText(),
            rounded_rows=self.cb_rounded_rows.isChecked(),
        )

        Application.writeSetting("Redesign", "usesCanvasSync", str(self.cb_canvas_sync.isChecked()).lower())
        Application.writeSetting("Redesign", "radiusPreset", self.radius_combo.currentText())
        Application.writeSetting("Redesign", "scrollbarPreset", self.scrollbar_combo.currentText())
        Application.writeSetting("Redesign", "nuOpacity", str(self.opacity_slider.value()))
        Application.writeSetting("Redesign", "customQSS", self.qss_editor.toPlainText())
        Application.writeSetting("Redesign", "roundedLayerRows",
                                 str(self.cb_rounded_rows.isChecked()).lower())

        Application.writeSetting("Redesign", "usesFlatTheme", str(self.cb_flat.isChecked()).lower())
        Application.writeSetting("Redesign", "usesBorderlessToolbar", str(self.cb_borderless.isChecked()).lower())
        Application.writeSetting("Redesign", "usesThinDocumentTabs", str(self.cb_thin_tabs.isChecked()).lower())

        self.ext.rebuildStyleSheet()

    def save_and_close(self):
        self.apply_changes()
        self.accept()
