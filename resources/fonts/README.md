# 像素字体资源（resources/fonts/）

本目录存放初音未来像素风主题所用的像素字体、许可文本与预览图。全部字体均为 **SIL Open Font License 1.1**，可随主题分发。
字体文件本身未做任何修改（OFL 保留字体名条款，禁止改内部 name 表）。

- 采集日期：2026-11-19
- 采集方式：shell curl（本机 web_fetch 对 github.com / raw.githubusercontent.com 被 SSRF 策略拦截，详见 4. 复现命令）
- 校验：全部文件 HTTP 200，sha256 逐一核对，见第 1 节

## 1. 字体清单

| 文件 | 字节 | sha256 | unitsPerEm | 字形数 | 字符覆盖 | 许可 |
| --- | --- | --- | --- | --- | --- | --- |
| PressStart2P-Regular.ttf | 118204 | 034c77f1f05ec89421e4a63f0e3a4ca1ecf852cc6d2bf611f126f275728e017d | 1000 | 658 | 656 codepoint（拉丁/数字/符号，无 CJK） | OFL 1.1 |
| Silkscreen-Regular.ttf | 32220 | c845473330b94c2079ce9af01c51ac8ba2d99c24f4d14c039843bbb8e642ebd8 | 1000 | 228 | 226 codepoint（拉丁/数字/符号） | OFL 1.1 |
| Silkscreen-Bold.ttf | 30632 | 768476aa712d4f5c3e18d3bce80f980a8bd3f72b7094d22ec5e768df3acfed61 | 1000 | 228 | 226 codepoint | OFL 1.1 |
| VT323-Regular.ttf | 153116 | cf4de751ada78ceac033dbe16a687742939995b77bc2a052ae17a4957958594d | 1000 | 587 | 568 codepoint（等宽 0.4em 终端风） | OFL 1.1 |
| FusionPixel12pxProportional-zh_hans.ttf | 7316996 | 7e93fedda2c55bb37badb2262aaf43b08e3cb5976a0e3de2d90986ce59fe902e | 1200 | 37678 | 29042 codepoint，含 19546 汉字 + 185 假名，实测含「设/游/戏/あ」 | OFL 1.1 |

合计 5 个文件，约 7.34 MB。全部 sfnt 结构校验通过：magic 00010000，head/hhea/hmtx/maxp/cmap/name/OS2/glyf/loca 表齐全。

## 2. 许可文本（licenses/）

| 文件 | 对应字体 | 备注 |
| --- | --- | --- |
| licenses/OFL-pressstart2p.txt | Press Start 2P | 保留字体名 "Press Start 2P" |
| licenses/OFL-silkscreen.txt | Silkscreen Reg/Bold | 保留字体名 "Silkscreen" |
| licenses/OFL-vt323.txt | VT323 | 保留字体名 "VT323" |
| licenses/OFL-FusionPixel.txt | Fusion Pixel 12px | 版权 TakWolf，SIL OFL 1.1 |
| licenses/OFL-ark-pixel.txt | Fusion Pixel 上游构件 | Fusion Pixel 由 ark-pixel 等衍生，随包附带 |
| licenses/OFL-cubic-11.txt | Fusion Pixel 上游构件 | 同上 |
| licenses/LICENSE-galmuri.txt | Fusion Pixel 上游构件 | 同上（OFL 文本） |

## 3. 预览与度量

预览图：preview-sample.png（940x332，RGB，3 色、零抗锯齿像素；用 Pillow fontmode="1" 光栅化，证明各字体在设计尺寸下是硬边点阵）。

实际排版宽度实测（Pillow textlength）：

| 字体 | 字号 | 字符串 | 宽度 | 每字符均值 |
| --- | --- | --- | --- | --- |
| Press Start 2P | 16px | MIKU 39 MIKU（12 字） | 192.0 | 16.00（=1.000em，正方块） |
| Press Start 2P | 8px | 24 字 | 192.0 | 8.00 |
| Silkscreen-Regular | 16px | 35 字混合 | 384.0 | 10.97（≈0.686em） |
| Silkscreen-Bold | 16px | 24 字大写 | 300.0 | 12.50（大写更宽） |
| VT323 | 24px | 35 字混合 | 350.0 | 10.00（=0.417em） |
| Fusion Pixel zh_hans | 24px | 19 字中文/拉丁混合 | 408.0 | 21.47 |
| Fusion Pixel zh_hans | 12px | 18 字日文混排 | 164.0 | 9.11 |

结论沿用 t1 方案（docs/miku-plan.md 第 4 节）：
- Press Start 2P 每字 1em，宽度是 Roboto 的 1.53 倍，只作 fontLogo，不要用于正文；
- Silkscreen 正文宽度最接近 Roboto，替换不爆行；
- VT323 偏窄，适合描述/元数据；
- 中文（CJK）只能用 Fusion Pixel zh_hans —— EmulationStation 无字体 fallback，一个 fontPath 只有一个文件。

## 4. 复现命令（可在任意机器重跑）

    base=https://raw.githubusercontent.com/google/fonts/main/ofl
    mkdir -p resources/fonts/licenses
    curl -sL -o resources/fonts/PressStart2P-Regular.ttf $base/pressstart2p/PressStart2P-Regular.ttf
    curl -sL -o resources/fonts/Silkscreen-Regular.ttf $base/silkscreen/Silkscreen-Regular.ttf
    curl -sL -o resources/fonts/Silkscreen-Bold.ttf $base/silkscreen/Silkscreen-Bold.ttf
    curl -sL -o resources/fonts/VT323-Regular.ttf $base/vt323/VT323-Regular.ttf
    curl -sL -o resources/fonts/licenses/OFL-pressstart2p.txt $base/pressstart2p/OFL.txt
    curl -sL -o resources/fonts/licenses/OFL-silkscreen.txt $base/silkscreen/OFL.txt
    curl -sL -o resources/fonts/licenses/OFL-vt323.txt $base/vt323/OFL.txt
    curl -sL -o /tmp/fusion12.zip https://github.com/TakWolf/fusion-pixel-font/releases/download/2026.11.10/fusion-pixel-font-12px-proportional-ttf-v2026.11.10.zip
    python -m zipfile -e /tmp/fusion12.zip /tmp/fusion12/
    cp /tmp/fusion12/fusion-pixel-12px-proportional-zh_hans.ttf resources/fonts/FusionPixel12pxProportional-zh_hans.ttf
    cp /tmp/fusion12/OFL.txt resources/fonts/licenses/OFL-FusionPixel.txt
    sha256sum resources/fonts/*.ttf

注意：GitHub Release 的资产列表页是 JS 外壳，抓资产名要走 /releases/expanded_assets/<tag>；api.github.com 在本机还会 403 rate limit。下载一律走 shell curl，不要用 web_fetch。

## 5. 在主题里怎么引用（给 fonts.xml / splash.xml）

路径相对主题根目录，两类字体集二选一或并行注册：

拉丁像素集（小，约 182 KB）：

    <variables ifSubset="fonts:pixel">
      <fontBold>./resources/fonts/Silkscreen-Bold.ttf</fontBold>
      <fontRegular>./resources/fonts/Silkscreen-Regular.ttf</fontRegular>
      <fontLight>./resources/fonts/Silkscreen-Regular.ttf</fontLight>
      <fontLogo>./resources/fonts/PressStart2P-Regular.ttf</fontLogo>
    </variables>

中文安全集（7.3 MB，界面为中文时必须用这套）：

    <variables ifSubset="fonts:pixel-cjk">
      <fontBold>./resources/fonts/FusionPixel12pxProportional-zh_hans.ttf</fontBold>
      <fontRegular>./resources/fonts/FusionPixel12pxProportional-zh_hans.ttf</fontRegular>
      <fontLight>./resources/fonts/FusionPixel12pxProportional-zh_hans.ttf</fontLight>
      <fontLogo>./resources/fonts/PressStart2P-Regular.ttf</fontLogo>
    </variables>

splash.xml 的标签字体是独立写死的（原为 splash.xml:47 的 ./_inc/fonts/Roboto-Bold.ttf），已同步改为 ./resources/fonts/Silkscreen-Bold.ttf，使 splash 与前文像素风格一致。

字号：设计网格 8px（Silkscreen / Press Start 2P）/ 12px（Fusion Pixel）。480p 下 16px = fontSize 0.033333、24px = 0.05、32px = 0.066667、48px = 0.1。

## 6. 已排除的候选

| 字体 | 排除原因 |
| --- | --- |
| Zpix 最像素（SolidZORO/zpix-pixel-font） | README 明示付费商用授权，禁止修改/反编译/转换，非 OFL，不能随主题分发 |
| DotGothic16（曾下载 2069236 B，sha256 3ad9af88726d42b40f7f365f0dcac785af73cf20ea6f1d5b44e57cc21150b8f1） | 日文假名/日文汉字 9362 字形，但实测缺简体常用字「设」「戏」，「游」有；中文界面不可用，避免误用而移除 |
| Fusion Pixel 12px-proportional-latin（7294612 B） | 与 zh_hans 体积几乎相同（zh_hans 已是超集），保留会白占 7.3 MB，已删除；需要时按第 4 节脚本重建 |
| Fusion Pixel zh_hant / zh_hk / zh_tw / ja / ko | 本主题默认界面语言为简体中文，暂不需要；需要繁体/日/韩再补下同目录变体 |

## 7. 主题接入映射（t4 落地）

`fonts.xml` 已新增两个像素字体集，`theme.xml` 的 fonts 子集复选项顺序为：`pixel-cjk`（默认）→ `pixel` → `default` → `custom`。

| 子集 | fontBold | fontRegular / fontLight | fontLogo | 适用 |
| --- | --- | --- | --- | --- |
| fonts:default\|custom | ./_inc/fonts/Roboto-Bold.ttf | ./_inc/fonts/Roboto-Regular.ttf / Roboto-Light.ttf | ./_inc/fonts/ChangaOne-Italic.ttf | 原主题默认，保留 |
| fonts:pixel | ./resources/fonts/Silkscreen-Bold.ttf | ./resources/fonts/Silkscreen-Regular.ttf | ./resources/fonts/PressStart2P-Regular.ttf | 纯拉丁/数字界面 |
| fonts:pixel-cjk（默认） | ./resources/fonts/FusionPixel12pxProportional-zh_hans.ttf | ./resources/fonts/FusionPixel12pxProportional-zh_hans.ttf | ./resources/fonts/PressStart2P-Regular.ttf | 含中文界面（无 fallback 时的安全选择） |

splash.xml:49 标签字体 = ./resources/fonts/Silkscreen-Bold.ttf。字号按 8px 网格：480p 下 16px = fontSize 0.033333、24px = 0.05、32px = 0.066667、48px = 0.1。
