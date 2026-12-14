# 参与贡献

宠物百科欢迎任何人加一只宠物、改一处文案、修一个样式。不需要会前端，照着下面做就行。

## 怎么加一只宠物

### 方式一：让 AI 做（推荐）

仓库里的 `skills/cute-pet-page/` 是一套完整的制作说明，交给支持技能（Skill）的 AI 工具，它就能做出和现有图鉴风格一致的页面。

**安装技能**：把 `skills/cute-pet-page/` 整个文件夹复制到你的 AI 工具的技能目录里。以 Claude Code 为例，放到 `~/.claude/skills/`（全局）或项目里的 `.claude/skills/`（只对本项目生效）；其它工具有各自的技能目录，做法相同。

**没有技能机制的工具**也可以：把 `skills/cute-pet-page/SKILL.md` 的全文贴进对话框，当作说明书让它照做。

**然后这样说**：

> 用 cute-pet-page 技能做一只「仓鼠」的软萌图鉴页，六个区块都要，中文文案，风格和现有页面保持一致。产出放到本仓库 `pets/hamster/`，图片存到该目录的 `assets/` 下，封面裁成 4:3。

做完让它跑一遍 `python scripts/check_pet.py hamster`，通过后再提交。

### 方式二：手工做

```bash
# 1. 建目录骨架
python scripts/new_pet.py --slug hamster --name 仓鼠 --species small --emoji 🐹 --order 110

# 2. 复制一个现成页面当底子，改文案
cp pets/lop/index.html pets/hamster/index.html

# 3. 做封面
python scripts/crop_cover.py 原图.jpg pets/hamster/cover.jpg --focus 0.1

# 4. 补完 pet.json 里的 tagline 和 alias，然后重建首页
python scripts/build_hub.py
```

## 提交前

```bash
python scripts/check_pet.py       # 全部通过
python scripts/build_hub.py       # 首页里出现了新卡片
python -m http.server 8000       # 本地打开看一眼，手机尺寸也看一下
```

需要确认的几件事：

- 图片没有水印，来源是自己拍摄、可商用或已授权的
- 页面里没有残留的 `{{占位符}}`，图片都能正常显示
- 封面是 4:3，没有被切掉头
- 文案是大白话，没有贬低某个品种或商家
- 整个目录不超过 15MB

## 提交 PR

1. fork 仓库，在新分支上提交，分支名建议 `add-仓鼠` 或 `fix-xxx`
2. 提交信息用「`feat: 新增 仓鼠 图鉴`」「`fix: 修正金毛的历史年份`」这种格式
3. 开 PR，按模板填清楚改了什么。PR 会自动跑一遍自检
4. 合并后一两分钟自动上线，首页的卡片、数量、物种筛选都会跟着更新

## 加一个新物种

比如加「仓鼠」，往 `species.json` 加一条，首页就会多一个筛选按钮：

```json
{ "key": "small", "label": "小宠", "emoji": "🐹", "tag": "小宠", "class": "" }
```

不加也不会出错，构建时会按 `pet.json` 里的 `species` 自动补一个，只是按钮上直接显示英文 key。

## 改版式或功能

首页的样式在 `templates/hub.html`，图鉴页的样式在 `skills/cute-pet-page/assets/template.html`。这类改动会影响到所有页面，开 PR 时请写清楚改了什么、为什么改。`index.html` 是生成出来的，不要直接改它。

## 内容规范

- 品种知识、价格、健康提示以公开资料为依据，拿不准的数字不要写
- 只做科普，不给任何猫舍、犬舍、品牌做推广
- 发现错误或图片侵权，开 Issue 说明是哪一页的哪一处，我们会尽快处理
