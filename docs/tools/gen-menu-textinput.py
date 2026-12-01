
from PIL import Image, ImageDraw

def make(active=False):
    S = 96
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    border = (0x7F, 0xF7, 0xE8, 255) if active else (0x39, 0xC5, 0xBB, 255)
    fill = (0x0C, 0x1A, 0x1E, 255) if active else (0x07, 0x11, 0x14, 255)
    r = 10
    # 深色底 + 青绿描边（圆角矩形）
    d.rounded_rectangle((2, 2, S - 3, S - 3), radius=r, fill=fill, outline=border, width=3)
    # 像素角点装饰
    c = border
    for (x, y) in [(7, 7), (S - 13, 7), (7, S - 13), (S - 13, S - 13)]:
        d.rectangle((x, y, x + 5, y + 5), fill=c)
    return im

make(False).save("_inc/images/menu-textinput.png")
make(True).save("_inc/images/menu-textinput-active.png")
print("done")
