# strategy-research

[中文说明](README.zh-CN.md)

Skills that let an AI agent run a strategy, management or market question from the first request to a finished text, together with you. For exploring a field (what is it, how do others do it) and for decisions (should we, which option).

It works with any agent that can read files and run Python: Claude Code, Codex, Antigravity, Cursor and others. To look at the layout of a page the agent also needs a browser; without one it says so and leaves that look to you.

## What it does

| Step | What you get | What you do |
|---|---|---|
| Framing | the question, reader, use and scope on one page | confirm |
| Issue tree | the question taken apart, with what each branch must bring back | cut, add, confirm |
| Research | facts with the original words and the source | nothing |
| Judgments | the main judgments, each with its strongest counter-evidence | agree, revise or disagree |
| Outline, sample | the structure, then one finished section | confirm |
| Full text | the report, checked | accept |

- The agent stops where a decision is yours, and goes back to the right step when new material changes something.
- 47 method cards (market sizing, unit economics, pricing, due diligence, scenario planning and more) say when a method fits, how it is misused and how strong its source is.
- Programs check quotes against the stored sources, recompute numbers and find figures without a basis.
- The files keep English names and labels. The content is written in your language.

## Install

Keep the folder in one piece: the skills use its shared templates and programs. Python 3.9 or later, no other dependency.

**Claude Code**
```
/plugin marketplace add fryderyk-lon/strategy-research
/plugin install strategy-research@strategy-research
```
This also turns on the hooks: a reminder of the open step, and a block on the full text until you confirmed the sample.

**Any other agent**

1. Clone the repository or unpack the zip, for example to `~/agent-skills/strategy-research`.
2. Add one line to the instruction file your agent reads (`AGENTS.md`, `GEMINI.md`, `.cursorrules` …):
```
For strategy, management or market research, read ~/agent-skills/strategy-research/AGENTS.md first.
```

## Use

Say what you want to know:

- "Help me research how coffee chains decide where to open stores."
- "Should we enter the Australian market? Start with the question itself."
- "Build an issue tree for this."
- "Check this report before it goes out."

A project lives in `research-projects/<date>-<name>/` in your working folder. A small single question is answered directly, without a folder.

## Check the programs

```
python3 -m unittest discover -s scripts/tests
```

## Credits

Some method cards use ideas from [claude-skill-management-consultant-B1](https://github.com/DogInfantry/claude-skill-management-consultant-B1) by DogInfantry and [management-consulting](https://github.com/gcamilo/management-consulting) by gcamilo. See [NOTICE](NOTICE). The published sources of each method are named on its card. No consulting firm named in the cards is connected with this project.

## License

[MIT](LICENSE)
