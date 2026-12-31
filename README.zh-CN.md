# strategy-research

**这组技能让 AI agent 陪你研究战略、市场和管理问题。** 你把问题定清楚，对结论下判断。agent 负责查资料、留证据、写报告。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)

[安装](#安装) · [试一试](#试一试) · [工作过程](#工作过程) · [里面有什么](#里面有什么) · [English](README.md)

![一棵问题树示例，问题是大型连锁咖啡店怎样决定在哪里开店，分成三个分支、七个问题](docs/issue-tree-zh.png)

*问题树示例。开始查资料之前，由你删减、补充并确认分支。*

## 为什么做这个

让 agent 写一份研究报告，通常会一次拿到很多页。如果它一开始就理解错了问题，要读到最后才会发现。

用这组技能，你可以分阶段看到进展：先定问题，再看问题怎么拆，接着看主要判断，写全文前先看一节样稿。每个阶段都是一页内容，几分钟能看完，随时可以改。

## 安装

**Claude Code**

```
/plugin marketplace add fryderyk-lon/strategy-research
/plugin install strategy-research@strategy-research
```

**Codex**

```bash
codex plugin marketplace add fryderyk-lon/strategy-research
codex plugin add strategy-research@strategy-research
```

**Antigravity**

```bash
agy plugin install https://github.com/fryderyk-lon/strategy-research
```

**Cursor 和其他 agent**

```bash
git clone https://github.com/fryderyk-lon/strategy-research ~/agent-skills/strategy-research
```

然后在 agent 会读的说明文件（例如 `AGENTS.md`、`GEMINI.md` 或 `.cursorrules`）里加一行：

```
For strategy, management or market research, read ~/agent-skills/strategy-research/AGENTS.md first.
```

请保留整个文件夹，不要只复制其中一个技能，因为几个技能共用模板和程序。程序只需要 Python 3.9 或以上版本，不用安装其他东西。

## 试一试

用平常的话说就行，agent 会自己选技能。

| 你说 | 你会得到 |
|---|---|
| “帮我研究一下连锁咖啡店怎么选址。” | 一页问题说明，确认后是一棵问题树 |
| “我们要不要进入澳大利亚市场？先把问题定清楚。” | 先写清要做的决定、可选方案和判断标准，再查资料 |
| “我拿到一份新报告，和现在的结论对不上。” | 它影响了哪些内容，需要退回到哪一步 |
| “我要访谈一位离职的门店经理，帮我写份提纲。” | 一小时 10 到 13 个短问题，必须问的排在前面 |
| “这份报告发出去之前检查一遍。” | 一份清单，列出有误的引文、没有依据的数字和看不懂的段落 |

单个小问题会直接回答，不建项目文件夹，中途也不停下来问你。

## 工作过程

```mermaid
flowchart LR
    A[定题] --> B[问题树] --> C[查资料] --> D[判断] --> E[文章结构] --> F[样稿] --> G[全文]
    C -. 有新材料 .-> B
    D -. 判断不成立 .-> C
```

| 步骤 | 你会得到 | 你要做 |
|---|---|---|
| 定题 | 一页写清问题、读者、用途和范围 | 确认 |
| 问题树 | 问题拆成几部分，写明每部分要查到什么 | 删减、补充、确认 |
| 查资料 | 事实、原文句子和出处 | 通常不用管 |
| 判断 | 主要判断，每条附最强的反对证据 | 认可、修改、不认可，或表示不确定 |
| 文章结构和样稿 | 先是结构，再是写好的一节 | 分别确认 |
| 全文 | 检查过的报告 | 验收 |

它能处理两类问题。想了解一个领域时，它找出共同做法、差别和原因。要做决定时，它比较各个方案，给出建议，并回应最强的反对理由。

### 证据可以核对

资料原文和项目文件放在一起。写判断之前，程序会拿笔记里的每一条引文去核对原文：

```
research-notes.html:1: quote-not-found: store count grew by 21 percent [not found verbatim in ./sources/report.txt]
1 quote(s) checked, 1 finding(s): FAIL
```

这个例子里，原文写的是 12%，笔记误写成了 21%。其他程序会复算记录下来的数字，并指出正文里哪些数字在笔记中找不到依据。

## 里面有什么

| 技能 | 用来做什么 |
|---|---|
| `research` | 负责整个项目，从定题一路做到成文 |
| `issue-tree` | 拆解问题、删减分支、按新发现更新 |
| `interview` | 选专家，写访谈提纲和问卷，把访谈记录整理成发现 |
| `writing` | 把研究发现写成文章结构、样稿和全文，也可以检查写好的文章 |

**47 张方法卡。** 每张卡写明这个方法回答什么问题、什么时候不该用、常见误用，以及来源有多可靠。问题需要时，agent 才打开对应的卡。

| 类别 | 例子 |
|---|---|
| 分析框架和质疑 | 五力分析、情景规划、竞争对手反应、质疑一个判断的方法 |
| 研究方法 | 产品拆解、多家公司对比、访谈、问卷、来源互相矛盾时怎么办 |
| 数字 | 市场规模、单位经济、净现值、指标设计、AI 模型评测 |
| 问题类型 | 市场进入、增长、定价、降本、商业尽职调查 |
| 中国相关 | 官方统计口径、监管表态 |

**模板和程序。** 八个项目文件模板，以及检查引文、数字、页面结构和进度的 Python 程序。

## 使用须知

- **文件**：项目放在工作文件夹的 `research-projects/<日期>-<名称>/` 里，你和 agent 看的是同一份文件。
- **语言**：报告用你的语言写。文件名、工作文件的栏目名和状态词固定用英文，因为程序要读取它们。
- **自动提醒和拦截**：在 Claude Code 里，插件会提醒 agent 当前进行到哪一步。你确认或跳过样稿之前，它会拦住全文写作。其他 agent 按技能里的文字执行同样的规则。
- **页面版式**：检查版式需要浏览器。如果 agent 没有浏览器，它会说明，这部分由你来看。

测试内置程序（可选）：`python3 -m unittest discover -s scripts/tests`

## 致谢

部分方法卡借鉴了 DogInfantry 的 [claude-skill-management-consultant-B1](https://github.com/DogInfantry/claude-skill-management-consultant-B1) 和 gcamilo 的 [management-consulting](https://github.com/gcamilo/management-consulting)，详见 [NOTICE](NOTICE)。每张卡写明了方法的公开来源。卡片中提到的咨询公司与本项目没有关系。

## 许可

[MIT](LICENSE)
