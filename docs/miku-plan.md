# 初音未来像素风改造方案（art-book-next-es）

> 任务：t1 调研主题结构与初音像素风格方案
> 仓库：D:/项目/掌机主题（origin = https://github.com/anthonycaccese/art-book-next-es.git，HEAD 9a50ef3）
> 状态：调研完成。本文件不修改任何主题文件，实施清单见第 6 节。

---

## 0. 结论摘要

| 项 | 结论 |
| --- | --- |
| 主题引擎 | Batocera/Knulli/RockNIX/RetroBat 的 EmulationStation fork，<formatVersion>7</formatVersion>，支持 <variables>/<subset>/ifSubset/extra/storyboard |
| 配色落点 | 不新增文件：在 colors.xml 追加 <variables ifSubset="color-scheme:miku">，再到 theme.xml:175-183 的 color-scheme 子集注册 miku；主色 #39C5BB |
| 硬编码白色 | theme.xml 有 10 处菜单/系统计数写死 ffffff / ffffff77，配色方案改不到它们，必须抽成变量（第 3.3 节给变量名与行号） |
| 字体落点 | fonts.xml（4 个字体变量）+ splash.xml:47 单独写死 Roboto-Bold.ttf（漏改则 splash 不是像素字） |
| 字体首选 | 拉丁：Silkscreen Reg/Bold 做正文 + Press Start 2P 做 Logo；全部 OFL 1.1，已验证 HTTP 200、体积、sha256 |
| 中文兜底 | ES 无字体 fallback。实测 DotGothic16 缺「设」「戏」，故中文必须用 Fusion Pixel 12px zh_hans（OFL，7.32 MB，实测含「设/游/戏/あ」） |
| 尺寸对齐 | 像素字必须落在设计网格整数倍。8px 网格：480p 用 16/24/32/48px（fontSize 0.0333/0.05/0.0667/0.1） |
| splash | 默认 splash 的 background 没有 path（splash.xml:29-32，只吃底色），要像素 splash 必须注入 path |
| 装饰 | 圆角/渐变是像素感天敌：cornerSize 20 20、roundCorners 0.02、scrollbarCorner 0.5、进度条渐变共 5 处归零；spacerImage(16x16 平铺) 是最省力的底纹注入点 |

---

## 1. 仓库结构地图

### 1.1 顶层文件与职责

| 路径 | 行数 | 职责 | 是否需改 |
| --- | --- | --- | --- |
| theme.xml | 801 | 主入口：include 各文件、15 个 subset 配置项、screen/system/basic/detailed/menu 视图 | 改（注册子集、抽硬编码色） |
| colors.xml | 201 | 7 套配色（default/light/steam-os/snes/famicom/oled/custom），24 个颜色变量 | 改（追加 miku 段） |
| fonts.xml | 9 | 4 个字体变量 fontBold/fontRegular/fontLight/fontLogo | 改（追加像素字体集） |
| splash.xml | 53 | 启动画面：底色、背景图、进度条、标签 | 改（注入像素图/纯色条/像素字） |
| aspect-ratio-16-9.xml | 270 | 各视图坐标覆盖（基准 853x480） | 视需要 |
| aspect-ratio-16-10.xml / 4-3 / 3-2 / 1-1 | 同族 | 同上 | 视需要 |
| _inc/lang/*.xml | 17 个 | 多语言文案（含 zh.xml） | 否 |
| _inc/fonts/*.ttf | 4 个 | Roboto-Bold/Regular/Light、ChangaOne-Italic | 否（新字体另放 _inc/fonts/pixel/） |
| _inc/images/ | 43 个 | 帮助键位/电池/网络/菜单/元数据 SVG + space.png(16x16 平铺底纹) | 建议改（像素化） |
| _inc/systems/{artwork-default,noir,nintendont,circuit,outline}/** | 1531 文件 | 系统封面 PNG | 否 |
| _inc/systems/logos/*.svg | 400+ | 系统 Logo | 否 |
| _inc/sounds/scroll.wav | — | 滚动音效 | 可选 |
| resources/customizations/{colors.xml,fonts.xml,system-art-mask.*} | 36/17/— | 用户覆盖层模板（拷到 /userdata/theme-customizations/art-book-next/） | 否（但 colors.xml 模板需补新变量） |
| README.md | 149 | 使用说明 + 配置表 | 最后一步改 |

### 1.2 加载链路（决定「改哪里全局生效」）

theme.xml 依次：
1. include _inc/lang/default_en.xml + lang=${lang}.xml
2. <variables> spacerImage / distributionPath / themeCustomizationsPath
3. 声明 15 个 <subset>：distribution、aspect-ratio、system-view-artwork、system-count、system-logos、system-logo-animation、gamelist-view-artwork、gamelist-view-metadata、gamelist-video-delay、fonts、font-size、color-scheme、splash-screen、network-icon
4. include ./fonts.xml → 字体变量
5. include ./colors.xml → 颜色变量
6. view screen/system/basic/detailed/menu 各元素属性
7. 按 ifSubset 逐层 include aspect-ratio-*.xml 覆盖坐标

splash.xml 是**独立加载**的，自带一份 include ./colors.xml（第 14 行）和自己的字体路径（第 47 行）——改配色/字体必须同步改它，否则 splash 仍是黑底 Roboto。

### 1.3 机制要点

- 颜色值格式 RRGGBB 或 RRGGBBAA，**不带 #**（如 ffffffdd、00000000）。写 #39C5BB 会解析失败。
- ifSubset="a:b|c" 决定同一元素在不同配置下的多份属性副本；同一属性后写覆盖先写。
- 新增子集只需在 theme.xml 的 <subset> 里加 <include name="..." displayName="..."/>，默认值 = 列表第一项。
- 变量插值 ${变量名} 只在属性值中生效；ES 无字体回退，缺字即空白。

---

## 2. 定制点清单（精确到行）

### 2.1 colors.xml 新增 color-scheme:miku

- 现有段落：default(3-35)、light(36-68)、steam-os(69-101)、snes(102-134)、famicom(135-167)、oled(168-200)。
- 新增段插在 </theme>（第 201 行）之前；段落顺序即 UI 顺序，建议放在 default 之后（第 35 行后）。
- 必须写齐 24 个变量（见 3.2 表），漏项会回落成上一段的值，表现为局部串色。

### 2.2 theme.xml 注册子集 + 抽硬编码色

| 位置 | 现状 | 改法 |
| --- | --- | --- |
| 175-183 | color-scheme 子集列 default/light/steam-os/snes/famicom/oled/custom | 加 <include name="miku" displayName="Miku (Pixel)" /> |
| 151-154 | fonts 子集列 default/custom | 加 <include name="pixel" displayName="Pixel (Miku)" />（及可选 pixel-cjk） |
| 339 | system-count 颜色写死 ffffff | 换 ${systemCountColor} |
| 731 | menutitle 写死 ffffff | 换 ${menuTitleColor} |
| 737 | menufooter 写死 ffffff77 | 换 ${menuFooterColor} |
| 743 / 745 | menutext 写死 ffffff77 / ffffff | 换 ${menuTextColor} / ${menuTextSelectedColor} |
| 752 | menutextsmall 写死 ffffff77 | 换 ${menuTextSmallColor} |
| 758 / 759 | menugroup 写死 ffffff / ffffff99 | 换 ${menuGroupColor} / ${menuGroupSeparatorColor} |

注意：menuSelectorColor（theme.xml:746）本来就是变量，能直接变；但 selectedColor / menutext 是死值，不抽变量的话「Miku 配色」只改背景、菜单字仍白，视觉上只改了一半。

### 2.3 fonts.xml 追加像素字体集

现状：只有一块 <variables ifSubset="fonts:default|custom"> 写死 4 个路径。追加：

<variables ifSubset="fonts:pixel">
   <fontBold>./_inc/fonts/pixel/Silkscreen-Bold.ttf</fontBold>
   <fontRegular>./_inc/fonts/pixel/Silkscreen-Regular.ttf</fontRegular>
   <fontLight>./_inc/fonts/pixel/Silkscreen-Regular.ttf</fontLight>
   <fontLogo>./_inc/fonts/pixel/PressStart2P-Regular.ttf</fontLogo>
</variables>

### 2.4 splash.xml 改点

| 行 | 现状 | 改法 |
| --- | --- | --- |
| 22-28 | splash-screen:custom 的背景图有 path（用户覆盖） | 保留 |
| 29-32 | splash-screen:default 的 background 只有 origin/pos，无 path → 只剩底色 | 加 <path>./_inc/images/pixel/miku-splash.png</path> + <minSize>1 1</minSize> |
| 33-42 | 进度条用 color/colorEnd 渐变 | color 与 colorEnd 同色（去渐变），或改用 bar-idle.png / bar-active.png |
| 47 | fontPath 写死 Roboto-Bold.ttf | 换 ./_inc/fonts/pixel/Silkscreen-Bold.ttf |
| 48 | fontSize 0.04（480p = 19.2px） | 0.033333（16px，8px 网格 2 倍） |

### 2.5 像素硬边：圆角/渐变归零

| 位置 | 现值 | 取值 |
| --- | --- | --- |
| theme.xml:602 | <roundCorners>0.02</roundCorners>（封面圆角） | 0 或删 |
| theme.xml:769 | <cornerSize>20 20</cornerSize>（菜单窗） | 0 0 |
| theme.xml:555-557 | scrollbarSize 0.01 / scrollbarCorner 0.5 | 0.015 / 0 |
| splash.xml:36-41 | 进度条两端异色 | 同色 |
| theme.xml:622-624 | 视频淡入 800ms easeIn | 保留或改 0 |

### 2.6 装饰注入点（性价比排序）

1. spacerImage（theme.xml:36）= _inc/images/space.png，实测 16x16 RGB —— 被 tile=true 的背景引用（theme.xml:280-293、499-506）。换成 16x16 像素网格即全屏底纹，改一个文件零 XML 风险。
2. gamelist-background（theme.xml:499-506）左栏底色块，可加 path 用九宫格像素边框图。
3. textlist 选中行：theme.xml:550 的 selectorColor 现为透明 00000000，靠 selectedColor 变色；像素风建议 selectorColor=39c5bb33 做选中填充块。
4. helpsystem 图标 theme.xml:300-306（8 个 SVG）。
5. menuIcons theme.xml:771-787（15 个 menu-icon-*.svg）。
6. 电池/网络图标 theme.xml:256-268（7 个 SVG）。
7. 元数据图标 theme.xml:674-697（星级/日期/人数/时长）。

### 2.7 SVG 像素化规格

现有图标：viewBox="0 0 54 54"、width/height="100%"、fill-rule:evenodd。
- 54 切成 9x9 = 每格 6 单位（或 6x6 = 9 单位）；
- 只用直角矩形路径 M6 6h6v6h-6z，坐标必须是 6 的倍数，禁用 rx / 曲线 / round 端点；
- 颜色用 currentColor 才吃到 color/iconColor 变量（现有图标是否如此需实现时逐个确认，不是则改 fill="currentColor"）。

---

## 3. 初音未来像素配色方案

### 3.1 调色板（16 色）

| # | Hex | 名称 | 用途 |
| --- | --- | --- | --- |
| 1 | #0A0E12 | 深夜黑 | system/splash 背景 |
| 2 | #081012 | 更深夜 | 列表底、菜单底 |
| 3 | #121A1F | 面板 | 左栏、卡片 |
| 4 | #1A232B | 面板2 | 进度条底 |
| 5 | #25332E | 描边 | 像素边框、分隔线 |
| 6 | #2E9E96 | 深初音 | 选中填充、进度条终点 |
| 7 | #39C5BB | 初音绿（主色） | Logo、选中文字、图标、指示器 |
| 8 | #56D8CE | 中绿 | 次级强调 |
| 9 | #7FF7E8 | 亮绿 | 高亮、选中态 |
| 10 | #A8FFF3 | 极亮 | 焦点描边 |
| 11 | #8CD8D2 | 灰绿 | 次要文字 |
| 12 | #5C7A78 | 暗灰绿 | 禁用 |
| 13 | #D8F7F4 | 近白 | 描述正文 |
| 14 | #FFFFFF | 纯白 | 最强对比强调 |
| 15 | #FF5D8F | 樱花粉 | 点缀（收藏/成就） |
| 16 | #E23E57 | 警告红 | 错误/电源图标 |

#39C5BB 为初音未来标志性青绿的通用取值；黑白为骨架，粉色只做点缀，主色面积控制在 30% 以内。

### 3.2 ES 变量映射（可直接抄进 colors.xml，无 # 前缀）

| 变量 | 值 | 说明 |
| --- | --- | --- |
| systemBackgroundColor | 0A0E12 | system 底 |
| systemArtSaturation | 1 | 保持（0 会变灰） |
| systemArtColor | ffffffdd | 保持，封面不过青 |
| systemLogoColor | 39C5BB | 系统名/Logo |
| gamelistListBackgroundColor | 121A1F | 右栏底 |
| gamelistListTextlistBackgroundColor | 081012 | 左栏底 |
| gamelistListLogoColor | 39C5BBcc | 列表顶部 Logo |
| gamelistListTextlistSelectedColor | 7FF7E8 | 选中行文字 |
| gamelistListTextlistUnselectedColor | 8CD8D266 | 未选中（原 ffffff33 在绿系太暗） |
| gamelistListMetadataColor | A8FFF3 | 元数据文字 |
| gamelistListMetadataIconColor | 39C5BB88 | 元数据图标 |
| gamelistListRatingColor | 39C5BB99 | 星级 |
| gamelistListDescriptionColor | D8F7F4 | 描述正文 |
| menuBackgroundColor | 081012 | 菜单底 |
| menuSelectorColor | 2E9E96 | 菜单选中块 |
| systemIndicatorColor | 39C5BB | 时钟/电池/网络 |
| helpBackgroundColor | 000000 | 帮助条底 |
| helpIconColor | 39C5BBcc | 键位图标 |
| helpTextColor | 8CD8D2aa | 帮助文字 |
| splashBackgroundColor | 0A0E12 | splash 底 |
| splashProgressBarColor | 1A232B | 进度条底 |
| splashProgressBarColorEnd | 1A232B | 去渐变 |
| splashProgressBarActiveColor | 39C5BB | 填充 |
| splashProgressBarActiveColorEnd | 2E9E96 | 末端 |
| splashProgressBarTextColor | 7FF7E8 | 标签文字 |

对比度（WCAG 相对亮度比，脚本实测）：

| 前景/背景 | 比值 | 判定 |
| --- | --- | --- |
| #7FF7E8 on #0A0E12 | 15.10 | AAA |
| #D8F7F4 on #081012 | 16.95 | AAA |
| #FFFFFF on #0A0E12 | 19.36 | AAA |
| #8CD8D2 on #0A0E12 | 11.87 | AAA |
| #39C5BB on #0A0E12 | 9.11 | AAA |
| #39C5BB on #1A232B | 7.49 | AAA |
| #FF5D8F on #0A0E12 | 6.65 | AA |
| #25332E on #0A0E12 | 1.47 | 仅描边，不作文字 |

### 3.3 新抽出的 7 个变量（7 段配色 + customizations 模板都要补）

<systemCountColor>7FF7E8</systemCountColor>
<menuTitleColor>39C5BB</menuTitleColor>
<menuFooterColor>8CD8D266</menuFooterColor>
<menuTextColor>8CD8D277</menuTextColor>
<menuTextSelectedColor>FFFFFF</menuTextSelectedColor>
<menuTextSmallColor>8CD8D277</menuTextSmallColor>
<menuGroupColor>39C5BB</menuGroupColor>
<menuGroupSeparatorColor>39C5BB99</menuGroupSeparatorColor>

theme.xml 一旦引用新变量，default/light/steam-os/snes/famicom/oled/miku 七段必须全部定义，否则用户切到未补全的配色时菜单文字不渲染（表现为菜单变空）。保守替代：不抽变量，直接把 miku 段需要的值写死在 theme.xml 的 ifSubset="color-scheme:miku" 副本里（改动小，但污染 theme.xml）。

### 3.4 默认策略

不改 default 段（会破坏原主题兼容）；新增 miku 段 + 子集项。若要开箱即初音，两种做法二选一并在 README 说明：把 miku 排在 default 之前，或整段替换 default 的值。

---

## 4. 像素字体方案

### 4.1 候选（实测 HTTP 200 + 体积 + sha256）

| 字体 | 许可 | 覆盖 | 文件名 | 体积 | sha256 前16 | 下载地址 |
| --- | --- | --- | --- | --- | --- | --- |
| Press Start 2P | OFL 1.1（保留字体名 "Press Start 2P"） | 拉丁/数字/符号，无 CJK | PressStart2P-Regular.ttf | 118204 | 034c77f1f05ec894 | https://raw.githubusercontent.com/google/fonts/main/ofl/pressstart2p/PressStart2P-Regular.ttf |
| Silkscreen Regular | OFL 1.1 | 拉丁/数字/符号 | Silkscreen-Regular.ttf | 32220 | c845473330b94c20 | https://raw.githubusercontent.com/google/fonts/main/ofl/silkscreen/Silkscreen-Regular.ttf |
| Silkscreen Bold | OFL 1.1 | 同上 | Silkscreen-Bold.ttf | 30632 | 768476aa712d4f5c | https://raw.githubusercontent.com/google/fonts/main/ofl/silkscreen/Silkscreen-Bold.ttf |
| VT323 | OFL 1.1 | 拉丁（等宽 0.4em 终端风） | VT323-Regular.ttf | 153116 | cf4de751ada78cea | https://raw.githubusercontent.com/google/fonts/main/ofl/vt323/VT323-Regular.ttf |
| DotGothic16 | OFL 1.1（Fontworks） | 日文假名+日文汉字 9362 字；简体缺「设」「戏」 | DotGothic16-Regular.ttf | 2069236 | 3ad9af88726d42b4 | https://raw.githubusercontent.com/google/fonts/main/ofl/dotgothic16/DotGothic16-Regular.ttf |
| Fusion Pixel 12px proportional zh_hans | OFL 1.1（内含 ark-pixel / cubic-11 / galmuri 的 OFL） | 37678 字，泛拉丁+中日韩，实测含「设/游/戏/あ」 | fusion-pixel-12px-proportional-zh_hans.ttf | 7316996（zip 51250684） | 7e93fedda2c55bb3 | https://github.com/TakWolf/fusion-pixel-font/releases/download/2026.11.10/fusion-pixel-font-12px-proportional-ttf-v2026.11.10.zip |
| Zpix 最像素 | 付费商用授权，禁止修改/反编译/转换 | 中文 | — | — | — | 不可用（README 明示付费，非 OFL） |

下载通道：web_fetch 对 github.com / raw.githubusercontent.com / api.github.com 全部被 SSRF 策略拦截（报错形如「SSRF blocked: api.github.com resolves to private address 198.18.0.34」），api.github.com 另有一次 403 rate limit；但 shell 里 curl 三个域名均返回 200。实现阶段必须用 shell curl，不要用 web_fetch。

### 4.2 度量实测（决定字号，别凭感觉）

| 字体 | unitsPerEm | 字形数 | A | i | M | 汉字 |
| --- | --- | --- | --- | --- | --- | --- |
| Roboto-Regular（现状） | 2048 | 1294 | 0.652 | 0.243 | 0.873 | 缺 |
| Roboto-Bold（现状） | 2048 | 1294 | 0.673 | 0.265 | 0.876 | 缺 |
| Press Start 2P | 1000 | 658 | 1.000 | 1.000 | 1.000 | 缺 |
| Silkscreen Regular | 1000 | 228 | 0.750 | 0.375 | 0.875 | 缺 |
| Silkscreen Bold | 1000 | 228 | 0.875 | 0.500 | 1.000 | 缺 |
| VT323 | 1000 | 587 | 0.400 | 0.400 | 0.400 | 缺 |
| DotGothic16 | 1000 | 9362 | 0.500 | 0.500 | 0.500 | 1.000（游有，设/戏缺） |
| Fusion Pixel 12px | 1200 | 37678 | 0.667 | 0.333 | — | 1.000 |

硬结论：
1. Press Start 2P 每字宽 1em（正方块）→ 正文宽暴涨 1.5 倍：480p 下 18px 字号每字 18px，左栏 240px 只放 13 字，英文游戏名大溢出。只给 fontLogo。
2. Silkscreen 正文宽度接近 Roboto（0.75 vs 0.65），替换不爆行，是最稳的正文像素字。
3. VT323 太窄（0.4em），适合描述/元数据，不宜做主列表。
4. CJK 只能靠 Fusion Pixel（DotGothic16 缺简体常用字）。

### 4.3 推荐两套字体集

A. pixel（拉丁，约 180 KB）：fontBold=Silkscreen-Bold、fontRegular/fontLight=Silkscreen-Regular、fontLogo=PressStart2P。
B. pixel-cjk（中文安全，7.3 MB）：三个正文字体都用 fusion-pixel-12px-proportional-zh_hans.ttf，fontLogo 仍用 PressStart2P。

依据：ES 一个 fontPath 只有一个文件，无 fallback。中文界面 + 纯拉丁像素字 = 汉字空白。所以「像素 + 中文」必须走 B。

### 4.4 字号对齐表

ES 的 fontSize 是屏高比例（px = fontSize × screenHeight）。设计网格：Silkscreen/Press Start 2P = 8px，Fusion Pixel = 12px。

853x480（各 aspect-ratio 文件的基准）：

| 目标 px | fontSize | 用在哪 | 8px 网格 |
| --- | --- | --- | --- |
| 8 | 0.016667 | 极小提示 | 1x |
| 16 | 0.033333 | 帮助条、元数据、菜单正文、splash 标签 | 2x |
| 24 | 0.05 | logoText、大号正文 | 3x |
| 32 | 0.066667 | 系统名建议值 | 4x |
| 48 | 0.1 | 超大标题 | 6x |

1280x720：同比例值 → 0.0333 实际 24px（3x 可用）；0.05 → 36px（4.5x 不可），需 0.0444(32) / 0.0667(48) / 0.0889(64)。

必须处理的 3 个数字：

| 位置 | 现值 | 480p 实际 | 问题 | 建议 |
| --- | --- | --- | --- | --- |
| theme.xml:423 system-name | 0.1125 | 54px | 54/8=6.75 | 0.066667（32px）或 0.1（48px） |
| splash.xml:48 label | 0.04 | 19.2px | 非整数 | 0.033333（16px） |
| theme.xml:519 logoText | 0.05 | 24px | 已对齐 | 保持 |

风险：ES 用 FreeType 抗锯齿渲染，非整数倍会出灰边半像素。缓解＝只用 8/12 倍数 + 不做缩放动画。

---

## 5. 像素 splash 与装饰规格

### 5.1 splash 图规格

| 项 | 规格 |
| --- | --- |
| 画布 | 480p 用 853x480（16:9）/ 640x480（4:3）/ 720x720（1:1）；高清 1280x720 用整数倍放大不重绘 |
| 调色板 | 用 3.1 的 16 色，禁半透明渐变，导出 PNG-8（≤64 色） |
| 像素格 | 480p 用 4px 格（853/4≈213 格宽），高清 8px 格 |
| 构图 | 中央初音像素剪影（双马尾+领带几何）+ 下方 01 数字块 + 顶部倒三角；底 #0A0E12，主色 #39C5BB |
| 落盘 | _inc/images/pixel/miku-splash.png（可另出 -4x3 / -1x1 / -hd） |
| 用户覆盖 | 不动 resources/customizations；splash-screen:custom 仍归用户 |
| 许可 | 自绘几何像素人形，不用 Crypton 官方立绘 |

### 5.2 进度条

零素材做法：color 与 colorEnd 同色，让 ES 画纯色条（至少先去渐变）。
像素做法：bar-idle.png（4x12 块，底 #1A232B、边 #25332E）+ bar-active.png（#39C5BB 填充 + 1px #7FF7E8 高光）。

### 5.3 装饰清单

| 优先 | 装饰点 | 文件/行 | 做法 |
| --- | --- | --- | --- |
| P0 | 全屏底纹 | _inc/images/space.png（theme.xml:36 引用，tile） | 换成 16x16 像素网格（#0A0E12 底 + 每 8px 一颗 #121A1F 点） |
| P0 | 圆角/渐变归零 | 2.5 表 5 处 | 改值 |
| P0 | splash 像素图 + 像素标签字 | splash.xml:29-32,47-48 | 见 5.1/5.2 |
| P1 | 菜单窗硬边框 | theme.xml:767-770 | cornerSize 0 0 + color 081012（ES menuBackground 只支持 color/cornerSize，要描边需另加 image 层） |
| P1 | 列表选中块 | theme.xml:550-553 | selectorColor 39c5bb33 |
| P2 | 帮助键位图标 8 个 | _inc/images/help-*.svg | 6 单位像素格重绘 |
| P2 | 菜单图标 15 个 | _inc/images/menu-icon-*.svg | 同上 |
| P2 | 电池/网络 7 个 | _inc/images/battery-*.svg, network-*.svg | 同上 |
| P3 | 元数据/星级 6 个 | _inc/images/metadata-icon-*.svg | 同上 |
| P3 | 滚动音效 | _inc/sounds/scroll.wav | 换 8-bit 短音（不超过原时长） |

---

## 6. 实施拆解

1. 配色（colors.xml + theme.xml）
   - colors.xml 第 35 行后插入 miku 段（24 变量）
   - theme.xml:175-183 加 <include name="miku" displayName="Miku (Pixel)" />
   - 7 个新变量在 7 段配色 + resources/customizations/colors.xml 补齐
   - 抽掉 theme.xml:339,731,737,743,745,752,758,759 的硬编码白色
   - 验收：切 7 套配色菜单/系统计数文字都可见；miku 下无大面积纯白残留
2. 字体（fonts.xml + splash.xml + 新目录）
   - mkdir -p _inc/fonts/pixel
   - curl -sL -o _inc/fonts/pixel/PressStart2P-Regular.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/pressstart2p/PressStart2P-Regular.ttf
   - 同理下载 Silkscreen-Regular.ttf / Silkscreen-Bold.ttf
   - 可选 CJK：下 fusion zip 后解出 fusion-pixel-12px-proportional-zh_hans.ttf
   - sha256sum 与 4.1 表核对
   - 验收：fonts 子集出现 Pixel 选项；正文不溢出；splash 标签是像素字
3. splash + 装饰（splash.xml + _inc/images/pixel/）
   - 验收：splash-screen:default 下能看到像素图与纯色进度条，无圆角
4. 图标像素化（可选分批）
   - 验收：54x54 viewBox 不变、跟随 color 变量、无曲线
5. 集成验证：XML 全 well-formed（python xml.etree 或 xmllint）；无未定义变量；7 套配色无空元素；5 种宽高比不越界
6. README 更新

---

## 7. 研究侧验收自检

- 结构：theme.xml(801) / colors.xml(201) / fonts.xml(9) / splash.xml(53) / 5 个 aspect-ratio / _inc(1531 系统图、43 图标、4 字体、17 语言) 已读完归档
- 定制点：24 个颜色变量、10 处硬编码白色（行号见 2.2）、splash 5 处、圆角/渐变 5 处
- 配色：16 色调色板 + 24 变量映射 + 8 组对比度（最低文字对 6.65:1，正文 ≥9:1）
- 字体：5 个 OFL 字体实测可下载（200/体积/sha256）、1 个付费字体排除、全部度量、字号对齐表
- 中文缺口有实测证据（DotGothic16 缺「设」「戏」；Fusion Pixel 有）
- splash/装饰规格含画布、调色板、像素格、落盘路径、优先级

---

## 8. 风险与兼容

| 风险 | 影响 | 处理 |
| --- | --- | --- |
| ES 无字体 fallback | 中文界面用拉丁像素字 → 汉字空白 | 提供 pixel-cjk，README 明示 |
| Fusion Pixel 7.3MB | 主题体积 +7MB | 只放 zh_hans 单变体，放子目录，仅 pixel-cjk 引用 |
| 像素字非整数倍模糊 | 灰边糊 | 字号只用 8/12 倍数；logo 用 24/32/48 |
| Press Start 2P 过宽 | 游戏名溢出、行数不够 | 仅 fontLogo；正文 Silkscreen |
| 新变量在旧配色缺失 | 菜单变空 | 7 段 + customizations 全补；或用 miku-only 写死方案 |
| formatVersion 7 兼容 | 老 ES 不认 variables/subset | 不引入 formatVersion 8 特性 |
| api.github.com 403 / web_fetch SSRF | 下载脚本走错通道失败 | 一律 shell curl |
| OFL 保留字体名 | 改内部 name 表再分发违规 | 保留字体内部名，只改路径/文件名 |
| 初音版权 | 官方立绘授权风险 | 自绘几何像素人形 |

---

## 9. 证据附录（可复现）

命令：

base=https://raw.githubusercontent.com/google/fonts/main/ofl
for f in pressstart2p/PressStart2P-Regular.ttf silkscreen/Silkscreen-Regular.ttf silkscreen/Silkscreen-Bold.ttf dotgothic16/DotGothic16-Regular.ttf vt323/VT323-Regular.ttf; do
  curl -sL -o "$(basename $f)" -w "%{http_code} %{size_download} $(basename $f)\n" "$base/$f"
done
sha256sum *.ttf
curl -sL https://github.com/TakWolf/fusion-pixel-font/releases/expanded_assets/2026.11.10 | grep -oE "/TakWolf/fusion-pixel-font/releases/download/[^\"]*" | sort -u | head
curl -sL https://raw.githubusercontent.com/google/fonts/main/ofl/pressstart2p/OFL.txt | head -4
curl -sL https://raw.githubusercontent.com/TakWolf/fusion-pixel-font/master/LICENSE-OFL | head -8

实测输出（2026-11-19）：

200 PressStart2P-Regular.ttf 118204 034c77f1f05ec894
200 Silkscreen-Regular.ttf    32220 c845473330b94c20
200 Silkscreen-Bold.ttf       30632 768476aa712d4f5c
200 DotGothic16-Regular.ttf 2069236 3ad9af88726d42b4
200 VT323-Regular.ttf        153116 cf4de751ada78cea
fusion12.zip 51250684 aa6b4da3f80d95af...
fusion-pixel-12px-proportional-zh_hans.ttf 7316996 7e93fedda2c55bb3...

Press Start 2P: Copyright 2012 The Press Start 2P Project Authors (cody@zone38.net), with Reserved Font Name "Press Start 2P".
Silkscreen:     Copyright 2001 The Silkscreen Project Authors (https://github.com/googlefonts/silkscreen)
DotGothic16:    Copyright 2020 The DotGothic16 Project Authors (https://github.com/fontworks-fonts/DotGothic16)
VT323:          Copyright 2011, The VT323 Project Authors (peter.hull@oikoi.com)
Fusion Pixel:   Copyright (c) 2022, TakWolf (https://takwolf.com). SIL OFL 1.1
space.png: 16x16 RGB, 934 bytes（平铺底纹注入点）
