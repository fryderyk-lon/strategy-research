#!/usr/bin/env python3
"""PostToolUse hook: report a file that reached final/ although the sample is still open.

gate.py stops the writes it can see beforehand. This check looks at the folder itself, so the
way a file was written does not matter. It reports files written in the last ten minutes and
after progress.md was last changed.
"""
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import doc_text  # noqa: E402
import progress_file  # noqa: E402
import remind  # noqa: E402


def new_files(project, now):
    limit = max(now - 600, (project / "progress.md").stat().st_mtime)
    return [p for p in (project / "final").rglob("*")
            if p.is_file() and not p.name.startswith(".") and p.stat().st_ctime > limit]


def main():
    doc_text.utf8_streams()
    payload = json.load(sys.stdin)
    for path, data in remind.active([payload.get("cwd"), os.environ.get("CLAUDE_PROJECT_DIR")]):
        if progress_file.sample_open(data):
            continue
        files = new_files(path.parent, time.time())
        if files:
            names = ", ".join(str(p) for p in files[:5])
            print(json.dumps({"decision": "block", "reason":
                  f"The sample has no record of the user's confirmation, but new files appeared in final/: {names}. "
                  "Move them to archive/ and ask the user to confirm the sample first. If the user had in fact "
                  "agreed or asked to skip it, add their words to progress.md."},
                  ensure_ascii=False))
            return


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a fault here must not stop other work
        print(f"after_write.py: {error}", file=sys.stderr)
    sys.exit(0)
