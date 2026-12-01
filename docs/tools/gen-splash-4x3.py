
from PIL import Image, ImageDraw, ImageFont
import shutil, os

SRC = "_inc/images/pixel/miku-splash.png"
BAK = "_inc/images/pixel/miku-splash-16x9.png"
if not os.path.exists(BAK):
    shutil.copy2(SRC, BAK)

src = Image.open(SRC).convert("RGB")
print("src", src.size)
# 采样背景与文字颜色
bg = src.getpixel((5, 5))
print("bg", bg)

W, H = 960, 720   # 4:3
im = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(im)

# 立绘：裁出右侧人物区，等比缩放到高度 ~660
art = src.crop((628, 6, 1214, 714))
print("art", art.size)
ah = 660
aw = int(art.width * ah / art.height)
art2 = art.resize((aw, ah), Image.LANCZOS)
im.paste(art2, (W - aw - 14, H - ah - 8))

# 文字块（左）
c1 = (0x39, 0xC5, 0xBB)
c2 = (0x7F, 0xF7, 0xE8)
c3 = (0xA8, 0xFF, 0xF3)
f_logo = ImageFont.truetype("resources/fonts/PressStart2P-Regular.ttf", 78)
f_sub  = ImageFont.truetype("resources/fonts/Silkscreen-Bold.ttf", 40)
f_sml  = ImageFont.truetype("resources/fonts/Silkscreen-Regular.ttf", 22)
x = 56
y = 150
d.text((x, y), "MIKU", font=f_logo, fill=c1)
y += 118
d.text((x, y), "PIXEL EDITION", font=f_sub, fill=c2)
y += 56
d.line((x + 2, y, x + 300, y), fill=(0x2E, 0x9E, 0x96), width=3)
y += 18
d.text((x, y), "16-BIT BOOK THEME", font=f_sml, fill=c3)

print("text width block ends near x=", x + 300)
im.save("_inc/images/pixel/miku-splash.png")
print("saved", im.size)

# 模拟 4:3 屏 640x480 contain 渲染（等比缩放整屏）
sim = im.resize((640, 480), Image.LANCZOS)
sim.save("docs/_sim_splash43.png")
print("sim ok")
