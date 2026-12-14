#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提交前自检：检查宠物目录是否达到「可以被首页收录、可以合并」的标准。

用法：
    python scripts/check_pet.py            # 检查 pets/ 下全部
    python scripts/check_pet.py hamster    # 只查 pets/hamster

检查项：
    pet.json 必填字段 / 图鉴页存在 / 封面存在且是 4:3
    页面有标题、没有残留的 {{占位符}}、六个区块 id 齐全
    页面引用的本地图片、音频都真实存在（防裂图）
    目录体积、宠物名是否重复
依赖：Python 3 标准库；检查封面比例需要 Pillow（没装则跳过这一项）
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PETS = ROOT / "pets"
SECTIONS = ("define", "history", "breeds", "looks", "pick", "family")
SIZE_WARN = 15 * 1024 * 1024
LOCAL_REF = re.compile(r'''src=["']([^"'#]+)["']|url\(["']?([^)"']+)["']?\)''')
REMOTE = re.compile(r'''src=["']https?://([^/"']+)''')


def cover_size(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def check(d):
    errs, warns = [], []
    meta, note, size = {}, "", "-"

    def done():
        total = sum(f.stat().st_size for f in d.rglob("*")
                    if f.is_file() and "_check" not in f.parts)
        size = "%.1fMB" % (total / 1024 / 1024)
        if total > SIZE_WARN:
            warns.append("目录体积 %s，超过 15MB，建议压缩图片" % size)
        return errs, warns, note, size

    meta_path = d / "pet.json"
    if not meta_path.exists():
        errs.append("缺 pet.json")
        return done()
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception as e:
        errs.append("pet.json 不是合法 JSON：%s" % e)
        return done()
    for f in ("name", "species"):
        if not meta.get(f):
            errs.append("pet.json 缺必填字段 %s" % f)
    if not meta.get("tagline"):
        warns.append("pet.json 没写 tagline，首页卡片会少一行介绍")

    cover = d / meta.get("cover", "cover.jpg")
    if not cover.exists():
        errs.append("缺封面 %s" % cover.name)
    else:
        size_px = cover_size(cover)
        if size_px:
            if abs(size_px[0] / size_px[1] - 4 / 3) > 0.03:
                errs.append("封面不是 4:3（%dx%d），用 scripts/crop_cover.py 重裁" % size_px)
        else:
            warns.append("没装 Pillow，跳过封面比例检查")

    page = d / meta.get("page", "index.html")
    if not page.exists():
        errs.append("缺图鉴页 %s" % page.name)
        return done()
    html = page.read_text(encoding="utf-8")

    if not re.search(r"<title>\s*\S[^<]*</title>", html):
        errs.append("页面没有标题")

    # 模板是布偶猫的示例页，最容易漏改的就是左上角标题和正文里的「布偶猫」
    logo = re.search(r'class="logo cute">.*?<span>([^<]*)</span>', html, re.S)
    logo_txt = logo.group(1).strip() if logo else ""
    if meta.get("name") and meta["name"] not in logo_txt:
        errs.append("左上角标题是「%s」，没有写宠物名「%s」" % (logo_txt or "?", meta.get("name")))
    title = re.search(r"<title>([^<]*)</title>", html)
    if meta.get("name") and title and meta["name"] not in title.group(1):
        warns.append("浏览器标签标题里没有宠物名「%s」" % meta.get("name"))
    visible = re.sub(r"<!--.*?-->|<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
    if meta.get("name") and "布偶" not in meta["name"] and "布偶" in visible:
        errs.append("页面文字里还留着「布偶」")
    if meta.get("species") and meta["species"] != "cat" and re.search(r"喵", visible):
        warns.append("非猫页面的文字里还有「喵」")

    left = sorted(set(re.findall(r"\{\{[A-Z0-9_*]+\}\}", html)))
    if left:
        errs.append("页面里有没替换的占位符：" + ", ".join(left))

    missing = [s for s in SECTIONS if not re.search(r'id="%s"' % s, html)]
    if missing:
        warns.append("缺区块 id：" + ", ".join(missing))

    if meta.get("species") and meta["species"] != "cat" and ".ear{display:none" not in html.replace(" ", ""):
        warns.append("非猫页面建议隐藏猫耳相框：给 .ear 加 display:none")

    # 本地引用（src 和 CSS url() 里的相对路径）必须真实存在，否则线上裂图
    for s, u in LOCAL_REF.findall(html):
        ref = s or u
        if re.match(r"^(https?:|data:|mailto:|javascript:|#)", ref) or ref == "":
            continue
        if not (d / ref).exists():
            errs.append("引用的本地文件不存在：%s" % ref)

    hosts = ", ".join(sorted(set(h.replace("https://", "").replace("http://", "") for h in REMOTE.findall(html))))
    note = ("外链资源：" + hosts) if hosts else "图片全部在目录内"
    return done()


def main():
    if not PETS.exists():
        sys.exit("找不到 pets/ 目录")
    names = sys.argv[1:]
    dirs = [PETS / n for n in names] if names else sorted(d for d in PETS.iterdir() if d.is_dir())
    bad, seen = 0, {}
    for d in dirs:
        if not d.is_dir():
            print("FAIL  %s：目录不存在" % d.name); bad += 1; continue
        errs, warns, note, size = check(d)
        print(("FAIL  " if errs else "OK    ") + "%s（%s，%s）" % (d.name, size, note))
        for e in errs:
            print("      ✗ " + e)
        for w in warns:
            print("      ! " + w)
        bad += bool(errs)
        mp = d / "pet.json"
        if mp.exists():
            try:
                seen.setdefault(json.loads(mp.read_text(encoding="utf-8")).get("name"), []).append(d.name)
            except Exception:
                pass
    for nm, slugs in seen.items():
        if nm and len(slugs) > 1:
            print("FAIL  名字重复：「%s」出现在 %s" % (nm, ", ".join(slugs))); bad += 1
    print("\n检查 %d 个，%d 个有问题" % (len(dirs), bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
