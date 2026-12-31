"""Read progress.md of a strategy-research project. Python 3.9, standard library only.

Field names, step names and state words are matched without regard to case; full-width colons are accepted.
"""
import re
from pathlib import Path

MARKER = re.compile(r"^Plugin[:：]\s*strategy-research\s*$", re.M | re.I)
STEPS = ["Framing", "Issue tree", "Judgments", "Outline", "Sample", "Full text"]
NOTHING = "none"
PENDING = "awaiting confirmation"


def step_name(text):
    """The step's own spelling of a step name; other text comes back as it is."""
    return next((s for s in STEPS if s.lower() == text.lower()), text)


def read(path):
    """Return the fields and steps of a project file, or None when it is not one of this plugin."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None
    if not MARKER.search(text):
        return None

    def field(name):
        found = re.search(r"^" + name + r"[:：][ \t]*(.*)$", text, re.M | re.I)
        return found.group(1).strip() if found else ""

    steps = {}
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2:
                steps[step_name(cells[0])] = {"state": cells[1].lower(), "words": cells[3] if len(cells) > 3 else ""}
    waits = field("Waiting for")
    return {"state": field("Status").lower(), "step": field("Current step"),
            "waits": NOTHING if waits.lower() == NOTHING else waits, "steps": steps}


def waiting(data):
    """Names that wait for the user: rows awaiting confirmation, and the field when it is not an answered row."""
    names = [name for name, row in data["steps"].items() if row["state"] == PENDING]
    field = data["waits"]
    if field not in ("", NOTHING) and step_name(field) not in data["steps"]:
        names = [n for n in names if n.lower() not in field.lower()] + [field]
    return ", ".join(names) or NOTHING


def has_words(row):
    return bool(row.get("words", "").strip("“”‘’\"' 　-–—"))


def sample_open(data):
    """True when the full text may be written."""
    row = data["steps"].get("Sample", {})
    return row.get("state") in ("confirmed", "skipped") and has_words(row)
