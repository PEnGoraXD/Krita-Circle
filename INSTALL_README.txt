Krita Circle 1.3.29
=======================

【如果你已经装了 1.3.x】

1.3.27 发布准备：补齐各模块 GPL 版权头、移除调试日志、README 增加分支说明。

1.3.26 插件管理器里的说明改为「Krita 圆角 UI 重设计」。

1.3.25 移除插件内的“安装主题”入口；已装好的主题文件不受影响，
       插件仍会自动跟随 Krita 当前主题。

重新导入本 zip 覆盖，重启即可。

【如果你已经装了 1.2.x / 更早】

用导入器导入本 zip 并选择“覆盖”，重启 Krita 即可，设置会保留。

【用 Krita 自带导入器安装（推荐）】

1. 打开 Krita：工具 → 脚本 → 从文件导入 Python 插件…
2. 选择本 zip；提示已存在时选“覆盖”。
3. 导入完成询问是否启用时选“是”，然后重启 Krita。
   没询问就去 设置 → 配置 Krita → Python 插件管理器
   勾选 “Krita Circle”，再重启。

4. 菜单栏：Circle → 设置与外观微调…
   配色用 Krita 自己的主题：设置 → 主题。
   插件不再附带 .colors 文件；需要莫兰迪配色请自行放到 color-schemes 目录。

【手动安装】

解压后把 krita_circle/ 和 krita_circle.desktop 放到：
  %APPDATA%\krita\pykrita\
重启后按上面第 3、4 步启用。

详细说明见 krita_circle\README.md。

【English】

1. Download the release zip.
2. Krita: Tools -> Scripts -> Import Python Plugin from File..., pick the zip.
3. Restart Krita and enable "Krita Circle" in
   Settings -> Configure Krita -> Python Plugin Manager.
See krita_circle\README.en.md and krita_circle\Manual.en.html.
