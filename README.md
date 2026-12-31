# strategy-research

**Skills that make an AI agent your research partner on strategy, market and management questions.** You settle the question and judge the conclusions. The agent looks up sources, keeps the evidence and writes the report.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)

[Install](#install) · [Try it](#try-it) · [How it works](#how-it-works) · [What is inside](#what-is-inside) · [中文说明](README.zh-CN.md)

![An issue tree for the question of how large coffee chains decide where to open a store, with three branches and seven questions](docs/issue-tree-en.png)

*An example issue tree. You cut, add and confirm branches before the research starts.*

## Why

Ask an agent for a research report and you usually get many pages at once. If it misread the question, you find out at the end.

Here you see the work in stages. The question comes first, then its parts, then the judgments, then one finished section before the full report. Each stage is a page you can read in a few minutes and change.

## Install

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

**Cursor and other agents**

```bash
git clone https://github.com/fryderyk-lon/strategy-research ~/agent-skills/strategy-research
```

Then add this line to the instruction file your agent reads, such as `AGENTS.md`, `GEMINI.md` or `.cursorrules`:

```
For strategy, management or market research, read ~/agent-skills/strategy-research/AGENTS.md first.
```

Keep the whole folder together instead of copying single skills, because the skills share templates and programs. The programs need Python 3.9 or later and nothing else.

## Try it

Ask in your own words. The agent picks the skill.

| You say | You get |
|---|---|
| "Help me research how coffee chains decide where to open stores." | A one-page problem statement to confirm, then an issue tree |
| "Should we enter the Australian market? Start with the question itself." | The decision, the options and the criteria, before any research |
| "I have a new report that contradicts this." | What it changes, and which step to go back to |
| "Write an interview guide for a former store manager." | 10 to 13 short questions for an hour, the essential ones first |
| "Check this report before it goes out." | A list of wrong quotes, numbers without a basis and unclear passages |

A single small question gets a direct answer, with no project folder and no stops for confirmation.

## How it works

```mermaid
flowchart LR
    A[Framing] --> B[Issue tree] --> C[Research] --> D[Judgments] --> E[Outline] --> F[Sample] --> G[Full text]
    C -. new material .-> B
    D -. a judgment fails .-> C
```

| Step | What you get | What you do |
|---|---|---|
| Framing | The question, reader, use and scope on one page | Confirm |
| Issue tree | The question split into parts, with what each part must bring back | Cut, add, confirm |
| Research | Facts with the original words and the source | Usually nothing |
| Judgments | The main judgments, each with its strongest counter-evidence | Agree, revise, disagree or say you are unsure |
| Outline and sample | The structure, then one finished section | Confirm each |
| Full text | The checked report | Accept |

It handles two kinds of question. To understand a field, it looks for what is common, what differs and why. To make a decision, it compares the options, recommends one and answers the strongest objection.

### Evidence you can check

Sources are stored with the project. Before the judgments, a program looks up every recorded quote in its source:

```
research-notes.html:1: quote-not-found: store count grew by 21 percent [not found verbatim in ./sources/report.txt]
1 quote(s) checked, 1 finding(s): FAIL
```

The source says 12 percent, and the notes had turned it into 21. Other programs recompute the recorded numbers and point out figures in the text that have no basis in the notes.

## What is inside

| Skill | Use it to |
|---|---|
| `research` | Run a project from the question to the finished text |
| `issue-tree` | Break a question down, prune it, update it with new findings |
| `interview` | Choose experts, write guides and questionnaires, turn transcripts into findings |
| `writing` | Go from findings to an outline, a sample and the full text, or check a finished text |

**47 method cards.** Each card says what question the method answers, when not to use it, how it is misused and how strong its source is. The agent opens a card only when a question needs it.

| Area | Examples |
|---|---|
| Frameworks and challenge | Five forces, scenario planning, competitor reaction, ways to challenge a judgment |
| Research methods | Product teardown, comparing many companies, interviews, questionnaires, conflicting sources |
| Numbers | Market sizing, unit economics, net present value, metric design, evaluating AI models |
| Kinds of question | Market entry, growth, pricing, cost reduction, commercial due diligence |
| Chinese context | Official statistics, regulator statements |

**Templates and programs.** Eight templates for the project files, and Python programs that check quotes, numbers, page structure and progress.

## Good to know

- **Your files.** A project lives in `research-projects/<date>-<name>/` in your working folder. You and the agent work from the same pages.
- **Language.** Reports are written in your language. File names, headings of the working files and status words stay in English, because the programs read them.
- **Reminders and blocks.** In Claude Code, the plugin reminds the agent of the current step and blocks the full text until you have confirmed or skipped the sample. Other agents follow the same rules from the skill text.
- **Page layout.** Checking how a page looks needs a browser. An agent without one says so and leaves that check to you.

To test the programs (optional): `python3 -m unittest discover -s scripts/tests`

## Credits

Some method cards use ideas from [claude-skill-management-consultant-B1](https://github.com/DogInfantry/claude-skill-management-consultant-B1) by DogInfantry and [management-consulting](https://github.com/gcamilo/management-consulting) by gcamilo. See [NOTICE](NOTICE). Each card names the published sources of its method. No consulting firm named in the cards is connected with this project.

## License

[MIT](LICENSE)
