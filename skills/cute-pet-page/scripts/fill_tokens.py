# -*- coding: utf-8 -*-
"""用 tokens.json 填充模板占位符，生成最终 HTML。
用法: python fill_tokens.py --template <模板html> --map tokens.json --out <最终html>
  tokens.json: {"PAGE_TITLE": "...", "IMG_HERO": "永久URL", ..., "AUDIO_URL": "..."}
替换后若仍残留 {{XXX}} 占位符则报错退出（先删除模板顶部说明注释）。
"""
import argparse, io, json, re, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", required=True)
    ap.add_argument("--map", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    html = io.open(args.template, encoding="utf-8").read()
    tokens = json.load(io.open(args.map, encoding="utf-8"))
    for k, v in tokens.items():
        html = html.replace("{{" + k + "}}", str(v))
    left = sorted(set(re.findall(r"\{\{[A-Z0-9_*]+\}\}", html)))
    if left:
        print("残留占位符: " + ", ".join(left), file=sys.stderr); sys.exit(1)
    io.open(args.out, "w", encoding="utf-8").write(html)
    print("OK ->", args.out)

if __name__ == "__main__":
    main()