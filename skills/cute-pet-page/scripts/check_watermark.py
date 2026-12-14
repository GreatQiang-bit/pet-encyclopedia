# -*- coding: utf-8 -*-
"""查图片里的水印（提交前必做）。

图库水印分两种：有文字的（VCG、dreamstime、shutterstock…），OCR 能抓到；
极淡的半透明大字，OCR 经常抓不到，只能靠眼睛看。

用法:
    python check_watermark.py --dir pets/hamster           # 自动：有 mediakit-cli 就 OCR，否则出拼图
    python check_watermark.py --dir pets/hamster --mode sheet   # 强制出拼图
    python check_watermark.py --dir pets/hamster --zoom assets/hero.jpg   # 按原分辨率裁开看细节

输出都在 <dir>/_check/ 下（已加进 .gitignore，不要提交）:
    sheet.jpg       全部图片的拼图，带文件名
    zoom_<name>_1/2/3.jpg   某张图左中右三段的原尺寸裁切
依赖:
    拼图和裁切需要 Pillow：pip install pillow
"""
import argparse, glob, json, os, shutil, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("--dir", required=True, help="宠物目录，如 pets/hamster")
ap.add_argument("--mode", choices=["auto", "ocr", "sheet"], default="auto")
ap.add_argument("--min-conf", type=float, default=0.3)
ap.add_argument("--zoom", help="只看某一张：传它在 --dir 下的相对路径，如 assets/hero.jpg")
a = ap.parse_args()

d = os.path.abspath(a.dir)
out = os.path.join(d, "_check")
files = sorted(p for ext in ("jpg", "jpeg", "png", "webp")
               for p in glob.glob(os.path.join(d, "assets", "*." + ext)))
if a.zoom:
    files = [os.path.join(d, a.zoom)]
if not files:
    sys.exit("没找到图片: " + os.path.join(d, "assets"))


def need_pillow():
    try:
        from PIL import Image, ImageDraw
        return Image, ImageDraw
    except ImportError:
        sys.exit("需要 Pillow：pip install pillow")


def zoom(path):
    Image, ImageDraw = need_pillow()
    im = Image.open(path).convert("RGB")
    w, h = im.size
    stem = os.path.splitext(os.path.basename(path))[0]
    for i in range(3):
        box = (w * i // 3, h // 4, w * (i + 1) // 3, h * 3 // 4)  # 取上下各去掉 1/4 的中段
        crop = im.crop(box)
        if crop.width > 1400:
            crop = crop.resize((1400, int(crop.height * 1400 / crop.width)))
        p = os.path.join(out, f"zoom_{stem}_{i + 1}.jpg")
        crop.save(p, quality=92)
        print("ZOOM", p, "原图尺寸", (w, h))


def sheet():
    Image, ImageDraw = need_pillow()
    tw, th, cols, label = 560, 400, 3, 26
    rows = (len(files) + cols - 1) // cols
    canvas = Image.new("RGB", (tw * cols, (th + label) * rows), "white")
    draw = ImageDraw.Draw(canvas)
    for i, p in enumerate(files):
        im = Image.open(p).convert("RGB")
        im.thumbnail((tw - 8, th - 8))
        x, y = (i % cols) * tw, (i // cols) * (th + label)
        canvas.paste(im, (x + 4, y + label + 4))
        draw.rectangle([x + 2, y + 2, x + tw - 2, y + label - 2], fill=(30, 30, 30))
        draw.text((x + 8, y + 7), "%02d  %s  %dx%d" % (i + 1, os.path.basename(p), *Image.open(p).size),
                  fill="white")
    p = os.path.join(out, "sheet.jpg")
    canvas.save(p, quality=88)
    print("SHEET", p, "共 %d 张" % len(files))
    print("重点看：每张图的四角、底部中间、动物身上有没有半透明大字或 logo。")


def ocr():
    hits = 0
    for p in files:
        r = subprocess.run(["mediakit-cli", "image", "image-ocr", "--image-url", p],
                           capture_output=True, text=True, encoding="utf-8", shell=(os.name == "nt"))
        try:
            data = json.loads(r.stdout[r.stdout.index("{"):])
        except Exception:
            print("ERR", os.path.basename(p), (r.stdout or r.stderr)[:160])
            continue
        blocks = [b for b in (data.get("ocr_result") or []) if b.get("confidence", 0) >= a.min_conf]
        if blocks:
            hits += 1
            desc = "; ".join("%s(%.2f)@(%s,%s)" % (b.get("content", "").strip(), b.get("confidence", 0),
                                                   b.get("top_left_x"), b.get("top_left_y")) for b in blocks)
            print("TEXT", os.path.basename(p), "|", desc)
    print("\n扫描 %d 张，命中 %d 张（命中不一定是水印，用 --zoom 裁原图确认）" % (len(files), hits))


os.makedirs(out, exist_ok=True)
if a.zoom:
    zoom(files[0])
elif a.mode == "ocr" or (a.mode == "auto" and shutil.which("mediakit-cli")):
    ocr()
    if a.mode == "auto":
        sheet()
else:
    sheet()
