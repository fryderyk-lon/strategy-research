#!/usr/bin/env python3
"""UserPromptSubmit and SessionStart hook: print the open step of the active project.

Looks for research-projects/*/progress.md in the session's folder and the folders above it.
Prints nothing when no project of this plugin is in progress. Never blocks: always exits 0.
"""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import doc_text  # noqa: E402
import progress_file  # noqa: E402


def active(starts):
    found = {}
    for start in starts:
        if not start:
            continue
        here = Path(start).resolve()
        for folder in [here, *here.parents]:
            for path in folder.glob("research-projects/*/progress.md"):
                data = progress_file.read(path)
                if data and data["state"] == "in progress":
                    found[path] = data
            if (folder / ".git").exists():
                break
    inside = [Path(s).resolve() for s in starts if s]

    def rank(item):
        folder = item[0].parent
        return any(folder == s or folder in s.parents for s in inside), item[0].stat().st_mtime

    return sorted(found.items(), key=rank, reverse=True)


def main():
    doc_text.utf8_streams()
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = {}
    projects = active([payload.get("cwd"), os.environ.get("CLAUDE_PROJECT_DIR")])
    if not projects:
        return
    lines = ["strategy-research, open research projects (the current folder first, then the newest). Ignore this when the message is about something else."]
    for path, data in projects[:3]:
        lines.append(f"- {path.parent}: current step {data['step'] or 'not written'}; waiting for {progress_file.waiting(data)}")
    if len(projects) > 3:
        lines.append(f"- {len(projects) - 3} more: " + ", ".join(path.parent.name for path, _ in projects[3:]))
    if any(progress_file.waiting(d) != progress_file.NOTHING for _, d in projects):
        lines.append("Only a clear yes confirms. A question or an addition does not. Record the user's words in progress.md before the next step.")
    if "--reread" in sys.argv:
        lines.append("Before going on, read progress.md, the project files of the current step and the skill of that step again.")
    print("\n".join(lines))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a reminder must never disturb the session
        print(f"remind.py: {error}", file=sys.stderr)
    sys.exit(0)
