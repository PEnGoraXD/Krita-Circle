# Krita Circle

一款独立的 Krita 圆角 UI 主题插件（基于 Krita UI Redesign 重做）。

English: [README.en.md](README.en.md) · 手册：[Manual.html](Manual.html) / [Manual.en.html](Manual.en.html)

> **本仓库是 [Krita Morandi UI](https://github.com/LanRhyme/Krita-MorandiUI)
> 的非官方分支。** 上游最后一次提交为 2026-08-03；提交的
> [issue #1](https://github.com/LanRhyme/Krita-MorandiUI/issues/1)（2026-09-28）
> 至今没有回应，作者也在其 QQ 群表示不再维护 Krita。
> 因此本分支独立维护，基线为上游 **v1.1.2**，版本号自 v1.3.x 起为独立版本线。

**v1.2.0 起：界面颜色不再由插件强行接管，而是读取 Krita 当前主题并自动跟随。**
配色交给 Krita 主题系统：插件只读取当前主题，不随包附带 `.colors` 文件。

## 1.3.43（图层组展开箭头恢复原生绘制）

- 删除 `QTreeView::branch` 规则：一旦给 branch 写样式，Qt 的样式表引擎会
  自己画展开箭头，结果比 Krita 原生的三角淡很多，且换主题也不改善。
- 现在箭头回到 Krita 自身绘制，跟随主题的图标颜色。

## 1.3.42（代码审查修复）

- `createActions` 里第二次调用 `window.qwindow()` 绕过了异常守卫，删掉重复调用。
- 设置窗口读取 `nuOpacity` 时加 `try/except`，设置值被改坏也不会导致窗口打不开。
- 真正的 `QCheckBox` 补上对勾：`:checked` 使用 `check_on.svg`，不再只是个实心方块
  （此前的修复只覆盖了列表项的勾选指示器）。
- 删除从未被读取的死代码：`font_size`、`flat_tool_button_style`、
  `flat_push_button_style`、`flat_toolbox_style`、`docker_title_style`、
  `enable_focus_highlight`，以及 `apply_style_settings` 的 `title_style`/`focus_hl` 参数。

## 1.3.41（状态栏行高改为随字体缩放）

- 行高不再写死 20px：`row = max(20, fontMetrics().height() + 3)`，
  底栏高度 = `row + 5`。
- 默认字号下（`fontMetrics()` = 17）仍算得 20/25，与 1.3.40 完全一致；
  调大界面字号或改用大字号主题时会自动变高，不会再切掉 `g`、`度` 的下缘。
- 高 DPI 无需特殊处理：`fontMetrics` 与 Qt 的长度单位都是逻辑像素。

## 1.3.40（状态栏行高 18 → 20）

- 23px 底栏（行高 18）在 Krita 默认字号下仍切掉 `g`、`度` 的下缘，
  实测量过：字形需要约 17–18px，18px 行高没有余量。
- 行高改为 20px，底栏 25px；子控件按 20px 截，旋转表盘完整。
- 字号保持 Krita 原样，不再缩放。

## 1.3.39（状态栏字号回到原样）

- 上一版把状态栏文字缩到 10px / 中间行 9px，字形反而更糊、仍显被裁；
  这一版把字号全部恢复成 Krita 原样，只保留 23px 硬上限和 18px 行高。
- 旋转表盘、按钮等子控件仍然按 18px 行高截，所以不会被切。

## 1.3.38（23px 硬上限 + 中间标签改用 9px）

- 回到 1.3.32 那种「直接限高」：`setMaximumHeight(23)`。
- 但这次先把子控件一起截到 18px（状态栏行高），所以不会再裁到旋转表盘：
  `KisAngleGauge` 的 `setMinimumHeight(21)` 被解除，与 QToolButton、
  两个 squeezed label 统一按行高处理。
- 「RGB/透明度… / sRGB-elle…」两个标签字号改为 9px，18px 行高下不再裁字。
- 旋转表盘保持可见，不再隐藏。

## 1.3.37（按实测数据压缩底栏）

- 实测：状态栏高度 = 最高子控件的 `min(smartMinSize, maximumHeight)` + 5px
  （Qt 的 `QStatusBar::reformat()` 固定加 3px 顶 + 2px 底）。
- 撑高的是 Krita 的两个 `KSqueezedTextLabel`（`statsBarStatusLabel` /
  `statsBarProfileLabel`）：它们声明的 `minimumSizeHint` 是 26px，而实际文字只有 11px。
  现在把这两个标签和进度条截到 18px（只截控件高度，不截整条状态栏），
  整条高度随之下到 26px，旋转表盘（21px）保持完整、不被裁。
- 移除 1.3.36 的探针。

## 1.3.36（状态栏高度探针）

- 临时：启动 2.5 秒后把状态栏每个子控件的 class/height/sizeHint/minimumSizeHint/
  maximumHeight 写入 `%TEMP%\circle_bar.txt`，用来确认到底是谁撑高了底栏。
  下一版移除。

## 1.3.35（去掉状态栏自带的布局边距）

- 1.3.34 去掉高度上限后底栏反而变成 31px：多出来的是 QStatusBar 自己的
  布局边距（内容 21px + 上下各 5px）。现在用 `setContentsMargins(0,0,0,0)`
  和 `layout().setContentsMargins(0,0,0,0)` 清掉，并关闭 size grip。
- 旋转控件高度收到 18px（10px 字号仍放得下）。
- 依旧不设高度上限，所以不会裁字。

## 1.3.34（底栏改为内容自适应，去掉高度猜测）

- 不再给状态栏设 `setMaximumHeight()`：高度由内容自己决定，
  任何字号/缩放下都不可能裁掉字形下缘（之前的 23px、25px 都是猜的，都裁）。
- 压缩改为缩小状态栏字号 11px → 10px，旋转控件同为 10px。
- 移除 1.3.33 的启动计时探针（启动速度实测无异常）。

## 1.3.33（底栏裁切修复 + 启动计时）

- 23px 时状态栏中部的文字被裁掉约 3px，上限回到 `fontMetrics().height() + 8`
  （默认字号下 25px）。
- 临时加入启动计时：写入 `%TEMP%\circle_startup.log`，用于定位启动慢的来源，
  下一版移除。

## 1.3.32（底栏再收紧 4px）

- 状态栏上限从 `fontMetrics().height() + 10` 收到 `+ 6`，默认字号下从 27px 降到 23px 左右。
- 旋转控件字号降到 10px、内边距收到 2px，仍是可读、可双击复位的完整控件。
- 高度依旧随字体度量缩放，高 DPI 下按比例变高，不会裁切。

## 1.3.31（状态栏高度自适应）

- 状态栏不再写死 `max-height: 28px`，改为按状态栏自身的字体度量
  （`fontMetrics().height() + 10`）限制高度：高 DPI 或大字号下会自动变高，
  不再把内容裁掉。
- 画布旋转控件保留，靠压缩内边距和上限来降低底栏高度，而不是隐藏控件。

## 1.3.30（重新启用与状态栏修复）

- 修复在插件管理器里关掉再启用后报
  `AttributeError: 'Redesign' object has no attribute 'usesCanvasSync'`：
  读取设置的逻辑拆成 `_loadSettings()`，`createActions()` 也会调用它，
  不再依赖 `setup()` 先被调用。
- 状态栏恢复画布旋转控件：此前 QSS 给 `KisAngleSelector` 设了
  `max-width/height: 0`，把它压成了零尺寸。

## 1.3.29（英文文档）

- 新增英文手册 `Manual.en.html` 与英文 README `README.en.md`。
- 安装章节拆成「导入 zip」与「手动复制」两种方式。
- `.desktop` 增加 `Name[en]` / `Comment[en]`，英文界面下显示英文说明。

## 1.3.28（不再附带主题文件）

- 移除随包的 `krita_circle/Morandi.colors` 与生成它的代码：插件只读 Krita 主题，
  不再提供任何配色文件。
- 已安装在 `color-schemes` 里的主题不受影响。

## 1.3.27（发布准备）

- 补齐各模块的 GPL/SPDX 版权头，署名改为三段来源链。
- 移除调试用的 `%LOCALAPPDATA%\morandi_rows.log` 写入逻辑。
- README 增加分支状态、参考来源说明。

## 1.3.26（插件说明文案）

- 插件管理器里的说明改为「Krita 圆角 UI 重设计」，不再混入图层预览功能（那是独立插件）。
- 版本号、解释器说明同步。

## 1.3.16 — 1.3.24（列表悬停与对比度）

- 快捷键设置、图层等列表的悬停背景改为独立颜色，交替行也能看出反馈；
- 选中行的悬停不再被覆盖成悬停色；
- 插件内的主题安装入口在 1.3.25 移除（见下文「移除的功能」）。

## 1.3.15（首页最近图像 hover 修复）

- 首页“最近图像”是 QML；之前给 `QQuickWidget#welcomePage` 加 padding/
  margin/border-radius，导致 QML 命中测试偏移，悬停没有框、空白处也显示手型。
- 现在只保留 `KisWelcomePageWidget` 和其 QListView 的背景/圆角，不再动 QML 容器。

## 1.3.14（笔刷面板可读性与图层行修复）

- QToolTip 补上文字颜色、边框和内边距，深色主题下不再深底深字。
- 笔刷设置分类树补齐 `QTreeView/QTreeWidget` 的 item 颜色：普通、hover、选中、disabled 都可见。
- 复选框改用插件生成的两枚 SVG（未选中描边、选中深底浅勾），选中高亮下也看得见。
- 图层视图补 `NodeView`/`KisNodeView` 的透明选中覆盖，选中的图层重新用颜色标记填充，不再被主题紫色盖住。
- 标记色高亮饱和度提升到 2.0 / 亮度 1.15，红色等标记更明显。
- 图层 hover 只画主题色描边（在原生绘制之后画，不会被标记色盖住），不填充、不改 tooltip。

## 1.3.13（图层高亮：视图失焦也变暗）

- 除了整个窗口失焦，**图层视图自己失焦时**（选中图层后点画布）也让圆角高亮
  变暗，复现 Breeze Dark 的 `ChangeSelectionColor=true` 行为。
- 实现只依赖视图的 `FocusIn/FocusOut` 重绘，不改主题、不重刷 QSS。
- 主题侧的结论：Breeze Dark 与 Morandi 的关键差异是
  `[ColorEffects:Inactive] ChangeSelectionColor`（true vs false）；但把
  Breeze Dark 的结构完整复制并换成 Morandi 颜色后，Krita 仍未应用该行为，
  所以这条只能由插件保证。

## 1.3.12（滑条/图层高亮失焦变暗）

- 只让插件自绘的两处变暗：滑条字段、图层选中圆角高亮。
- 主窗口收到 `WindowActivate/WindowDeactivate` 时**仅重绘这两类控件**：
  不重建 QSS、不重刷整个窗口，所以其他主题的原生失焦变暗不会再被拖慢。
- 其余界面保持 1.3.6 的行为不变。

## 1.3.6（绿色标记更绿）

- 绿色标记（索引 2）单独加强：饱和度 ×3.0、明度 ×1.12；其他标记保持
  ×1.7 / ×1.08。绿色 `#7b9c90` 原本饱和度只有约 21%，统一 ×1.7 仍然偏灰。

## 1.3.5（标记色高亮提高饱和度）

- 带颜色标记的选中高亮改为：保持标记色**相同色相**，饱和度 ×1.7、明度 ×1.08，
  不再向背景压暗。无标记的图层仍使用主题强调色。

## 1.3.4（选中高亮跟随图层颜色标记）

- 有颜色标记的图层：选中高亮改用该标记的**同色系暗调**（与左侧色条同源，
  再向背景压暗 35%），不再是整行色块。
- 没有颜色标记的图层：继续使用主题强调色。
- 修复颜色标记整行盖住圆角：给委托补回 `State_Selected`，标记只涂右侧图标区。
- 颜色标记索引读取 `KisNodeModel::ColorLabelIndexRole`（`Qt::UserRole + 7`）；
  如果读不到就回退主题强调色。

## 1.3.3（图层高亮第二位修复）

- 圆角高亮现在覆盖**眼睛图标列**：之前该列不带 `State_Selected`，圆角从缩略图
  才开始；现在额外查 selection model 的整行选中状态。
- 修复**设置图层颜色标记后圆角消失**：颜色标记由 Krita 委托绘制，之前清掉
  选中状态会让它填满整行、盖住圆角；现在保留选中状态，只把原生背景改为透明，
  颜色标记只涂右侧图标区。
- 关闭“图层高亮”时 QSS 会恢复原生方形高亮，不会出现“选中了却看不见”。

## 1.3.2（图层高亮修复 + 兼容策略）

- 修复图层选中高亮消失：不再要求“第一列的 x=0”，改为每个可见列各自把
  整行圆角矩形裁剪到自己的 rect 再绘制，列顺序/缩进/隐藏列都不影响。
- 绘制失败时自动回退到 Krita 原生高亮，不会“两边都没有”。
- 兼容策略：只处理内置 `KisNodeView`，且只包装 Krita 原生
  `NodeDelegate` / `KisNodeDelegate`；检测到第三方 delegate（如 layer_kit
  换过 delegate）就跳过，不抢绘制。`folio_layers` 这类自带图层面板的 docker
  类名不同，也不会被处理。

## 1.3.1（修复启动报错）

- 修复 `NameError: name 'WA_NoSystemBackground' is not defined`：
  `qt_compat` 没有导出这个 Qt 枚举，滑条角补丁一创建就报错。

## 1.3.0（滑条与图层高亮）

- 滑条圆角从 1-bit 遮罩改为**抗锯齿圆角**：在滑条内部自绘四个角的外补丁，
  不改 Krita 的填充几何和数值映射；补丁颜色取主题的次要色。数值边缘仍是
  Krita 原生的直切（那是进度条本身，不是圆角问题）。
- 图层选中高亮改为**整行圆角**：包装 Krita 的 `NodeDelegate`，左列画一整行
  圆角高亮，其余列只画内容；可在 设置 → 外观 → 图层高亮 里关闭（实验项）。
- 滑条内边距加大（3px 6px），视觉上更接近细胶囊。
- 若图层高亮出现异常（重命名、拖拽、彩色标签），关掉“图层选中高亮圆角”即可。

## 1.2.2（启动崩溃修复）

- 修复启用后启动时报
  `RuntimeError: wrapped C/C++ object of type Window has been deleted`：
  Krita 在启动阶段会重建主窗口，之前缓存的 `Window` 包装对象会失效。
  现在不再缓存它，样式表、滑条扫描、状态栏等延迟任务执行时都重新获取
  当前主窗口；取不到就短暂重试，窗口重建后会自动挂到新窗口上。

## 1.2.1（打包修复）

- 修复 Krita 自带“导入 Python 插件”识别不到的问题：现在 zip 内包含目录项
  `krita_circle/`。Krita 的导入器只认“目录项 + `__init__.py`”这一种结构，
  仅打包文件（没有目录项）会被判定为“没有找到插件”。
- 代码与 1.2.0 完全一致。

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

## 功能参考（仅参考行为，未复用其代码）

下面两项功能在 Circle 中按 Qt 的公开接口独立实现，行为灵感来自其他插件：

- **隐藏 Docker 标题栏**：灵感来自 Super Docker Lock（该插件未声明开源许可，
  本项目按其描述的行为，用 `QDockWidget.setTitleBarWidget()` 重新实现，
  并改为按 "timeline" / "时间轴" 模糊匹配排除时间轴）。
- **Docker 重新停靠开关**：灵感来自 Krita UI Tweaks 的 Toggle Docking
  （CC0-1.0），本项目用 `setAllowedAreas()` 重新实现，且只影响浮动状态的
  Docker。
