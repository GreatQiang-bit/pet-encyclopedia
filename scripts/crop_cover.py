#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把任意图片裁成 4:3 封面（卡片和头图都用这个比例）。

用法：
    python scripts/crop_cover.py 原图.jpg pets/hamster/cover.jpg
    python scripts/crop_cover.py 原图.jpg pets/hamster/cover.jpg --focus 0.15

--focus 控制裁切的垂直位置：0 = 最上（头顶不切），0.5 = 居中，1 = 最下。
宠物特写通常 0.05~0.2 最合适；整身照用 0.5。
"""
import argparse
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("需要 Pillow：pip install pillow")


def main():
    ap = argparse.ArgumentParser(description="裁 4:3 封面")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--ratio", default="4:3", help="目标比例，默认 4:3")
    ap.add_argument("--focus", type=float, default=0.12, help="垂直焦点 0~1，默认 0.12")
    ap.add_argument("--width", type=int, default=720, help="输出最大宽度，默认 720")
    args = ap.parse_args()

    try:
        rw, rh = [float(x) for x in args.ratio.split(":")]
    except ValueError:
        sys.exit("--ratio 要写成 4:3 这样")
    target = rw / rh

    im = Image.open(args.src).convert("RGB")
    w, h = im.size
    if w / h > target:                      # 太宽：裁左右
        nw = int(h * target)
        x = (w - nw) // 2
        im = im.crop((x, 0, x + nw, h))
    else:                                   # 太高：裁上下
        nh = int(w / target)
        y = int((h - nh) * max(0.0, min(1.0, args.focus)))
        im = im.crop((0, y, w, y + nh))

    if im.width > args.width:
        im = im.resize((args.width, int(args.width / target)), Image.LANCZOS)

    im.save(args.dst, quality=86, optimize=True)
    print("OK -> %s  %dx%d" % (args.dst, im.width, im.height))


if __name__ == "__main__":
    main()