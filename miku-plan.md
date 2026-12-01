
## 修复记录：4:3 掌机渲染问题（2026-12-01）

真机 4:3（640x480 基线）截图暴露两处问题，根因与修复如下。

### 1. 启动画面文字被左边缘裁掉
- 现象：splash 上 MIKU / PIXEL EDITION / 16-BIT BOOK THEME 左侧首字母丢失。
- 根因：`_inc/images/pixel/miku-splash.png` 原为 1280x720(16:9)，`splash.xml` 的 `splash-screen:default` 图用 `<minSize>1 1</minSize>`（cover 放大裁切）。16:9 塞进 4:3 时宽高比 1.333 对 1.778，横向每边裁掉 12.5%，正好切掉首字母。
- 修复：
  - `splash.xml`：`<minSize>1 1</minSize>` → `<maxSize>1 1</maxSize>`（contain，任何比例都不裁）。
  - `_inc/images/pixel/miku-splash.png`：重排为 960x720（4:3），4:3 屏铺满且无黑边；16:9 原图归档为 `miku-splash-16x9.png`。
  - 生成脚本：`docs/tools/gen-splash-4x3.py`。

### 2. 菜单底部出现纯白空块
- 现象：menu 视图（如"跳转至制造商"列表）底部一条白色圆角横条，占满菜单宽度。
- 根因：menuTextEdit 输入框素材 `_inc/images/menu-textinput.png` 与 `menu-textinput-active.png` 是 48x48 的 **palette + tRNS** PNG（各 216 字节），ES-DE 的图片解码把色板/透明度处理错，整块渲染成白色；白块的圆角与整行宽度正是这两张 48x48 图被九宫格拉伸的结果。引用处 `theme.xml:786-787`。
- 修复：重建为 96x96 **32 位 RGBA** 像素风素材——底 #071114（激活 #0C1A1E）、描边 #39C5BB（激活 #7FF7E8）、四角像素点。生成脚本 `docs/tools/gen-menu-textinput.py`。

### 3. 验证方式说明（重要）
- `docs/render_all.py` 是 PIL 手工模拟渲染，硬编码 1280x720，只在 16:9 验证，**不能反映 4:3 真机表现**；`docs/preview_all/` 不是真机渲染。
- 本次修复用 `docs/preview-fix/` 里的 4:3 模拟图确认：splash 整图可见、菜单输入框为深色青绿框。
- 真机更新方式：把主题文件夹同步到掌机后，在 ES-DE 里重新选择一次主题（或重启 ES-DE）即可生效。

### 4. 观察项（未改）
- 菜单列表滚动时顶部条目会被标题压掉半截，这是 ES-DE 滚动列表的正常表现（提示上方还有条目），不是主题缺陷。
