#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新建一只宠物的目录骨架。

用法：
    python scripts/new_pet.py --slug hamster --name 仓鼠 --species small
    python scripts/new_pet.py --slug parrot --name 虎皮鹦鹉 --species bird --emoji 🦜 --order 120

生成 pets/<slug>/pet.json（字段先填好一半），你把 index.html 和 cover.jpg 放进去、
补完 tagline/alias，再跑 python scripts/build_hub.py 就出现在首页了。
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description="新建宠物目录骨架")
    ap.add_argument("--slug", required=True, help="目录名，英文小写，如 hamster")
    ap.add_argument("--name", required=True, help="显示名，如 仓鼠")
    ap.add_argument("--species", required=True, help="物种 key，如 cat / dog / rabbit / bird")
    ap.add_argument("--emoji", default="🐾", help="标题前的图标")
    ap.add_argument("--tagline", default="一句话简介，记得改。")
    ap.add_argument("--order", type=int, default=999, help="排序，越小越靠前")
    args = ap.parse_args()

    d = ROOT / "pets" / args.slug
    if d.exists():
        raise SystemExit("目录已存在：%s" % d)
    d.mkdir(parents=True)

    meta = {
        "name": args.name,
        "species": args.species,
        "emoji": args.emoji,
        "tagline": args.tagline,
        "alias": [args.name],
        "order": args.order,
        "page": "index.html",
        "cover": "cover.jpg",
    }
    (d / "pet.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print("已创建 %s" % d)
    print("接下来：")
    print("  1. 把图鉴页放到 %s" % (d / "index.html"))
    print("  2. 放一张 4:3 封面 %s（可用 python scripts/crop_cover.py 裁）" % (d / "cover.jpg"))
    print("  3. 改 pet.json 里的 tagline / alias")
    print("  4. python scripts/build_hub.py")


if __name__ == "__main__":
    main()