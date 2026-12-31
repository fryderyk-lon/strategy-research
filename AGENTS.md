# strategy-research: entry point for any agent

This folder holds four skills for strategy, management and market research. `<root>` in the skills means this folder.

| Read | When |
|---|---|
| `skills/research/SKILL.md` | a question is to be researched, continued, closed or changed by new material. Start here when in doubt |
| `skills/issue-tree/SKILL.md` | the structure of a question is to be built, pruned, checked or updated |
| `skills/interview/SKILL.md` | experts, interview guides, questionnaires, transcripts |
| `skills/writing/SKILL.md` | findings become a text, or a finished text is checked |

- Open the skill that fits, then only the files it names.
- Where a skill calls another skill by name, open the file in this table.
- A skill asks for a subagent and there is none: start a fresh session for that task, or do it as a separate pass and say that it was not independent.
- The programs in `scripts/` need Python 3.9 or later and nothing else. `python` on Windows where the skills say `python3`.
- Project files go into the user's working folder, never into this folder.
