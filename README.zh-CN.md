# strategy-research

[English](README.md)

一组技能，让 AI agent 和你一起把战略、管理或市场问题从提出做到成文。既能用来了解一个领域（是什么、别人怎么做），也能用来做决策（要不要做、选哪个）。

只要 agent 能读文件、能运行 Python 就能用，例如 Claude Code、Codex、Antigravity、Cursor。要看页面版式，agent 还需要能打开浏览器。打不开时它会说明，由你来看版式。

## 能做什么

| 步骤 | 得到什么 | 你要做什么 |
|---|---|---|
| 定题 | 一页纸写清问题、读者、用途和范围 | 确认 |
| 问题树 | 问题拆成分支，写明每个分支要查到什么 | 删减、补充、确认 |
| 查资料 | 事实、原文句子和出处 | 不用做 |
| 判断 | 主要判断，每条附最强的反对证据 | 认可、修改或不认可 |
| 成文结构和样稿 | 先看结构，再看写好的一节 | 确认 |
| 全文 | 检查过的报告 | 验收 |

- 该由你决定的地方，agent 会停下来。新材料影响了前面的结论，它会退回到对应的步骤。
- 47 张方法卡，包括市场规模、单位经济、定价、尽职调查、情景规划等，写明什么时候适用、常见误用和来源可靠程度。
- 程序会拿引文核对原文、复算数字，并找出没有依据的数字。
- 文件名和栏目名固定用英文，内容用你的语言写。

## 安装

请保留整个文件夹，技能要用到里面共用的模板和程序。需要 Python 3.9 或以上版本，不需要安装其他东西。

**Claude Code**
```
/plugin marketplace add fryderyk-lon/strategy-research
/plugin install strategy-research@strategy-research
```
这样安装会同时启用两项自动功能：提醒当前进行到哪一步；样稿没有确认时，拦住全文写作。

**其他 agent**

1. 克隆仓库或解压 zip，例如放到 `~/agent-skills/strategy-research`。
2. 在 agent 会读的说明文件（`AGENTS.md`、`GEMINI.md`、`.cursorrules` 等）里加一行：
```
For strategy, management or market research, read ~/agent-skills/strategy-research/AGENTS.md first.
```

## 使用

直接说想弄清什么：

- “帮我研究一下连锁咖啡店怎么选址。”
- “我们要不要进入澳大利亚市场？先把问题定清楚。”
- “给这个问题搭一棵问题树。”
- “这份报告发出去之前检查一遍。”

项目文件放在工作文件夹的 `research-projects/<日期>-<名称>/` 里。单个小问题会直接回答，不建文件夹。

## 检查程序

```
python3 -m unittest discover -s scripts/tests
```

## 致谢

部分方法卡借鉴了 DogInfantry 的 [claude-skill-management-consultant-B1](https://github.com/DogInfantry/claude-skill-management-consultant-B1) 和 gcamilo 的 [management-consulting](https://github.com/gcamilo/management-consulting)，详见 [NOTICE](NOTICE)。每种方法的公开来源写在各自的卡片上。卡片中提到的咨询公司与本项目没有关系。

## 许可

[MIT](LICENSE)
