---
name: cute-pet-page
description: 制作可爱萌系宠物科普滚动单页 HTML（猫、狗、兔、仓鼠等任意宠物），六段式结构（定义 / 历史 / 品种花色 / 品相 / 怎么挑 / 大合照），带滚动显现、吸顶导航、进度条、点击照片叫一声、循环背景音。产物可直接放进 pet-encyclopedia 仓库，被首页自动收录。
---

# 萌系宠物滚动介绍页

一套已经跑通 10 只宠物的模板与流程：复用版式、跳过设计摸索，只做「搜图 → 查水印 → 写文案 → 填图 → 落地」四件事。

## 产出物

```
pets/<slug>/
├── index.html      图鉴页（单文件自包含）
├── cover.jpg       4:3 封面，首页卡片和头图都用它
└── pet.json        首页收录用的元信息
```

## 资源

- `assets/template.html`：完整可用示例页（文案是布偶猫）。CSS/JS/结构直接复用，占位符 `{{IMG_*}}`、`{{AUDIO_URL}}`、`{{PAGE_TITLE}}`。
- `scripts/fetch_assets.py`：批量下载图片，并换成本地可长期访问的链接（见「图片链接」一节）。
- `scripts/check_watermark.py`：对图片跑 OCR，列出疑似带文字水印的图（需再裁原图确认）。
- `scripts/fill_tokens.py`：用 JSON 映射填充占位符，校验无残留。

## 工作流

### 1. 搜图

按 13 个图位规划检索，每个实体单独一个 query，按主体准确性选图（宁缺毋滥）：

| 占位符 | 内容 |
|---|---|
| IMG_HERO | 首屏竖版特写（3:4） |
| IMG_DEF | 体现品种标志性特征的图 |
| IMG_HIS | 人宠互动 / 怀抱图 |
| IMG_P1–P4 | 四个代表品种 / 花色各一张 |
| IMG_LOOK1 / IMG_LOOK2 | 品相：五官特写（竖版）+ 整体结构（横版） |
| IMG_PICK1 / IMG_PICK2 | 幼崽图两张 |
| IMG_FAM1 / IMG_FAM2 | 多只合照：FAM1 横版排排坐，FAM2 一窝幼崽 |

**选图时就要对版式**（返工成本最高的一步）：

- `.fam-main` 是 `aspect-ratio:16/8.6` + `object-fit:contain`，**FAM1 必须是接近 1.86:1 的横图**，竖图会被缩得很小、两侧大片白。
- `.fam-row .ph` 是 `3/2` + `object-fit:cover`，**竖图（如 1080×1440）上下会被砍掉一半**，必须选横图或先用 PIL 预裁到 3:2。

### 2. 图片链接

搜图、生图返回的 URL 会过期，**不能直接写进 HTML**。任选一种持久化方式：

- 上传到自己的图床 / 对象存储，拿到稳定 URL；
- 或者放在页面同目录的 `assets/` 下，用相对路径 `assets/hero.jpg` 引用（发布或部署时会一起打包）。

注意图片路径只能写在 `src` 属性或 CSS `url()` 里——写在 JS 数组、`data-src`、`srcset` 里，发布后会裂图。

### 3. 查水印（必做）

搜图结果里混着图库和搬运号的水印，常见为视觉中国 VCG + ID、dreamstime、shutterstock、小红书、商家 logo 以及作者署名。

- 跑 `python scripts/check_watermark.py --dir <产物目录>`，再把命中坐标周围 ±300px 裁出来放大看，区分「真水印」和「画面里本来就有的文字」（招牌、书法、衣服印花）。
- 修复二选一：水印在纯色 / 纹理背景角落 → `image_edit` 局部去除（提示词只写「移除某处水印并用周围纹理补齐」，其余内容不变）；水印压在脸或主体上 → 直接换图重搜。
- **`image_edit` 有把主体整只换掉的风险**（尤其姿态复杂的狗），出图后必须目视核对再采用。
- **白底 / 纯色底「多只动物排排坐」的棚拍图，基本都是图库的**，水印是极淡的半透明大字，OCR 经常抓不到，必须按原分辨率把图中段裁出来目视。这类图优先换成猫舍 / 犬舍实拍。
- OCR 只是筛查手段，不是判据：置信度阈值别设太高（≤0.3），命中后一律裁原图确认。

### 4. 改文案

复制 `assets/template.html` 到 `pets/<slug>/index.html`，删掉顶部说明注释，逐节重写文案（六个区块 id：`define` / `history` / `breeds` / `looks` / `pick` / `family`，导航文字同步改）。保留 CSS/JS 与结构；换肤只改 `:root` 变量；价格等数据注明「仅供参考」。

### 5. 背景音

- 猫页可直接复用已生成的喵叫，其它动物用 TTS 生成对应叫声（提示词写明：动物叫声 + 安静室内 + 无人声无音乐），下载后走第 2 步的持久化。
- 生成失败或用户不要音频：删掉两个 `<audio>`、`#meowBtn`、`#meowTip` 及对应 JS/CSS，去掉 `data-meow` 徽标文案。

### 6. 填充与自检

写 `tokens.json`（PAGE_TITLE + 13 个 IMG_* + AUDIO_URL），跑：

```
python scripts/fill_tokens.py --template <改好的html> --map tokens.json --out pets/<slug>/index.html
```

自检口径：`{{XXX}}` 残留必须为 0；`media.doubao.com`（或你的图床域名）出现次数 ≈ 13 图 + 2 音频；狗 / 兔页应含 `.ear{display:none`。

### 7. 落地到仓库

```
python scripts/crop_cover.py <一张好看的图> pets/<slug>/cover.jpg --focus 0.1
python scripts/new_pet.py --slug <slug> --name <中文名> --species <cat|dog|rabbit|...> --emoji 🐹 --order 110
# 把第 6 步的 index.html 和上面的 cover.jpg 放进去，补完 pet.json 的 tagline / alias
python scripts/build_hub.py
```

`build_hub.py` 会扫 `pets/*/pet.json` 重建首页：卡片、物种筛选、数量统计、头图拼贴全部自动更新，`index.html` 不需要手改。

`pet.json` 字段：

| 字段 | 说明 |
|---|---|
| `name` | 显示名（中文） |
| `species` | 物种 key，新物种会自动出现在筛选里；想自定义显示名就往 `species.json` 加一条 |
| `emoji` | 卡片标题前的图标 |
| `tagline` | 一句话简介 |
| `alias` | 搜索别名数组（「二哈」「蓝猫」这类俗称都塞进来） |
| `order` | 排序，越小越靠前 |
| `page` / `cover` | 默认 `index.html` / `cover.jpg` |

### 8. 发布（可选）

- GitHub：推到仓库后开 Pages（Source 选 main / 根目录），首页和所有图鉴页一起上线。
- 需要单独一个链接时，再发布成静态托管（豆包 HTML、Vercel、Netlify 都行），不必重复上传图片。

## 模板内置能力（勿重复实现）

- IntersectionObserver 滚动显现（`.reveal/.show` + d1–d3 延迟）、顶部进度条、导航滚动高亮
- 背景音循环开关按钮（浏览器禁自动播放，需点击开启）+ 点击任意 `data-meow` 照片单次叫声
- 响应式（900px / 520px 断点）、漂浮 emoji 装饰、猫耳相框；导航 `position:sticky` 不用 fixed
- 字体走 `miaoda.feishu.cn` 镜像（ZCOOL KuaiLe + Noto Sans SC），每个 `font-family` 都带完整系统字体 fallback

## 注意

- 单文件自包含：CSS 写在 `<style>`、JS 写在 `<script>`，不要拆出额外的 `.css` / `.js`。
- `flex` / `grid` / `table` 容器里的文字必须用 `<span>` 包起来。
- 顶部导航要吸顶用 `position:sticky`，不用 `position:fixed`。
- 中文排版细节：数字与中文之间留空格、标点用全角、别用「」以外的引号混排。