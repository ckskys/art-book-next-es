# -*- coding: utf-8 -*-
"""把本主题打包成可分发的 zip（顶层目录 art-book-next，解压即可丢进 themes）。"""
import os, sys, zipfile, hashlib, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = "art-book-next"
OUTDIR = os.path.join(ROOT, "dist")

SKIP_DIRS = {".git", ".agent-teams", "dist", "__pycache__", ".idea", ".vscode", "miku_candidates", "node_modules"}
SKIP_FILES = {".DS_Store", "Thumbs.db", "desktop.ini", "preview-sample.png.orig"}
SKIP_EXT = {".zip", ".pyc", ".log", ".tmp"}

INSTALL = """初音未来像素版主题（Art Book Next fork）— 安装说明
====================================================

1) 解压
   把压缩包里的 art-book-next 文件夹整个解压到你的主题目录：
     Batocera / Knulli : /userdata/themes/
     RockNIX           : /roms/_userdata/themes/
     RetroBat          : C:\\RetroBat\\emulationstation\\.emulationstation\\themes\\

   最终结构应为 .../themes/art-book-next/theme.xml（theme.xml 直接在主题文件夹里，
   不要多套一层目录）。

2) 启用
   重启 EmulationStation，进入：
     User Interface Settings > Theme Configuration
   - Color Scheme 选 Miku (Pixel)   ← 初音配色
   - Fonts       选 Pixel (CJK)     ← 像素字体（含中文）
   - Splash Screen 保持 Default     ← 像素启动画面

3) 注意
   - Fusion Pixel 字体约 7 MB，首次进入某视图时解析稍慢，之后走缓存。
   - 480p 屏幕建议字号用 Default；像素字体在 16/24/32/48 px 这几个整数档最清爽。
   - 想还原成上游原貌：Color Scheme → Default，Fonts → Default。
   - 想换掉右下角立绘：替换 _inc/images/pixel/miku-art.png（透明底 PNG）即可，
     启动画面请再跑一次 docs/make_art.py，或直接替换 miku-splash.png。

4) 详细说明
   见主题内 README.md（中文）与 docs/ 目录下的校验、渲染脚本。
"""

def keep(rel, name, is_dir):
    if is_dir and name in SKIP_DIRS:
        return False
    if not is_dir:
        if name in SKIP_FILES:
            return False
        if os.path.splitext(name)[1].lower() in SKIP_EXT:
            return False
        if name.startswith("~$"):
            return False
    return True

def main():
    os.makedirs(OUTDIR, exist_ok=True)
    stamp = time.strftime("%Y%m%d")
    out = os.path.join(OUTDIR, "art-book-next-miku-pixel-%s.zip" % stamp)

    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if keep("", d, True))
        for fn in sorted(filenames):
            ap = os.path.join(dirpath, fn)
            rel = os.path.relpath(ap, ROOT).replace(os.sep, "/")
            if not keep(rel, fn, False):
                continue
            files.append((ap, rel))

    total_raw = sum(os.path.getsize(ap) for ap, _ in files)
    t0 = time.time()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        z.writestr(TOP + "/安装说明.txt", INSTALL.encode("utf-8"))
        for i, (ap, rel) in enumerate(files, 1):
            z.write(ap, TOP + "/" + rel)
            if i % 400 == 0:
                print("  packed %d/%d (%.0fs)" % (i, len(files), time.time() - t0), flush=True)

    size = os.path.getsize(out)
    print("files packed : %d (+1 install note)" % len(files))
    print("raw          : %.1f MB" % (total_raw / 1048576.0))
    print("zip          : %.1f MB  (%.0f%%)" % (size / 1048576.0, size * 100.0 / max(total_raw, 1)))
    print("elapsed      : %.0fs" % (time.time() - t0))
    print("output       : %s" % out)
    h = hashlib.sha256()
    with open(out, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    print("sha256       : %s" % h.hexdigest())

    # 完整性自检
    with zipfile.ZipFile(out) as z:
        bad = z.testzip()
        names = z.namelist()
        key = ["%s/theme.xml" % TOP, "%s/colors.xml" % TOP, "%s/fonts.xml" % TOP,
               "%s/splash.xml" % TOP, "%s/README.md" % TOP,
               "%s/_inc/images/pixel/miku-art.png" % TOP,
               "%s/_inc/images/pixel/miku-splash.png" % TOP,
               "%s/resources/fonts/FusionPixel12pxProportional-zh_hans.ttf" % TOP]
        missing = [k for k in key if k not in names]
        stray = [n for n in names if n.split("/")[1:2] and n.split("/")[1] in SKIP_DIRS]
        print("entries      : %d" % len(names))
        print("testzip      : %s" % ("OK" if bad is None else "CORRUPT at " + str(bad)))
        print("key files    : %s" % ("all present" if not missing else "MISSING " + str(missing)))
        print("stray paths  : %s" % ("none" if not stray else str(stray[:5])))
    return 0

if __name__ == "__main__":
    sys.exit(main())
