# 宠物百科 · Pet Encyclopedia

一个纯静态的宠物科普站：首页一屏照片墙 + 可搜索、可按物种筛选、带分页的图鉴列表，点进去是每只动物的**六段式萌系长页面**——它是谁、从哪来、有哪些花色品系、怎么看品相、怎么挑、全家福合照。

不需要框架、不需要构建工具、不需要后端。每个页面就是一个 `.html` 文件，首页由脚本扫描目录自动生成，**新增一只宠物只需要往 `pets/` 里扔一个文件夹**。

![首页预览](docs/preview.png)

## 目录结构

```
.
├── index.html                 # 首页（由 scripts/build_hub.py 生成，别手改）
├── species.json               # 物种表：key / 显示名 / emoji / 卡片角标
├── pets/
│   └── ragdoll/               # 一只宠物一个目录
│       ├── index.html         # 图鉴页（单文件，样式和脚本都写在里面）
│       ├── cover.jpg          # 4:3 封面（卡片和头图都用它）
│       ├── pet.json           # 首页收录用的元信息
│       └── assets/            # 新增宠物的图片放这里
├── templates/hub.html         # 首页模板（含 @CHIPS@ / @CARDS@ / @COLLAGE@ 占位符）
├── scripts/
│   ├── build_hub.py           # 扫描 pets/*/pet.json → 生成 index.html
│   ├── new_pet.py             # 建一只新宠物的目录骨架
│   ├── crop_cover.py          # 把任意图片裁成 4:3 封面
│   └── check_pet.py           # 提交前自检（封面比例、占位符、图片是否齐全）
├── skills/cute-pet-page/      # 生成图鉴页的 Skill（模板 + 流程 + 脚本）
├── CONTRIBUTING.md            # 贡献指南
├── .github/
│   ├── workflows/             # 部署到 Pages、PR 自动检查
│   └── pull_request_template.md
└── docs/
    ├── 新增宠物.md
    └── preview.png
```

## 快速开始

首页是静态文件，直接双击 `index.html` 就能看。想要更接近线上的效果（相对路径、跨页跳转都正常），起个本地服务：

```bash
python -m http.server 8000
# 打开 http://localhost:8000
```

重新生成首页：

```bash
python scripts/build_hub.py
```

输出类似 `OK -> .../index.html（10 只宠物 / 3 个物种）`。

## 新增一只宠物

### 方式一：用 Skill 生成（推荐）

把 `skills/cute-pet-page/` 整个文件夹装到你的 AI 工具的技能目录里（Claude Code 是 `~/.claude/skills/` 或项目里的 `.claude/skills/`，其它工具同理），或者直接把里面的 `SKILL.md` 全文贴给任意 AI 当说明书。然后这样说：

> 用 cute-pet-page 技能做一只「仓鼠」的软萌图鉴页，六个区块都要，中文文案，风格跟现有页面一致。产出放到本仓库 `pets/hamster/`，图片存到该目录的 `assets/` 下，封面裁成 4:3。

Skill 里写好了整套流程和产出约定：图鉴页存成 `pets/<slug>/index.html`，封面 `pets/<slug>/cover.jpg`，元信息 `pet.json`，图片放在同目录的 `assets/` 下用相对路径引用。只需要 Python 3，不依赖任何特定平台的工具。

### 方式二：手工加

```bash
# 1. 建目录和 pet.json 骨架
python scripts/new_pet.py --slug hamster --name 仓鼠 --species small --emoji 🐹 --order 110

# 2. 复制一个现成页面当底子，改文案
cp pets/lop/index.html pets/hamster/index.html

# 3. 做封面（4:3，--focus 控制上下位置，0 最上 / 0.5 居中）
python scripts/crop_cover.py 原图.jpg pets/hamster/cover.jpg --focus 0.1

# 4. 重建首页
python scripts/build_hub.py
```

### 加到新的物种

比如想加「仓鼠」，往 `species.json` 加一条就会多一个筛选按钮：

```json
{ "key": "small", "label": "小宠", "emoji": "🐹", "tag": "小宠", "class": "" }
```

忘了加也不会报错——构建脚本会按 `pet.json` 里的 `species` 自动补一个筛选按钮（显示名就是 key）。

## pet.json 字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `name` | ✅ | 显示名，如 `仓鼠` |
| `species` | ✅ | 物种 key，对应 `species.json` |
| `emoji` | | 卡片标题前的图标，默认 🐾 |
| `tagline` | | 一句话简介，卡片上显示 |
| `alias` | | 搜索别名数组，把俗称都塞进去，如 `["二哈", "雪橇犬"]` |
| `order` | | 排序，越小越靠前，默认 999 |
| `page` | | 默认 `index.html` |
| `cover` | | 默认 `cover.jpg` |

首页的搜索框匹配 `name` + `alias`，**俗称写全了才好搜**。

## 参与贡献

欢迎一起来加。流程、规范和自检工具都准备好了，见 [CONTRIBUTING.md](CONTRIBUTING.md)：

- 加一只新宠物：用上面的 Skill 或手工方式做好，跑 `python scripts/check_pet.py`，通过后开 PR
- 每个 PR 会自动跑一遍自检，合并后一两分钟上线，首页的卡片、数量和物种筛选跟着更新
- 发现内容错误或图片侵权：开 Issue 说明是哪一页的哪一处

## 部署

仓库自带 `.github/workflows/deploy-pages.yml`，推到 `main` 就自动部署到 GitHub Pages：

- 线上地址：`https://<用户名>.github.io/<仓库名>/`
- 每次 push 会重新上传整站，图鉴页和首页一起更新
- 也可以去 Actions 页面点 `Run workflow` 手动触发
- fork 后想让**自己 fork 的版本**也上线：到仓库 Settings → Pages，把 Source 选成 `GitHub Actions`

整个站是纯静态的，Vercel / Netlify / Cloudflare Pages 拖进去也能直接跑，不需要任何构建配置。

## 设计约定（踩坑清单）

这些是做了 10 只动物之后总结出来的，改动页面时建议照着遵守：

- **封面必须 4:3 且预先裁好**。别指望 CSS `object-fit:cover` 自动裁——竖版照片会被切掉脑袋，只剩耳朵。`crop_cover.py` 的 `--focus` 就是给这种情况用的。
- **卡片里的图片必须是静态 HTML 的 `<img src>`**。写在 JS 数组、`data-src`、`srcset` 里的路径，打包发布后会裂图。JS 只负责显示切换和分页。
- **合照要按版式挑图**：宽幅主图位是 `16:8.6` + `contain`（不能裁，竖图会缩得很小），副图位是 `3:2` + `cover`（竖图上下砍一半）。
- **搜来的图先查水印**。白底「排排坐」棚拍图基本都带图库水印，且是极淡的半透明大字，OCR 经常漏，要按原分辨率裁中段目视。
- **图片链接要持久化**。搜索引擎 / 生图工具给的临时 CDN 链接会过期，务必换到自己的图床或随仓库一起存。
- 单文件自包含：CSS 进 `<style>`、JS 进 `<script>`，不拆外部文件；`flex`/`grid` 容器里的文字用 `<span>` 包起来；吸顶用 `position:sticky` 不用 `fixed`。
- 背景音受浏览器自动播放限制，必须由用户点击开启，页面里已经做了按钮。

## 技术栈

原生 HTML + CSS + JavaScript，零依赖。字体通过 `miaoda.feishu.cn` 的 css2 镜像加载 ZCOOL KuaiLe（标题）与 Noto Sans SC（正文），失败时回落到系统字体栈。构建脚本只依赖 Python 3 标准库，裁图脚本需要 Pillow。

## 内容说明

页面里的品种知识、价格区间、健康提示都来自公开资料整理，**仅供参考**，实际购买和饲养请以专业机构、正规猫舍犬舍与兽医意见为准。图片来自公开网络检索，如涉版权请联系删除。

## 授权

代码、模板和文档采用 [MIT 协议](LICENSE)，可以自由使用、修改和分发。

页面里的照片来自公开网络检索，版权归原作者所有，不在 MIT 协议范围内。如涉版权请联系删除。