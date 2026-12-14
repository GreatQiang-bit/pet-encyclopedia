# -*- coding: utf-8 -*-
"""下载图片素材并逐张上传取永久链接。
用法: python fetch_assets.py --workdir <产物目录> --map src_map.json
  src_map.json: {"hero.jpg": "https://搜图返回的URL", ...}
输出: 在 workdir 下生成 asset_urls.json {"hero.jpg": "永久URL", ...} 并打印。
依赖: lark-cli 已登录；图片下载到 workdir/assets/。
"""
import argparse, io, json, os, subprocess, sys, urllib.request

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--map", required=True)
    args = ap.parse_args()
    wd = os.path.abspath(args.workdir)
    assets = os.path.join(wd, "assets")
    os.makedirs(assets, exist_ok=True)
    src = json.load(io.open(args.map, encoding="utf-8"))
    out, failed = {}, []
    for name, url in src.items():
        path = os.path.join(assets, name)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
        except Exception as e:
            failed.append(name); print(f"[download FAIL] {name}: {e}", file=sys.stderr); continue
        r = subprocess.run(["lark-cli", "drive", "+html-image-upload", "--file", "assets/" + name],
                           cwd=wd, capture_output=True, text=True, encoding="utf-8", shell=(os.name == "nt"))
        try:
            txt = r.stdout[r.stdout.index("{"):]
            data = json.loads(txt)
            assert data.get("ok"), data
            out[name] = data["data"]["url"]
            print(f"[OK] {name}")
        except Exception as e:
            failed.append(name); print(f"[upload FAIL] {name}: {e}\n{r.stdout}\n{r.stderr}", file=sys.stderr)
    io.open(os.path.join(wd, "asset_urls.json"), "w", encoding="utf-8").write(
        json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if failed:
        print("FAILED: " + ", ".join(failed), file=sys.stderr); sys.exit(1)

if __name__ == "__main__":
    main()