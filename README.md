# Krita Circle

一款独立的 Krita 圆角 UI 主题插件（基于 Krita UI Redesign 重做）。

English: [README.en.md](README.en.md) · 手册：[Manual.html](Manual.html) / [Manual.en.html](Manual.en.html)

> 本仓库是 [Krita Morandi UI](https://github.com/LanRhyme/Krita-MorandiUI) 的非官方分支，
> 基于上游 **v1.1.2**。

**v1.2.0 起：界面颜色不再由插件强行接管，而是读取 Krita 当前主题并自动跟随。**
配色交给 Krita 主题系统：插件只读取当前主题，不随包附带 `.colors` 文件。

## 界面预览

同一个文档、同一套 Krita 默认主题，装插件前后各截一张：

| 原版 Krita | 启用 Circle |
| :---: | :---: |
| <img src="docs/screenshots/krita-default.png" width="430"> | <img src="docs/screenshots/circle.png" width="430"> |

左边是刚装好的 Krita。右边启用 Circle 后，菜单栏多出 `Circle`，面板改成跟随主题的圆角，
Docker 标题栏收起，工具条控件变圆润，状态栏也压得更紧凑。

## 功能特性

- **跟随 Krita 主题**：插件从 Krita 当前调色板读取背景、强调色与文字色，
  切到浅色/深色或任意主题都会自动适配，不再覆盖软件自身的调色板。
- **配色交给 Krita**：插件不附带主题文件，也不写入 Krita 的 `color-schemes`
  目录；想让界面变成莫兰迪色，自行安装任意 `.colors` 后在 `设置 → 主题` 里选择。
- **圆角滑条**：Krita 自绘的 `KisSliderSpinBox` / `KisDoubleSliderSpinBox`
  （笔刷大小、不透明度、图层不透明度等）会被裁切成与面板一致的圆角；
  Krita 的绘制逻辑、拖动手感与指数映射完全不变。
- **扁平外观**：无边框工具栏、细长文档标签、去分割线、圆角面板。
- **画布围栏同步**：画布周围背景色随手边主题自动联动。
- **悬浮工具箱 / 悬浮工具选项**（可选）：轻量实现，无持久化图形特效。
- **可调项**：圆角弧度（0/4/8/14px）、滚动条规格（6/8/12/隐藏）、
  悬浮窗不透明度、自定义 QSS 追加。
- **状态栏编辑时长**：以 10 秒为周期轻量刷新，不再每秒解析文档 XML。

## 性能改进（v1.2.0）

上一版“打开时有点卡”主要来自以下几处，现已移除或改造：

| 旧行为 | 影响 | 现在 |
| --- | --- | --- |
| 给每个停靠面板、每个菜单弹出加 `QGraphicsOpacityEffect` 做淡入 | 控件被强制走离屏合成，整机 UI 持续变慢 | 特效与淡入淡出全部移除 |
| 启动时同步安装全应用 QSS，并同时设置窗口 + 应用两级样式表 | 主窗口出现前被样式重算阻塞 | 延迟 90ms 安装，主窗口先出现 |
| 每秒调用 `documentInfo()` 解析 XML | 大文档时周期性卡顿 | 改为 10 秒一次 |
| 每次重绘都写 9 个 SVG 资源文件 | 启动磁盘 I/O | 内容不变则跳过写入 |
| `ntWidgetPad.paintEvent` 里调用 `adjustToView()` | 绘制 → 布局 → 重绘循环 | 改由 show/resize 事件处理 |

## 移除的功能

实时换色（预设画廊、强调色/背景色取色器、JSON 配色导入导出）已删除。
这些功能每次点击都会重设全应用调色板并重刷 QSS，既卡又和 Krita 自身主题打架。
现在颜色统一交给 Krita 主题系统：在 `设置 → 主题` 中选择 “Morandi”。

自 1.3.25 起，插件自带的“安装 Morandi 主题”入口（菜单项与设置页按钮）也已移除：
它只会把 `Morandi.colors` 写进 `color-schemes`，容易覆盖用户自己调过的主题。
自 1.3.28 起，这个 `.colors` 文件本身也不再随包提供。
已安装的主题文件保持原样，插件界面仍会自动跟随 Krita 当前主题。

## 安装

1. 将 `krita_circle` 文件夹与 `krita_circle.desktop` 放入
   Krita 的 `pykrita` 目录：
   - Windows：`%APPDATA%\krita\pykrita\`
   - Linux：`~/.local/share/krita/pykrita/`
2. 重启 Krita，在 `设置 → 配置 Krita → Python 插件管理器` 中启用
   “Krita Circle”。
3. 菜单栏 **Circle → 设置与外观微调...** 可调整外观选项。
4. 配色：`设置 → 主题` 中选择 **Morandi**（插件只读取，不写入主题文件）。


## 兼容性

- Krita 5.x（PyQt5）与 Krita 6.x（PyQt6）
- Windows / Linux / macOS

## 目录结构

- `krita_circle/`：插件主体
  - `redesign.py`：扩展入口、菜单、样式表安装
  - `variables.py`：调色板读取、QSS 生成、Morandi 主题生成
  - `settings_dialog.py`：外观设置
  - `slider_fix.py`：自绘滑条圆角裁切
  - `nuTools/`：悬浮工具箱与悬浮工具选项
  - `Manual.html` / `Manual.en.html`：中文 / 英文手册
  - `README.md` / `README.en.md`：中文 / 英文说明

## 鸣谢与版权

- **Krita UI Redesign** — Kapyia、Pedro Reis，Copyright © 2020，GPL-3.0
- **Krita Morandi UI** — LanRhyme，GPL-3.0
- **本分支的修改** — PEnGora，Copyright © 2026，GPL-3.0

本项目以 GNU General Public License version 3（或更新版本）发布，完整许可
见 `LICENSE`。

## 功能参考

下面两项功能在 Circle 中按 Qt 的公开接口独立实现，行为灵感来自其他插件：

- **隐藏 Docker 标题栏**：灵感来自 Super Docker Lock（该插件未声明开源许可，
  本项目按其描述的行为，用 `QDockWidget.setTitleBarWidget()` 重新实现，
  并改为按 "timeline" / "时间轴" 模糊匹配排除时间轴）。
- **Docker 重新停靠开关**：灵感来自 Krita UI Tweaks 的 Toggle Docking
  （CC0-1.0），本项目用 `setAllowedAreas()` 重新实现，且只影响浮动状态的
  Docker。
