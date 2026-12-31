#!/usr/bin/env python3
"""PreToolUse hook: block writing to final/ until the sample is confirmed or skipped with the user's words.

Applies only inside a project whose progress.md names this plugin. For Bash it looks at the
places a command writes to: redirects, the target of cp, mv and similar, tee, touch, mkdir,
sed -i, -o options, and plain file calls in inline Python. Reading and copying out of final/ pass.
Not seen: a path built inside a script or held in a variable; after_write.py finds those files
right after they were written.
"""
import json
import os
import re
import shlex
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import doc_text  # noqa: E402
import progress_file  # noqa: E402

HEREDOC = re.compile(r"(<<-?\s*(['\"]?)(\w+)\2[^\n]*\n)(.*?)^\s*\3\s*$", re.S | re.M)
TEXT = r"""\s*['"]([^'"\n]+)['"]\s*"""
INLINE_WRITES = [re.compile(p) for p in (
    r"\bopen\(" + TEXT + r""",\s*(?:mode\s*=\s*)?['"][wax]""",
    r"\bPath\(" + TEXT + r"\)\.(?:write_text|write_bytes|touch|mkdir)\b",
    r"\bshutil\.(?:copy|copy2|copyfile|copytree|move)\([^,\n]+," + TEXT,
)]
TO_LAST = {"cp", "mv", "install", "rsync", "ln", "ditto"}
TO_ALL = {"tee", "touch", "mkdir", "truncate"}
OUT_OPTIONS = {"-o", "--output", "-O", "--outfile"}
PUNCTUATION = set("();<>|&")


def blocked_project(path):
    """Return the project folder when path lies in final/ of a project whose sample is open."""
    path = Path(os.path.normpath(str(path)))
    for folder in [path, *path.parents]:
        if folder.name.lower() == "final":
            data = progress_file.read(folder.parent / "progress.md")
            if data:
                return None if progress_file.sample_open(data) else folder.parent
    return None


def split(command):
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    return list(lexer)


def segments(command):
    """Yield (words, redirect targets, parentheses that follow) for each simple command."""
    command = command.replace("\\\n", " ").replace("\n", " ; ")
    try:
        tokens = split(command)
    except ValueError:
        tokens = split(re.sub(r"['\"\\]", " ", command))
    words, outs, mode = [], [], None
    for token in tokens:
        if token and set(token) <= PUNCTUATION:
            if ">" in token or "<" in token:
                mode = "out" if ">" in token else "in"
                if words and words[-1].isdigit():
                    words.pop()
                continue
            yield words, outs, [c for c in token if c in "()"]
            words, outs, mode = [], [], None
        elif mode:
            if mode == "out" and not token.isdigit() and token != "-":
                outs.append(token)
            mode = None
        else:
            words.append(token)
    yield words, outs, []


def written(words):
    """Return the paths a simple command writes to."""
    while words and re.match(r"^\w+=", words[0]):
        words = words[1:]
    if not words:
        return []
    name, args = os.path.basename(words[0]), words[1:]
    plain = [a for a in args if not a.startswith("-")]
    found = []
    for i, arg in enumerate(args):
        if arg in OUT_OPTIONS and i + 1 < len(args) and name not in ("grep", "rg", "ls", "find"):
            found.append(args[i + 1])
        elif arg.startswith(("--output=", "--outfile=", "of=")):
            found.append(arg.split("=", 1)[1])
    if name in TO_ALL:
        found += plain
    elif name in TO_LAST:
        if "-t" in args[:-1]:
            found.append(args[args.index("-t") + 1])
        elif plain:
            found.append(plain[-1])
    elif name in ("sed", "perl") and any(re.match(r"^-\w*i", a) for a in args):
        found += plain
    return found


def targets(payload):
    cwd = Path(payload.get("cwd") or ".")
    args = payload.get("tool_input") or {}
    if payload.get("tool_name") != "Bash":
        name = args.get("file_path")
        return [cwd / name] if name else []
    command = args.get("command") or ""
    found, here, outer = [], cwd, []
    for words, outs, parentheses in segments(HEREDOC.sub(r"\1", command)):
        if len(words) > 1 and words[0] == "cd":
            here = here / Path(words[1]).expanduser()
        found += [here / Path(p).expanduser() for p in outs + written(words)]
        for mark in parentheses:
            if mark == "(":
                outer.append(here)
            elif outer:
                here = outer.pop()
    for pattern in INLINE_WRITES:
        found += [here / Path(p).expanduser() for p in pattern.findall(command)]
    return found


def main():
    doc_text.utf8_streams()
    payload = json.load(sys.stdin)
    for path in targets(payload):
        project = blocked_project(path)
        if project:
            reason = (f"The sample has no record of the user's confirmation, so the full text cannot be written "
                      f"({project.name}). Ask the user to confirm the sample first and write their words in the "
                      "Sample row of progress.md. If the user clearly says to skip it, set the state to "
                      "\"skipped\" and record their words.")
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                  "permissionDecision": "deny", "permissionDecisionReason": reason}}, ensure_ascii=False))
            return


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a fault here must not stop other work
        print(f"gate.py: {error}", file=sys.stderr)
    sys.exit(0)
