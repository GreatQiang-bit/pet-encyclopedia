# -*- coding: utf-8 -*-
"""把一张图按指定比例居中偏移裁切（cover 裁法，会裁掉超出的部分）。

用法:
    python crop_assets.py pets/hamster/assets/p1.jpg 4:5                 # 原地覆盖
    python crop_assets.py 原图.jpg 16:9 --fx 0.3 --fy 0.2 --out 另存.jpg  # 指定取景位置

  宽:高       目标比例，如 3:4、4:5、16:9、1.1:1
  --fx / --fy  水平 / 垂直取景位置，0 取最左 / 最上，0.5 居中（默认），1 取最右 / 最下
              狗头偏左就用 --fx 0.3，免得把头裁掉
依赖: Pillow
"""
import argparse, os, re, sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("ratio", help="宽:高，如 4:5")
    ap.add_argument("--fx", type=float, default=0.5)
    ap.add_argument("--fy", type=float, default=0.5)
    ap.add_argument("--out")
    ap.add_argument("--max", type=int, default=1600, help="长边超过这个像素就等比缩小，0 表示不缩（默认 1600）")
    a = ap.parse_args()

    from PIL import Image
    m = re.fullmatch(r"([\d.]+)\s*[:/]\s*([\d.]+)", a.ratio)
    if not m:
        sys.exit("比例格式不对，应写成 4:5 这样")
    rw, rh = float(m.group(1)), float(m.group(2))

    im = Image.open(a.image).convert("RGB")
    w, h = im.size
    if w / h > rw / rh:          # 原图更宽，裁左右
        nw, nh = round(h * rw / rh), h
    else:                         # 原图更高，裁上下
        nw, nh = w, round(w * rh / rw)
    x = round((w - nw) * min(max(a.fx, 0), 1))
    y = round((h - nh) * min(max(a.fy, 0), 1))
    out = im.crop((x, y, x + nw, y + nh))
    if a.max and max(out.size) > a.max:
        out.thumbnail((a.max, a.max))
        nw, nh = out.size
    path = a.out or a.image
    out.save(path, quality=90)
    print("%s -> %s  %dx%d" % (os.path.basename(path), a.ratio, nw, nh))


if __name__ == "__main__":
    main()
