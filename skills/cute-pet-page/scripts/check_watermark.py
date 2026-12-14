# -*- coding: utf-8 -*-
"""用 OCR 扫一批图片里的文字水印，列出候选图（版权站水印多为文字，能被 OCR 抓到）。
用法: python check_watermark.py --dir <宠物目录>            # 扫 <dir>/assets/*.jpg
      python check_watermark.py --dir <宠物目录> --all       # 同时输出低置信度结果
说明: OCR 只能抓「有文字」的水印；纯图形 logo（如某些站点的角标）需人工看拼图。
     判断是否真水印：把关照原图像素裁出来看，别只看缩略图。
"""
import argparse, glob, json, os, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("--dir", required=True)
ap.add_argument("--all", action="store_true")
ap.add_argument("--min-conf", type=float, default=0.3)
a = ap.parse_args()

files = sorted(glob.glob(os.path.join(a.dir, "assets", "*.jpg")))
if not files:
    sys.exit("没找到图片: " + os.path.join(a.dir, "assets"))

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

print("\n扫描 %d 张，命中 %d 张（命中≠一定是水印，需裁剪原图确认）" % (len(files), hits))