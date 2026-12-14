#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描 pets/*/pet.json，生成仓库根目录的「宠物百科」主界面 index.html。

用法：
    python scripts/build_hub.py

新增一只宠物后重跑一次即可：列表、物种筛选、数量统计、头图拼贴都会自动更新。
不需要手动改这个文件，也不用改 index.html。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PETS_DIR = ROOT / "pets"
TEMPLATE = ROOT / "templates" / "hub.html"
OUTPUT = ROOT / "index.html"

CN = "零一二三四五六七八九十"


def cn_num(n: int) -> str:
    if n <= 10:
        return CN[n] if n < 10 else "十"
    if n < 20:
        return "十" + CN[n - 10]
    return str(n)


def load_species():
    path = ROOT / "species.json"
    if not path.exists():
        print("! 找不到 species.json，将按宠物清单里出现的物种自动生成")
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {s["key"]: s for s in data}


def load_pets():
    pets = []
    if not PETS_DIR.exists():
        sys.exit("找不到 pets/ 目录")
    for d in sorted(PETS_DIR.iterdir()):
        if not d.is_dir() or d.name.startswith((".", "_")):
            continue
        meta_path = d / "pet.json"
        if not meta_path.exists():
            print("! 跳过 %s：缺 pet.json" % d.name)
            continue
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception as e:
            sys.exit("pet.json 解析失败 %s：%s" % (meta_path, e))

        for field in ("name", "species"):
            if not meta.get(field):
                sys.exit("%s 缺必填字段 %s" % (meta_path, field))
        meta.setdefault("emoji", "🐾")
        meta.setdefault("tagline", "")
        meta.setdefault("alias", [])
        meta.setdefault("order", 999)
        meta.setdefault("page", "index.html")
        meta.setdefault("cover", "cover.jpg")
        meta["slug"] = d.name

        if not (d / meta["page"]).exists():
            print("! %s 里找不到 %s，卡片会点不开" % (d.name, meta["page"]))
        if not (d / meta["cover"]).exists():
            print("! %s 里找不到封面 %s，卡片会没图" % (d.name, meta["cover"]))

        pets.append(meta)

    pets.sort(key=lambda p: (p["order"], p["name"]))
    return pets


def build():
    species = load_species()
    pets = load_pets()
    if not pets:
        sys.exit("pets/ 下没有任何宠物，先加一只再构建")

    # 物种表里没有的物种：自动补一条，保证不会因为加了新物种就构建失败
    for p in pets:
        if p["species"] not in species:
            species[p["species"]] = {
                "key": p["species"], "label": p["species"],
                "emoji": "🐾", "tag": p["species"], "class": "",
            }
            print("! 物种 %s 未在 species.json 登记，已按其名字自动创建筛选按钮" % p["species"])

    # 卡片
    cards = []
    for p in pets:
        sp = species[p["species"]]
        tag_class = "sp" + (" " + sp["class"] if sp.get("class") else "")
        keywords = " ".join(list(p["alias"]) + [p["name"]])
        cards.append(
            '    <a class="card" href="pets/{slug}/{page}" target="_blank" rel="noopener"'
            ' data-sp="{species}" data-name="{name}" data-key="{kw}">\n'
            '      <div class="thumb"><img src="pets/{slug}/{cover}" alt="{name}">'
            '<span class="{cls}">{tag}</span></div>\n'
            '      <div class="body">\n'
            '        <h3><span>{emoji} {name}</span></h3>\n'
            '        <p><span>{tagline}</span></p>\n'
            '        <div class="go"><span>打开图鉴</span><span>→</span></div>\n'
            '      </div>\n'
            '    </a>'.format(
                slug=p["slug"], page=p["page"], cover=p["cover"], name=p["name"],
                species=p["species"], kw=keywords, cls=tag_class, tag=sp["tag"],
                emoji=p["emoji"], tagline=p["tagline"],
            )
        )
    cards_html = "\n\n".join(cards)

    # 物种筛选
    chips = ['      <button class="chip on" data-sp="all" type="button">'
             '<span>全部</span><b>%d</b></button>' % len(pets)]
    for key, sp in species.items():
        n = sum(1 for p in pets if p["species"] == key)
        if not n:
            continue
        chips.append('      <button class="chip" data-sp="%s" type="button">'
                     '<span>%s %s</span><b>%d</b></button>'
                     % (key, sp["emoji"], sp["label"], n))
    chips_html = "\n".join(chips)

    # 头图拼贴：最多 10 张
    collage_html = "\n".join(
        '    <figure><img src="pets/%s/%s" alt="%s"></figure>'
        % (p["slug"], p["cover"], p["name"]) for p in pets[:10]
    )

    used_species = [sp["label"] for k, sp in species.items()
                    if any(p["species"] == k for p in pets)]

    html = TEMPLATE.read_text(encoding="utf-8")
    html = (html
            .replace("@@CHIPS@@", chips_html)
            .replace("@@CARDS@@", cards_html)
            .replace("@@COLLAGE@@", collage_html)
            .replace("@@TOTAL_CN@@", cn_num(len(pets)))
            .replace("@@TOTAL@@", str(len(pets)))
            .replace("@@SPECIES_N@@", str(len(used_species)))
            .replace("@@SPECIES_NAMES@@", "、".join(used_species)))

    left = [t for t in ("@@CHIPS@@", "@@CARDS@@", "@@COLLAGE@@", "@@TOTAL@@",
                        "@@TOTAL_CN@@", "@@SPECIES_N@@", "@@SPECIES_NAMES@@")
            if t in html]
    if left:
        sys.exit("模板里还有没被替换的占位符：%s" % left)

    OUTPUT.write_text(html, encoding="utf-8")
    print("OK -> %s（%d 只宠物 / %d 个物种）" % (OUTPUT, len(pets), len(used_species)))


if __name__ == "__main__":
    build()