# -*- coding: utf-8 -*-
"""下载图片素材到 <宠物目录>/assets/，并生成 asset_urls.json（相对路径）。

用法:
    python fetch_assets.py --workdir pets/hamster --map src_map.json
    src_map.json: {"hero.jpg": "https://搜图返回的URL", ...}
                  值也可以是本地已有图片的路径（会直接复制过去）
输出:
    <workdir>/assets/*.jpg       图片本体，随仓库一起提交
    <workdir>/asset_urls.json    {"hero.jpg": "assets/hero.jpg", ...}
                                 右边的值可以直接填进 tokens.json
可选:
    --upload    图片不存本地，改用 lark-cli 上传取外链（只有装了 lark-cli 的环境才用）
说明:
    搜图 / 生图工具返回的 URL 会过期，禁止直接写进 HTML。
"""
import argparse, io, json, os, shutil, subprocess, sys, urllib.request


def fetch(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
        f.write(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True, help="宠物目录，如 pets/hamster")
    ap.add_argument("--map", required=True, help="文件名 -> URL（或本地路径）的 JSON")
    ap.add_argument("--upload", action="store_true", help="用 lark-cli 上传取外链，而不是存本地")
    args = ap.parse_args()

    wd = os.path.abspath(args.workdir)
    assets = os.path.join(wd, "assets")
    os.makedirs(assets, exist_ok=True)
    src = json.load(io.open(args.map, encoding="utf-8"))
    out, failed = {}, []

    for name, url in src.items():
        if os.path.basename(name) != name or name.startswith((".", "_")):
            failed.append(name); print(f"[SKIP] 文件名不合法: {name}", file=sys.stderr); continue
        path = os.path.join(assets, name)
        try:
            if os.path.isfile(url):
                shutil.copyfile(url, path)
            else:
                fetch(url, path)
            if os.path.getsize(path) < 1024:
                raise ValueError("文件小于 1KB，多半不是有效图片")
        except Exception as e:
            failed.append(name); print(f"[download FAIL] {name}: {e}", file=sys.stderr)
            if os.path.exists(path):
                os.remove(path)
            continue

        if not args.upload:
            out[name] = "assets/" + name
            print(f"[OK] {name} ({os.path.getsize(path) // 1024} KB)")
            continue

        r = subprocess.run(["lark-cli", "drive", "+html-image-upload", "--file", "assets/" + name],
                           cwd=wd, capture_output=True, text=True, encoding="utf-8", shell=(os.name == "nt"))
        try:
            data = json.loads(r.stdout[r.stdout.index("{"):])
            assert data.get("ok"), data
            out[name] = data["data"]["url"]
            print(f"[OK] {name}")
        except Exception as e:
            failed.append(name); print(f"[upload FAIL] {name}: {e}\n{r.stdout}\n{r.stderr}", file=sys.stderr)

    io.open(os.path.join(wd, "asset_urls.json"), "w", encoding="utf-8").write(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print("\n" + json.dumps(out, ensure_ascii=False, indent=2))
    if failed:
        print("FAILED: " + ", ".join(failed), file=sys.stderr); sys.exit(1)


if __name__ == "__main__":
    main()
