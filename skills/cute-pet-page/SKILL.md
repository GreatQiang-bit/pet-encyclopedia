---
name: cute-pet-page
description: 制作可爱萌系的宠物科普滚动介绍单页 HTML（猫、狗、兔、鸟、仓鼠等任意宠物）。六段式结构（定义 / 历史 / 花色品系 / 品相 / 怎么挑 / 大合照），带滚动显现、吸顶导航、进度条、点击照片叫一声和可开关的背景音。当用户要做宠物介绍网页、复刻「宠物百科」现有图鉴的风格、或往 pet-encyclopedia 仓库新增一只宠物时使用。产物放进 pets/<slug>/ 就会被首页自动收录。
---

# 萌系宠物滚动介绍页

一套已经在 10 只宠物上跑通的模板和流程。版式、动画、代码都不用重新设计，只做四件事：**搜图 → 查水印 → 写文案 → 填图落地**。

## 产出物

```
pets/<slug>/
├── index.html      图鉴页
├── cover.jpg        4:3 封面，首页卡片和头图拼贴都用它
├── pet.json         首页收录用的元信息
└── assets/          图片（和音频，如果有）
```

## 资源

技能目录（也就是本文件所在的 `skills/cute-pet-page/`）里有：

- `assets/template.html`：完整可用的示例页，文案是布偶猫。CSS / JS / 结构直接复用，留了占位符 `{{PAGE_TITLE}}`、13 个 `{{IMG_*}}`、`{{AUDIO_URL}}`。
- `scripts/fetch_assets.py`：把搜到的图片下载到 `assets/`，生成相对路径映射。
- `scripts/crop_assets.py`：把图片按图位的比例裁好，可指定保留哪一块，并顺带压缩。
- `scripts/check_watermark.py`：出水印检查拼图，可按原分辨率裁开看细节。
- `scripts/fill_tokens.py`：用 JSON 映射填充占位符，有残留就报错。

仓库根目录的 `scripts/` 下还有配套工具：`new_pet.py`（建目录骨架）、`crop_cover.py`（裁 4:3 封面）、`check_pet.py`（提交前自检）、`build_hub.py`（重建首页）。

依赖只有 Python 3。裁图、拼图需要 Pillow：`pip install pillow`。

## 工作流

### 1. 建目录

先建骨架，后面的文件都往里放：

```bash
python scripts/new_pet.py --slug hamster --name 仓鼠 --species small --emoji 🐹 --order 110
```

`slug` 用英文小写；`species` 是物种 key（`cat` / `dog` / `rabbit`，新物种随手起一个，构建时会自动补筛选按钮）。目录已存在时脚本会拒绝执行，所以这一步要最先做。

### 2. 搜图

按 13 个图位各找一张，每个实体单独搜一次，按主体准不准来选，宁缺毋滥：

| 占位符 | 内容 | 版式要求 |
|---|---|---|
| IMG_HERO | 首屏特写 | 竖版 3:4 |
| IMG_DEF | 最能代表这个品种的画面 | 竖版 4:5 左右 |
| IMG_HIS | 人宠互动、工作场景 | 横版 4:3 |
| IMG_P1–P4 | 四个代表花色 / 品系各一张 | **竖版 4:5**，主体要竖着站得下 |
| IMG_LOOK1 | 品相：五官特写 | 竖版 3:4 |
| IMG_LOOK2 | 品相：整体结构 | 横版 16:9 |
| IMG_PICK1 | 幼崽特写 | 方形 1:1 |
| IMG_PICK2 | 幼崽全身 | 横版 3:2 |
| IMG_FAM1 | 多只并排合照 | **接近 1.86:1 的横图** |
| IMG_FAM2 | 一窝幼崽 | **3:2 横图** |

**选图时就要对版式**，这是返工最多的一步：

- 所有图位都是「裁切填充」，除了 FAM1 以外都会把超出的部分裁掉。横图放进竖版图位，左右会被砍掉一大半，经常只剩身体不见头；反过来竖图放进横版图位，上下会被砍掉。选不到合适比例的，用 `scripts/crop_assets.py` 预裁，并用 `--fx` / `--fy` 指定保留哪一块。
- FAM1 的容器是 `16:8.6` 加不裁切，放竖图会缩成一小条、两侧大片白。
- 下载下来的多半是 1000px 左右的预览图，尽量别从已经裁小的图上再裁一次，分辨率不够就重新下载原图。
- 封面另算：从一张清晰的大图上裁 4:3，不要拿图位里裁过的小图凑。

图片来源用自己拍的、明确可商用的，或已获授权的。**不要用带水印的图库图。**

### 3. 下载到本地

搜图工具返回的链接会过期，不能直接写进页面。写一个 `src_map.json`（文件名 → 链接），下载到 `assets/`：

```bash
python skills/cute-pet-page/scripts/fetch_assets.py --workdir pets/hamster --map src_map.json
```

生成的 `asset_urls.json` 里是相对路径（如 `assets/hero.jpg`），直接填进第 7 步的 `tokens.json`。图片随仓库一起提交，页面不依赖任何图床。

下载完按第 2 步的版式要求逐张裁好（原地覆盖）：

```bash
python skills/cute-pet-page/scripts/crop_assets.py pets/hamster/assets/p1.jpg 4:5 --fx 0.3 --fy 0.2
```

`--fx` / `--fy` 是保留位置，0 靠左或靠上、0.5 居中、1 靠右或靠下；动物偏哪边就往哪边偏，免得把头裁掉。脚本默认把长边压到 1600px，整个宠物目录尽量别超过 15MB。

### 4. 查水印（必做）

搜图结果里常混着图库和搬运号的水印：VCG、dreamstime、shutterstock、小红书号、商家 logo、作者署名。

```bash
# 全部图片拼成一张带文件名的总览图
python skills/cute-pet-page/scripts/check_watermark.py --dir pets/hamster

# 怀疑某张有水印：按原分辨率裁成左中右三段，放大看
python skills/cute-pet-page/scripts/check_watermark.py --dir pets/hamster --zoom assets/hero.jpg
```

输出在 `pets/hamster/_check/` 下，看完删掉，不要提交。

- **白底、纯色底「多只动物排排坐」的棚拍图基本都是图库图**，水印是极淡的半透明大字，总览图上根本看不出来，必须 `--zoom` 裁原图看中段。这类图优先换成猫舍、犬舍或个人的实拍。
- 有水印的图直接换掉，不要试着抹掉——水印多数压在动物身上，修完痕迹很明显，而且本身也不该用。

### 5. 改文案

复制 `assets/template.html` 到 `pets/<slug>/index.html`，删掉顶部的说明注释，逐节改写成目标宠物的文案。六个区块的 id 固定为 `define` / `history` / `breeds` / `looks` / `pick` / `family`，导航文字同步改。

- 只改文字和图片的 `alt`，CSS、JS、结构都保留。想换配色只动 `:root` 里的变量。
- **最容易漏改的三处**：左上角的站点标题（模板里写的是「布偶猫软萌图鉴」）、浏览器标签标题、页面里的「喵」。做完跑一遍 `check_pet.py`，它会专门查这几处。
- 用大白话，少用专业术语。价格、健康方面的内容注明「仅供参考」。
- 不贬低任何品种和商家。
- 标题尽量短。「我是边境牧羊犬汪！」会折成三行，改成「我是边牧汪！」就正好。
- 非猫的页面把猫耳相框关掉：在样式末尾加两行 `.ear{display:none !important;}` 和 `.hero-ph .ph{border-radius:34px;aspect-ratio:4/5;}`。

### 6. 背景音（可选）

三选一：

- 不要声音：删掉两个 `<audio>`、`#meowBtn`、`#meowTip` 和对应的 JS / CSS，`AUDIO_URL` 填空字符串。
- 用自己的音频：放到 `assets/` 下，`AUDIO_URL` 填相对路径。
- 猫页可以直接用站点现有的喵叫：`https://media.doubao.com/space/api/box/stream/download/all_by_mount_point/HnrHb1nr7o3zU2xFOydcBUEqncw`

浏览器不允许自动播放，模板里已经做成了点击开启。

### 7. 填充

写 `tokens.json`（`PAGE_TITLE` + 13 个 `IMG_*` + `AUDIO_URL`），然后：

```bash
python skills/cute-pet-page/scripts/fill_tokens.py --template pets/hamster/index.html --map tokens.json --out pets/hamster/index.html
```

只要还有 `{{XXX}}` 没替换，脚本就会报错退出。

### 8. 封面、自检、预览

```bash
python scripts/crop_cover.py 挑一张好看的图 pets/hamster/cover.jpg --focus 0.1
python scripts/check_pet.py hamster
python scripts/build_hub.py
python -m http.server 8000     # 打开 http://localhost:8000 看首页卡片和图鉴页
```

- 封面必须预先裁成 4:3。`--focus` 控制裁上下哪一段，0 是最上面，0.5 是居中，默认取偏上的位置保住头部。
- `check_pet.py` 会检查必填字段、封面比例、残留占位符、六个区块、本地图片是否都存在，以及有没有漏改的模板文字。全部通过再提交。
- 顺便改好 `pet.json` 的 `tagline`（一句话介绍）和 `alias`（俗称，比如「二哈」「蓝猫」），首页搜索靠它。
- **预览要亲眼看清三样**：封面和图位里动物的耳朵、脸有没有被切；手机宽度下排版是否正常；页脚和左上角标题有没有写错。用浏览器截图工具时注意两点：窗口高度会被首屏的「满屏高度」吃掉，要分几次截；无头浏览器的最小宽度通常比手机宽，直接按 390px 截会得到内容被截断的假象，手机效果请用真实设备模式或内嵌框架来看。

### 9. 提交

fork 仓库后开 PR，合并后一两分钟自动上线，不需要做任何部署操作。流程见仓库的 `CONTRIBUTING.md`。

## 模板内置能力（不用重复实现）

- 滚动到才显现的动画、顶部进度条、导航随滚动高亮
- 背景音开关，点任意照片会叫一声
- 手机适配（900px / 520px 两个断点）、漂浮表情装饰、猫耳相框
- 标题字体 ZCOOL KuaiLe、正文字体 Noto Sans SC，加载失败会回落到系统字体

## 注意

- 页面是单文件：CSS 写在 `<style>` 里，JS 写在 `<script>` 里，不拆出外部文件。
- 图片路径只写在 `src` 属性或 CSS 的 `url()` 里，用相对路径引用 `assets/` 下的文件。
- `flex` / `grid` 容器里的文字要用 `<span>` 包起来，否则部分浏览器对齐会出问题。
- 导航吸顶用 `position:sticky`，不用 `fixed`。
- 中文排版：数字和中文之间留空格，标点用全角。
