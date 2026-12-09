<div align="center">

# ScholarBeam

**面向科研汇报的学术风 LaTeX Beamer（TeX → PDF）Agent Skill**

**简体中文** | [English](README_EN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

*双版面风格（Modern / Classic） · 独立学术配色体系 · 论文自动/定向高清扒图 · 中英双语无痛排版 · 零溢出视觉自检闭环*

</div>

---

## 为什么做 ScholarBeam？

科研人做组会汇报、顶会 Oral、开题/毕业答辩时，现有的 AI PPT 工具常有两个痛点：要么生成花哨/卡通味重的 PowerPoint 难以满足学术审美，要么 Beamer 模板还停留在 2005 年厚重蓝条风格、且容易文字撞页脚或中文乱码。

**ScholarBeam** 专为**计算机/工程、医疗/生物医学、金融/经济与数学**等全学科科研汇报打造：
- **丢进 1 篇或多篇论文（`.pdf` / `.docx` / `.tex`）**，先用你的对话语言引导确认版面与配色；
- **自动或按指定图号高清扒取原论文图表**，并结合内置的跨学科矢量组件（三元闭环、因果传导链、分叉对比、科研柱状图、三线表）自主排版；
- **零溢出双闭环质检**：编译后自动定位到页码级 `Overfull \vbox/\hbox`，再生成缩略图拼图进行视觉巡检；
- **干净的 PDF 优先产出**：你的工作目录里只会出现**一个成品 PDF** 和**一个归档源码文件夹**，不留满屏 `.aux`/`.log`/`.sty` 垃圾文件。

---

## 效果展示（Visual Showcase）

### 1. `modern` 现代科研风 × 多学科与独立配色体系

| 计算机 · 学术深蓝（`oxford-blue`） | 生物医学 · 学术深紫（`royal-purple`） |
|---|---|
| ![Modern Oxford Blue](showcase/modern_oxford_blue.jpg) | ![Modern Royal Purple](showcase/modern_royal_purple.jpg) |

| 量化金融 · 石墨灰黑（`graphite`） | 中文双语排版（`ctex` / XeLaTeX） |
|---|---|
| ![Modern Graphite](showcase/modern_graphite.jpg) | ![Modern Chinese Bilingual](showcase/modern_zh_bilingual.jpg) |

### 2. `classic` 经典高校讲义风（适合课程讲义与理论推导）

![Classic Oxford Blue](showcase/classic_oxford_blue.jpg)

---

## 核心特性

- **双版面风格（与配色完全解耦）**：
  - **`modern`（默认）**：纯白画布 + 顶部 Kicker/主标题强调线 + 通栏 `Bottom Line` 核心结论底栏 + 无阴影扁平学术卡片（`headerbox` / `accentcard` / `eqbox` / `\kpi`）+ 顶会三线表。
  - **`classic`**：经典 16:9 高校讲课/研讨会 Beamer，深色顶栏与三段式底部导航 + 规范章节编号的定理/定义/注环境。
- **借鉴 SJTUBeamer 的独立色彩取法模块（`styles/academic-palettes.sty`）**：
  - 内置 5 套学术克制配色：**深松青**（默认）、**学术深蓝**、**学术深紫**、**石墨灰黑**、**学术砖红**。一键换色后，封面、底栏、卡片、TikZ 节点箭头、pgfplots 图表与表格高亮行全部自动联动。
- **跨学科通用组件库（`styles/academic-components.sty` + `assets/diagrams/`）**：
  - 预置中文防拉字（`align=flush center`）的 TikZ 科研图示（三元闭环、因果传导、分叉对比、四阶段管道、范式迁移）与 `pgfplots` 学术画风，同时预留 `assets/diagrams/` 方便后期自由扩充轻量示意图。
- **双模式论文扒图流水线（`scripts/extract_figures.py`）**：
  - 支持 `.pdf` / `.docx` / `.tex` 论文输入；既能自动扫描生成带网格坐标的候选图库供 Agent 挑图，也能按你指定的图号（如“把 Fig. 2 和 Fig. 4b 扒出来”）300 DPI 高清裁剪去白边。
- **跨平台本地编译 + 无编译器兜底**：
  - 完整兼容 **macOS / Linux / Windows**（自动识别 `gs` / `gswin64c` / `pdftoppm`）；如果本机没有安装 TeX 编译器，会主动询问并直接生成自包含的 **Overleaf 就绪源码包**（上传后选 XeLaTeX 即可一键编译）。
- **多语言自然引导**：
  - 支持中文、英文、日文、泰文等多语种交互，引导确认版面与配色时自动使用你的母语展示选项，无需记忆英文参数名。

---

## 30 秒安装与使用

将本仓库克隆到你使用的 AI Agent 技能目录即可：

```bash
# 例如安装到 Antigravity / Claude Code / Codex：
git clone https://github.com/Mangbei/scholarbeam.git ~/.gemini/config/skills/scholarbeam
# Claude Code 用户可改为：~/.claude/skills/scholarbeam
# Codex CLI 用户可改为：~/.codex/skills/scholarbeam
```

| 支持工具 | 技能目录 |
|---|---|
| **Antigravity** | `~/.gemini/config/skills/scholarbeam`（或 Magpie `~/.config/magpie/skills/scholarbeam`） |
| **Claude Code** | `~/.claude/skills/scholarbeam` |
| **Codex CLI** | `~/.codex/skills/scholarbeam` |
| **Cursor** | `.cursor/skills/scholarbeam` |

安装完成后，直接在对话中调用 `/scholarbeam` 并附上你的论文文件（PDF / Word / TeX）即可。

---

## 干净的 PDF 优先产出目录

运行 `/scholarbeam` 后，你的工作目录下**只会看到成品 PDF 和一个源码归档文件夹**：

```text
你的工作目录/
├── ResNet_Slides.pdf             # 直接打开汇报的成品 PDF
└── ResNet_Slides_src/            # 全部源码、样式、扒出来的图与质检拼图（同时也是 Overleaf 完整包）
    ├── main.tex
    ├── academic-*.sty
    ├── figures/
    └── build/
```

---

## 项目结构

```text
scholarbeam/
├── SKILL.md                      # Agent 核心入口与 5 阶段门禁工作流
├── README.md / README_EN.md      # 中英文说明与效果展示
├── showcase/                     # 轻量化风格与配色预览图
├── references/                   # 按需加载的操作手册（工作流、配色、组件库、视觉质检、排错）
├── styles/                       # 4 个解耦 .sty 样式包（palettes / modern / classic / components）
├── templates/                    # modern 与 classic 最小可编译起步模板
├── assets/diagrams/              # 可扩展轻量示意图素材槽
└── scripts/                      # 零重依赖 Python 工具链（环境体检、论文扒图、静态校验、编译质检）
```

---

## 命令行快速调试（可选）

```bash
# 1. 检测本地 TeX 与渲染环境（支持 macOS / Linux / Windows）
python3 scripts/check_env.py

# 2. 扫描或 300 DPI 定向裁剪论文图片
python3 scripts/extract_figures.py discover paper.pdf --out MyTalk_src/build/scan
python3 scripts/extract_figures.py crop paper.pdf --page 2 --bbox 0.08,0.08,0.92,0.45 --trim --out MyTalk_src/figures/fig1.png

# 3. 静态体检、编译、页码级防溢出审计、生成拼图，并仅导出干净 PDF 到顶层
python3 scripts/validate_deck.py MyTalk_src/main.tex
python3 scripts/build_and_qa.py MyTalk_src/main.tex --out-pdf MyTalk.pdf
```

---

## License

本项目基于 [MIT License](LICENSE) 开源。欢迎 Star、提 Issue 或 PR 一起丰富科研组件库与配色方案！
