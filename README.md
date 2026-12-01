# Art Book Next 主题 · 初音未来像素版

一个模仿「咖啡桌画册」排版风格的 EmulationStation 主题，基于 [batocera-emulationstation](https://github.com/batocera-linux/batocera-emulationstation) 分支，适配 [Batocera](https://batocera.org/)（v40 及以上）、[Knulli](https://www.knulli.org/)、[RockNIX](https://rocknix.org/) 与 [RetroBat](https://www.retrobat.org/)。

本仓库是在 Art Book Next 基础上二次改造的**初音未来像素风**版本：配色、字体、启动画面、装饰层全部重做，其余排版逻辑与上游保持一致。

## 预览

下面的图是用本主题**真实配色值与真实字体文件**离屏渲染出来的页面模拟图（1280×720，由 [docs/render_all.py](docs/render_all.py) 生成），不是截图，但像素级对齐了配色与字号：

| 页面 | 文件 | 说明 |
| -- | -- | -- |
| 系统视图 | [system_view.png](docs/preview_all/system_view.png) | 居中标 logo、游戏数、底部系统轮播、右下初音立绘 |
| 游戏列表 | [basic_view.png](docs/preview_all/basic_view.png) | 居中大标题、全宽列表、青色选中块、右侧滚动条 |
| 详情视图 | [detailed_view.png](docs/preview_all/detailed_view.png) | 左栏列表 + 右侧封面/说明 + 底部元数据槽位 |
| 菜单 | [menu_view.png](docs/preview_all/menu_view.png) | 左侧菜单 + 像素图章图标 + 右下初音立绘 |
| 启动画面 | [splash_view.png](docs/preview_all/splash_view.png) | 像素画满屏 + MIKU / PIXEL EDITION 标题 + 进度条 |
| 全部拼图 | [_all.png](docs/preview_all/_all.png) | 上面五张的 2×3 拼接总览 |

> 这些图由脚本合成，用途是开发期自检与展示；实机上看到的是 EmulationStation 渲染的同一套配色/字体/装饰，但元素排布以主题 XML 为准。

## 初音像素改动

相对上游 Art Book Next，改动集中在五处，全部通过 `ifSubset` 开关隔离，不影响其它配色方案：

* **初音配色（`color-scheme:miku`）** — 在 [colors.xml](colors.xml) 中新增一套 `Miku (Pixel)` 配色，共 25 个变量。主色为初音青 `#39C5BB`，底色近黑 `#0A0E12`，面板 `#121A1F`，列表底 `#081012`，描边 `#25332E`；高光用薄荷色 `#7FF7E8` / `#A8FFF3`，点缀用樱花粉 `#FF5D8F` 与警示红 `#E23E57`。它在 `Color Scheme` 里排在**第一位**，全新安装即默认生效。原有 6 套配色（Default / Light / Steam OS / SNES / Famicom / OLED）保持原样，且七套都定义了完整变量集，切换配色不会出现文字没颜色的情况。
* **像素字体** — [fonts.xml](fonts.xml) 新增两组字体：`Pixel (CJK)` = Fusion Pixel 12px `zh_hans` 承担三个正文字体 + Press Start 2P 承担 logo；`Pixel (Latin)` = Silkscreen Regular/Bold + Press Start 2P。`theme.xml` 中的字体子集顺序为 `pixel-cjk`（默认）→ `pixel` → `default` → `custom`。之所以默认用 CJK 版，是因为 EmulationStation **没有字体回退机制**：一个 `fontPath` 就是一个文件，纯拉丁像素字体会把界面里的中日文压成方块。
* **像素启动画面** — [splash.xml](splash.xml) 不再是一片纯色，而是满屏像素画。1280×720 的合成图 `_inc/images/pixel/miku-splash.png` 由 [docs/make_art.py](docs/make_art.py) 从源立绘 `_inc/images/pixel/miku-art.png` 生成：24px 点阵底纹、右侧 `NEAREST` 放大到 620px 高的立绘、中部与左侧压暗渐层、Press Start 2P + Silkscreen 排出的 `MIKU / PIXEL EDITION / 16-BIT BOOK THEME` 标题块；进度条保留 `#39C5BB` 填充但去掉渐变，标签换成 Silkscreen。
* **初音装饰层** — `theme.xml` 在 `system` 视图（`pos 0.88 0.77`，`size 0.16`，zIndex 3）与 `menu` 视图（`pos 0.87 0.72`，`size 0.22`）各插入一个静态 `<image name="miku-artwork" ifSubset="color-scheme:miku">`，指向 `_inc/images/pixel/miku-art.png`。该 PNG 是已抠掉背景的 RGBA 立绘（678×742，透明区占 65%），原始未去背图另存为 `miku-art-src.png`。因为整层都以 `color-scheme:miku` 为条件，其它配色下渲染结果与上游完全一致。system 视图的 `pos` 从 0.80 收到 0.77，是为了让立绘底部（约 610px）与底部 helpbar（638px 起）之间留出 27px 间隙，不被压住。
* **像素化装饰** — 圆角与渐变归零（`cornerSize` 20 20 → `0 0`、`roundCorners` 0.02 → `0`、`scrollbarCorner` 0.5 → `0`），平铺面板纹理 `_inc/images/space.png` 重绘成 16×16 像素点阵，并在 miku 子集下覆盖菜单选中块 `#2E9E96`、列表选中块 `#39C5BB33`、滚动条 `#39C5BB44`、元数据文字 `#A8FFF3`、正文 `#D8F7F4`。

### 如何还原成上游外观

* `User Interface Settings > Theme Configuration > Color Scheme` → 选 `Default`（或 `Light`、`Steam OS`、`SNES`、`Famicom`、`OLED`）即可回到原配色。
* `... > Fonts` → 选 `Default` 回到原来的 Roboto / ChangaOne 字体。
* `... > Splash Screen` → 选 `Custom` 使用你自己的 `splash.png` / `splash.jpg`；像素画是 `Default` 选项。

### 像素字体注意事项

* 字体文件与许可见 [resources/fonts](resources/fonts)；[resources/fonts/README.md](resources/fonts/README.md) 里记录了文件哈希、字形覆盖范围、实测度量值和下载脚本，`preview-sample.png` 是各档字号的字形证据图。
* 像素字体只在设计字号的整数倍上才不发虚（Silkscreen 与 Press Start 2P 是 8px，Fusion Pixel 是 12px）。480p 屏幕上对应 `fontSize` 为 `0.033333`（16px）、`0.05`（24px）、`0.066667`（32px）、`0.1`（48px）。落在非整数倍的尺寸会被字体光栅器画出灰色边缘像素——这是正常现象，觉得碍眼就调 `Font Size`。
* `fontLogo` 用 Press Start 2P，每个字形都是 1em 宽，所以过长的系统名会很宽。像素标题就是这个味道，属于有意为之。
* 改造调研（色板、对比度、字体选型依据）在 [docs/miku-plan.md](docs/miku-plan.md)。

### 校验与渲染脚本

全部脚本在 [docs/](docs/)，都是纯 Python + Pillow 实现，不依赖主题运行环境：

| 脚本 | 作用 |
| -- | -- |
| [verify-theme.py](docs/verify-theme.py) | 校验 XML 结构、引用路径是否存在、配色/字体变量集是否完整、像素资源尺寸是否合法。`python docs/verify-theme.py`，无需第三方包 |
| [make_art.py](docs/make_art.py) | 从 `miku-art.png` 合成启动画面 `miku-splash.png` |
| [cutout.py](docs/cutout.py) | 把 `miku-art-src.png` 抠成透明底 RGBA（四边泛洪 + 边缘柔化），输出 `miku-art.png` |
| [check_cutout.py](docs/check_cutout.py) | 校验抠图落位：按各视图的 pos/size 推算贴图框，统计不透明像素占比是否与预期一致 |
| [render_all.py](docs/render_all.py) | 生成上面五张预览图，并内建自检：越界、溢出、裁剪区空白、CJK 缺字、图标空块、helpbar 键帽溢出/重叠 |
| [fetch_booru.py](docs/fetch_booru.py) | 从 Safebooru 按 `hatsune_miku pixel_art` 标签抓候选立绘，打分排序后输出到 `docs/miku_candidates/` |
| [package.py](docs/package.py) | 打成可分发的 zip：顶层目录 `art-book-next/`，自动跳过 `.git`、`.agent-teams`、`dist`、缓存与临时文件，并在包里附带中文《安装说明.txt》；打包后打印 sha256 并做 testzip 完整性自检 |

`python docs/render_all.py` 会打印每个视图的 `problems` 列表与全局 `cjk_missing`，正常应为空数组。

## 打包分发

```bash
python docs/package.py        # 需要 Pillow 之外的依赖：无，仅标准库
```

输出到 `dist/art-book-next-miku-pixel-<日期>.zip`，解压后得到 `art-book-next/` 主题目录，直接丢进 `themes/` 即可用：

| 平台 | 放到 |
| -- | -- |
| Batocera / Knulli | `/userdata/themes/` |
| RockNIX | `/roms/_userdata/themes/` |
| RetroBat | `C:\RetroBat\emulationstation\.emulationstation\themes\` |

包里已含中文《安装说明.txt》（解压后位于主题目录根下），收到的人不用读 README 也能装好。当前成品包约 282 MB —— 大头是 287 MB 的系统插画 PNG，PNG 本身已压缩，所以 zip 只能再压掉 3%；想减小体积就删掉用不到的插画集（`_inc/systems/artwork-circuit`、`artwork-noir` 等），但需同步改 `theme.xml` 里的 `System Artwork` 子集。

> `dist/` 已在 `.gitignore` 中忽略，避免几百 MB 的包被误提交。

## 主题配置

以下选项可在主菜单 `User Interface Settings > Theme Configuration` 中直接修改：

| 设置项 | 说明 | 可选值 |
| -- | -- | -- |
| Distribution | 决定去哪个目录找自定义文件 | `Batocera/Knulli`、`RockNIX`、`RetroBat` |
| Aspect Ratio | 选择与屏幕匹配的长宽比。正常情况下会自动设置，只有在布局看起来错位或间距异常时才需要手动指定 | `16:9`、`16:10`、`4:3`、`3:2`、`1:1` |
| System Artwork | 系统视图上展示的插画集 | `Default`、`Noir`、`Custom`、`Custom (Fullscreen)` |
| System Logos | 所有视图使用的 logo 集 | `Default`、`Custom` |
| Game Artwork | 游戏封面用哪种图。素材来自刮削器里你选的项目：`Image` 用 `Image Source` 抓到的那张；`Image (Cropped)` 把同图放大裁切铺满；`Boxart` 用 `Box Source` 抓到的盒绘图 | `Image`、`Image (Cropped)`、`Boxart`、`Logo` |
| Game Metadata | 是否显示元数据（介绍、发售日期等） | `On`、`Off` |
| Fonts | 全主题使用的字体 | `Pixel (CJK)`、`Pixel (Latin)`、`Default`、`Custom` |
| Font Size | 全主题文字字号 | `Default`、`Small`、`Large`、`Extra Large` |
| Color Scheme | 主题配色。内置多套可选，也可用自定义（选 `custom`）；自定义方法见下面 [主题自定义](#主题自定义) | `Miku (Pixel)`、`Default`、`Light`、`Steam OS`、`SNES`、`Famicom`、`OLED`、`Custom` |
| Splash Screen | 启动画面开关（EmulationStation 启动 / 扫描 ROM 时显示） | `Default`、`Custom` |

### 其它影响外观的 ES 设置

* `User Interface Settings > Show Clock` — 开关系统时钟显示。
* `User Interface Settings > On-Screen Help` — 开关底部的按键提示栏（主题会自动适配可用空间）。
* `User Interface Settings > Show Battery Status` — 选择电量显示的样式。

## 主题自定义

Art Book Next 允许不改源 XML 就替换系统插画、配色、logo 和字体，这样主题升级时你的自定义不会丢。

### 先做这一步

* 确认 `Distribution` 设置与你的系统一致（Batocera/Knulli 或 RetroBat）。
* 该设置决定自定义文件放在哪：
    * Batocera / Knulli = `/userdata/theme-customizations/art-book-next/`
    * RockNIX = `/roms/_userdata/theme-customizations/art-book-next/`
    * RetroBat = `C:\\RetroBat\\emulationstation\\.emulationstation\\theme-customizations\\art-book-next\\`
* 先按你的平台建好这个目录，再做下面各项。

### 背景插画

系统视图上的插画可以换成你自己的图。

#### 斜切插画（angled）

* 用主题 `resources/customizations` 目录下提供的遮罩模板来做图，主流修图软件都能用。
* 导出为透明背景 PNG。
* 在上面建好的目录里再建一个 `artwork` 文件夹，把图放进去。
* 文件名可以是：
    * `_default.png`
    * `${system.theme}.png`
    主题按这个顺序查找；某个文件不存在时回退到主题内置图。这样你可以只替换想换的系统，其余系统仍有图。
    * `_default.png` 既可以当作所有系统共用的一张图，也可以当作你没单独做图的系统的兜底（替代主题自带的兜底图）。
    * `${system.theme}.png` 按系统名命名。比如要替换 `snes` 的插画，就在 artwork 目录里放一张 `snes.png`。
* 图片就位后，把 `System Artwork` 改成 `Custom` 生效。

#### 全屏插画（fullscreen）

* 在同一目录下建 `artwork-fullscreen` 文件夹并放图。
* 文件名可以是：
    * `_default.png`
    * `_default.jpg`
    * `${system.theme}.png`
    * `${system.theme}.jpg`
    主题按这个顺序查找。规则与上面一致：`_default.*` 是通用图或兜底图，`${system.theme}.*` 针对单个系统。
* 图片就位后，把 `System Artwork` 改成 `Custom (Fullscreen)` 生效。

### 启动画面

* 把图放到前面建好的目录（不用建子文件夹）。
* 文件名可以是 `splash.png` 或 `splash.jpg`。
* 放好后把 `Splash Screen` 改成 `Custom` 生效。

### 配色方案

* 下载模板：[resources/customizations/colors.xml](resources/customizations/colors.xml)。
* 放到前面建好的目录，文件名必须是 `colors.xml`。
* 按喜好改模板里的值。模板里的变量名尽量做到自解释；不确定某个属性管哪里可以直接问。
* 改完后在主题配置里把 `Color Scheme` 改成 `Custom`。

### 系统 Logo

* 在目录下建 `logos` 文件夹并放图。
* 文件名可以是 `${system.theme}.svg` 或 `${system.theme}.png`，主题按此顺序查找；找不到就回退主题内置 logo，因此可以只替换部分系统。
* 放好后把 `System Logos` 改成 `Custom` 生效。

### 字体

主题定义了四类字体，可分别替换：

* Bold：时钟、电量、游戏列表、游戏数量、发售日期、游玩时长、游玩次数、菜单项
* Regular：游戏介绍、菜单分组
* Light：菜单页脚
* Logo：没有 logo 图时用于显示系统名

操作步骤：

* 下载模板：[resources/customizations/fonts.xml](resources/customizations/fonts.xml)。
* 放到目标目录，文件名必须是 `fonts.xml`。
* 在同目录建 `fonts` 子文件夹，把每类字体的文件放进去。
* 把各个字体文件名写进 `fonts.xml`。
* 最后把 `Fonts` 设置改成 `Custom` 生效。

## 附加说明

### 媒体刮削

想让封面效果最好，内置刮削器建议这样设：

* Image Source = `Screenshot`
* Box Source = `Box 2D`
* Logo Source = `Wheel`

### 其它 ES 分支

* 如果你用的是 ES-DE，请使用 [ES-DE 版](https://github.com/anthonycaccese/art-book-next-es-de)，开箱可用，并且额外支持导航音效集。

## 致谢

* 大部分系统 logo 取自 Dan Patrick 的高质量重绘作品（[archive.org](https://archive.org/details/console-logos-professionally-redrawn-plus-official-versions)），我逐个改成了 EmulationStation 当前 SVG 支持的形式。
* ChangaOne 字体作者 [Eduardo Tunni](https://www.fontsquirrel.com/fonts/changa)。
* 初音像素版新增的像素字体，全部为 SIL Open Font License 1.1（许可全文在 [resources/fonts/licenses](resources/fonts/licenses)）：
    * [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P)，作者 CodeMan38 —— 两个像素字体组里的 `fontLogo`
    * [Silkscreen](https://fonts.google.com/specimen/Silkscreen)，作者 Jason Kottke —— `Pixel (Latin)` 的粗体与常规正文
    * [VT323](https://fonts.google.com/specimen/VT323)，作者 Peter Hull —— 作为窄体像素备选随包附带，未接入字体槽
    * [Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font) 12px 比例宽 `zh_hans`，作者 TakWolf —— `Pixel (CJK)` 的全部正文字体
    * 字体二进制未作任何修改，并保留原始保留字体名（Reserved Font Name），符合 OFL 要求。
* 立绘 `_inc/images/pixel/miku-art.png` 来自 Safebooru 的第三方同人像素画（标签 `hatsune_miku pixel_art`），在此仅作为主题占位素材分发，正式发布前建议换成你自己的图；未去背原图存为 `miku-art-src.png`，启动画面 `miku-splash.png` 由 [docs/make_art.py](docs/make_art.py) 从立绘合成。初音未来（Hatsune Miku）版权归 Crypton Future Media 所有。
* Auto-Collection Genre 背景图由 [@nautipuss](https://github.com/nautipuss) 制作。
* 元数据图标来自 [FontAwesome](https://fontawesome.com/search?o=r&m=free)。
* `Noir` 系统插画集由 [tenlevels](https://www.reddit.com/user/tenlevels/) 在 f8less 协助下制作，灵感来自 chicuelo 的 Epic Noir 主题。
* 感谢 [GenoCL](https://genocl.carrd.co/) 提出的多插画系统视图思路，这让我在搭建时换了种方式思考 ES 主题，成品效果非常棒。

## 许可证

Creative Commons CC-BY-NC-SA — https://creativecommons.org/licenses/by-nc-sa/2.0/
你可以自由分享与改编本主题，条件是保留对本项目（及上述致谢）的署名，并且你发布的修改也沿用同样的许可条款。

[resources/fonts](resources/fonts) 里的像素字体**不受** CC-BY-NC-SA 覆盖：它们仍遵循 SIL Open Font License 1.1，允许随主题打包与再分发，前提是许可全文一同附带，且字体本身不被单独售卖。

感谢你看到这里。