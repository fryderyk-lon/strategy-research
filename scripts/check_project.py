#!/usr/bin/env python3
"""Check the files of one strategy-research project with one command.

Python 3 standard library only. Exit code 0: nothing has to be changed. 1: something has to be
changed. 2: usage error.
Usage: check_project.py PROJECT_FOLDER [--json]
Result groups: must fix (must_fix), please judge (judge), not checked (not_checked). A missing file is
skipped and listed under not checked. Quotes, page structure and numbers are checked by check_quotes.py,
check_render.py and check_numbers.py.
"""
import argparse
import contextlib
import html
import io
import json
import os
import re
import sys
from html.parser import HTMLParser

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import check_numbers
import check_quotes
import check_render
import doc_text
import progress_file

TEMPLATES = os.path.join(os.path.dirname(HERE), "templates")
PAGES = ["problem-statement.html", "issue-tree.html", "research-notes.html", "conclusions.html", "outline.html"]
DELIVERABLE_EXT = (".html", ".htm", ".md", ".docx")
STEPS = progress_file.STEPS
STEP_STATES = ["not started", "awaiting confirmation", "confirmed", "skipped", "needs update"]
FIELDS = ["Status", "Type", "Current step", "Waiting for"]
ALLOWED = {"Status": ("in progress", "paused", "done"), "Type": ("exploratory", "decision")}
BRANCH_STATES = re.compile(r"^(?:open|partly found|found|not found|needs interview)\s*(?:[（(].*)?$", re.S | re.I)
TAGS = ["from user", "from sources", "assumed"]
OTHER_NAMES = ("other", "others", "miscellaneous")

# [[text]], but not a link such as [[1]](#ref) and not an array such as [[1, 2]]
PLACEHOLDER = re.compile(r"\[\[(?![\d\s.,'\"+-]*\]\])[^\[\]\n]+\]\](?!\()")
COMMENT = re.compile(r"<!--.*?-->", re.S)
NODE_NUMBER = re.compile(r"^\s*(\d+(?:\.\d+)*)\s*(.*)$", re.S)
CUT_DATE = re.compile(r"\d{4}\s*[-/.年]\s*\d{1,2}|\d{1,2}\s*月\s*\d{1,2}\s*日|\d{1,2}/\d{1,2}/\d{4}"
                      r"|(?i:\b" + check_numbers.MONTHS + r")\s*(?:\d{1,2}(?:st|nd|rd|th)?,?\s*)?\d{4}"
                      r"|\b\d{1,2}(?:st|nd|rd|th)?\s+(?i:" + check_numbers.MONTHS + r")(?![A-Za-z])")

NUM = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
CN_SCALE = r"(?:万亿|亿|万|千|百)?"
CN_UNIT = (r"(?:" + CN_SCALE + r"(?:美元|欧元|港元|日元|元)|%|‰|个百分点|百分点|个月|" + CN_SCALE +
           r"(?:人次|人|家|个|件|套|台|辆|次|户|单|份|条|款|名|位|笔|张|本|吨|公里|千米|平方米|米|亩|小时|分钟|天|周|年|倍)|万亿|亿|万)")
UNIT = r"(?:" + CN_UNIT + r"|" + check_numbers.EN_UNIT + r")"
ANY_NUM = re.compile(NUM)
# a number with a currency before it, a scale word or a unit after it
QUANTITY = re.compile(r"(?<![\d.,])(?P<cur>" + check_numbers.CURRENCY + r"\s?)?(?P<num>" + NUM + r")(?!\d|\.\d)"
                      r"(?:[ \t-]?(?P<scale>(?(cur)" + check_numbers.SCALE_MONEY + r"|" + check_numbers.SCALE_PLAIN + r")))?"
                      r"(?:[\s-]*(?P<unit>" + UNIT + r"))?")
RANGE_START = re.compile(r"(?<![\d.,A-Za-z-])(?P<cur>" + check_numbers.CURRENCY + r"\s?)?(?P<num>" + NUM +
                         r")\s*(?:[-–—~～至到]|\bto\b)\s*$")
# words after which a number names a place in a document, not a quantity
REFERENCE_WORD = re.compile(r"(?:第|表|图|\b(?i:section|chapter|table|figure|fig\.|exhibit|appendix|annex|page|p\.|pp\."
                            r"|step|phase|stage|tier|level|type|no\.|version|release|part|option|question|line|item"
                            r"|branch|judgment|scenario))\s*$")
FULL_WIDTH = str.maketrans("０１２３４５６７８９％．", "0123456789%.")

RENDER_KINDS = {"alt-missing": "image has no alternative text", "anchor-missing": "anchor link has no target",
                "duplicate-id": "id used twice", "external-link-bad": "external link does not open",
                "link-missing": "linked file does not exist", "source-line-missing": "figure or table has no source line",
                "table-malformed": "table structure is wrong"}
QUOTE_KINDS = {"no-source": "quote names no source file", "source-missing": "the source file of the quote is not found",
               "quote-not-found": "the quote is not found in the source text"}
NUMBER_KINDS = {"recompute-mismatch": "recomputed result differs from the recorded value",
                "sum-mismatch": "parts do not add up to the total", "cannot-compute": "cannot recompute",
                "report-mismatch": "number in the text differs from the recorded value",
                "label-not-found": "the label of this number is not in the text, so nothing was compared",
                "table-sum-mismatch": "table total does not add up",
                "table-rounding-gap": "the gap in the table total may come from rounding; check it and note it below the table"}


class Result(object):
    def __init__(self):
        self.must_fix, self.judge, self.not_checked = [], [], []

    def must(self, file, location, problem):
        self.must_fix.append({"file": file, "location": str(location), "problem": problem})

    def ask(self, file, location, problem):
        self.judge.append({"file": file, "location": str(location), "problem": problem})

    def skip(self, file, problem, location=""):
        self.not_checked.append({"file": file, "location": str(location), "problem": problem})


def read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def line_of(number):
    return "line %s" % number if number else ""


def call(module, argv):
    """Run another check's main() with --json; return (exit code, result or None, error text)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = module.main(argv + ["--json"])
    try:
        return code, json.loads(out.getvalue()), err.getvalue().strip()
    except ValueError:
        return code, None, err.getvalue().strip()


# ---------- the project pages ----------

class Page(HTMLParser):
    """Collects the tables, h3 headings, tree nodes and the first state line of a project page."""

    def __init__(self, text):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.tables, self.headings, self.nodes, self.state = [], [], [], None
        self._cell = self._text = self._node = None
        self._spans = []
        self._depth = 0
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        classes = (dict(attrs).get("class") or "").split()
        line = self.getpos()[0]
        if tag == "table":
            self.tables.append([])
        elif tag == "tr" and self.tables:
            self.tables[-1].append((line, []))
        elif tag in ("td", "th") and self.tables and self.tables[-1]:
            self._cell = []
        elif tag in ("br", "p", "li") and self._cell is not None:
            self._cell.append(" ")
        if tag == "h3" or ("state" in classes and self.state is None and self._text is None):
            self._text = {"tag": tag, "line": line, "buf": [], "state": "state" in classes}
        if tag == "div":
            if self._node is not None:
                self._depth += 1
            elif "node" in classes and ("leaf" in classes or "branch" in classes):
                self._node = {"line": line, "leaf": "leaf" in classes, "first": "first" in classes,
                              "name": [], "tags": []}
                self._depth = 0
        if tag == "span" and self._node is not None:
            kind = "tag" if "tag" in classes else "dim" if "dim" in classes else "name"
            self._spans.append(kind)
            if kind == "tag":
                self._node["tags"].append("")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None:
            self.tables[-1][-1][1].append("".join(self._cell).strip())
            self._cell = None
        if self._text is not None and tag == self._text["tag"]:
            value = (self._text["line"], "".join(self._text["buf"]).strip())
            if self._text["state"]:
                self.state = value
            else:
                self.headings.append(value)
            self._text = None
        if tag == "span" and self._spans:
            self._spans.pop()
        if tag == "div" and self._node is not None:
            if self._depth:
                self._depth -= 1
            else:
                self._node["name"] = "".join(self._node["name"]).strip()
                self.nodes.append(self._node)
                self._node = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)
        if self._text is not None:
            self._text["buf"].append(data)
        if self._node is not None:
            kind = self._spans[-1] if self._spans else "name"
            if kind == "tag":
                self._node["tags"][-1] += data
            elif kind == "name":
                self._node["name"].append(data)

    def table(self, column):
        """Return the rows of the first table with this column as (line, {header: cell}), or None."""
        for rows in self.tables:
            if rows and any(plain(column) in plain(head) for head in rows[0][1]):
                return [(line, dict(zip(rows[0][1], cells))) for line, cells in rows[1:] if cells]
        return None


def plain(text):
    """Text as it is compared: without regard to case and to the kind of apostrophe."""
    return text.replace("’", "'").casefold()


def column(row, name):
    return next((v for k, v in row.items() if plain(name) in plain(k)), "")


def check_placeholders(res, name, lines, known, any_bracket, unit="line"):
    for number, line in enumerate(lines, 1):
        for found in PLACEHOLDER.findall(line):
            if any_bracket or found in known:
                res.must(name, "%s %d" % (unit, number), "template placeholder left: " + found)


def visible_lines(path):
    """Lines of a page or Markdown file without comments, scripts, styles and code."""
    blank = doc_text.blank
    text = COMMENT.sub(blank, read_text(path))
    if path.lower().endswith((".html", ".htm")):
        text = re.sub(r"(?is)<(script|style|pre|code)\b.*?</\1\s*>", blank, text)
        text = html.unescape(text)
    else:
        text = re.sub(r"^ {0,3}(`{3,}|~{3,})(?![`~]).*?^ {0,3}\1[`~]*[ \t]*$", blank, text, flags=re.S | re.M)
        text = re.sub(r"`[^`\n]*`", "", text)
    return text.split("\n")


def template_placeholders():
    found = set()
    for name in os.listdir(TEMPLATES):
        found.update(PLACEHOLDER.findall(COMMENT.sub("", read_text(os.path.join(TEMPLATES, name)))))
    return found


def check_progress(res, root):
    """Return the parsed progress.md, or None."""
    name = "progress.md"
    path = os.path.join(root, name)
    if not os.path.isfile(path):
        res.skip(name, "file does not exist; whether the user's verdicts should be filled in was not checked either")
        return None
    data = progress_file.read(path)
    if data is None:
        res.must(name, "field Plugin", 'the line "Plugin: strategy-research" is missing (or the file is not UTF-8)')
        res.skip(name, "the plugin line is missing, so the other fields and the step rows were not checked")
        return None
    text = read_text(path)
    check_placeholders(res, name, visible_lines(path), template_placeholders(), True)
    for field in FIELDS:
        if not re.search(r"(?im)^" + field + r"[:：][ \t]*\S", text):
            res.must(name, "field " + field, "field is missing or empty: " + field)
    for field, allowed in ALLOWED.items():
        found = re.search(r"(?im)^" + field + r"[:：][ \t]*(\S.*?)[ \t]*$", text)
        if found and "[[" not in found.group(1) and found.group(1).lower() not in allowed:
            res.must(name, "field " + field, '"%s" is not one of: %s' % (found.group(1), ", ".join(allowed)))
    lines = {}
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("|"):
            lines[progress_file.step_name(line.strip().strip("|").split("|")[0].strip())] = number
    for step in STEPS:
        row = data["steps"].get(step)
        if row is None:
            res.must(name, "step " + step, "step row is missing: " + step)
            continue
        where = line_of(lines.get(step))
        if row["state"] not in STEP_STATES:
            res.must(name, where, 'state "%s" of step %s is not one of: %s' % (row["state"], step, ", ".join(STEP_STATES)))
        if row["state"] in ("confirmed", "skipped") and not progress_file.has_words(row):
            res.must(name, where, "step %s is %s, but the user's words are missing" % (step, row["state"]))
    waits = data["waits"]
    pending = [s for s in STEPS if data["steps"].get(s, {}).get("state") == progress_file.PENDING]
    if waits == progress_file.NOTHING and pending:
        res.must(name, "field Waiting for", 'awaiting confirmation: %s, but "Waiting for" is "none"' % ", ".join(pending))
    words = [w.strip(" .") for w in re.split(r"[,，、;；]|\band\b", re.sub(r"[（(].*?[）)]", "", waits))]
    missing = [s for s in pending if s.lower() not in waits.lower()]
    if waits and waits != progress_file.NOTHING and missing:
        res.must(name, "field Waiting for", 'awaiting confirmation but not named in "Waiting for": ' + ", ".join(missing))
    for word in words:
        step = progress_file.step_name(word)
        if step in STEPS and step not in pending:
            res.must(name, "field Waiting for", '"Waiting for" names %s, but that step row is not awaiting confirmation' % step)
    return data


def check_tree(res, page):
    """Check issue-tree.html; return the set of numbers in the tree, or None when no leaf was found."""
    name = "issue-tree.html"
    numbers, leaves, focus = set(), [], set()
    for node in page.nodes:
        match = NODE_NUMBER.match(node["name"])
        number, label = (match.group(1), match.group(2).strip()) if match else (None, node["name"])
        where = "No. " + number if number else line_of(node["line"])
        if label.lower() in OTHER_NAMES:
            res.must(name, where, 'a branch is called "%s"' % label)
        if number:
            numbers.add(number)
        if not node["leaf"]:
            continue
        if number is None:
            res.must(name, where, "leaf has no number, so it cannot appear in the table of part 3: " + label)
        elif number in leaves:
            res.must(name, where, "leaf number used twice: " + number)
        else:
            leaves.append(number)
        if node["first"] and number:
            focus.add(number)
        tags = [t.strip() for t in node["tags"]]
        if not tags:
            res.must(name, where, "leaf has no source tag (%s)" % ", ".join(TAGS))
        for tag in tags:
            if tag.lower() not in TAGS:
                res.must(name, where, 'source tag "%s" is not one of: %s' % (tag, ", ".join(TAGS)))
    if not any(node["leaf"] for node in page.nodes):
        res.skip(name, "no leaf node (class node leaf) found in the tree; numbers and tags were not checked")
        numbers = None

    rows = page.table("Analysis and exhibit")
    planned = rows is not None
    if not planned:
        rows = page.table("Needed")
        if rows is not None:
            res.skip(name, 'the tree table has no column "Analysis and exhibit", so the analysis of priority branches '
                           "was not checked; add it at the next change of the tree")
    if rows is None:
        res.must(name, "part 3", 'the table of part 3 is not found (headers "Needed" and "Analysis and exhibit")')
    else:
        listed = set()
        for line, row in rows:
            cell = column(row, "No.")
            here = re.findall(r"\d+(?:\.\d+)*", cell)
            listed.update(here)
            where = "No. " + cell if cell else line_of(line)
            for number in here:
                if numbers is not None and number not in numbers:
                    res.must(name, where, "number in the table is not in the tree: " + number)
            state = column(row, "State")
            if not BRANCH_STATES.match(state):
                res.must(name, where, 'state "%s" is not one of: open, partly found, found, not found, needs interview' % state)
            priority = "priority" in cell.lower() or focus.intersection(here)
            if planned and priority and not column(row, "Analysis and exhibit"):
                res.must(name, where, '"Analysis and exhibit" is empty for a priority branch; write "none" if facts only need checking')
        for number in leaves:
            if number not in listed:
                res.must(name, "No. " + number, "leaf is missing from the table of part 3: " + number)
    for line, row in page.table("Branch or content") or []:
        if column(row, "State").lower() == "cut" and not CUT_DATE.search(column(row, "Reason")):
            res.must(name, line_of(line), 'a row marked "cut" has no date: ' + column(row, "Branch or content"))
    return numbers


def check_notes(res, root, page, tree):
    name = "research-notes.html"
    if tree is None:
        res.skip(name, "no issue tree numbers to compare with; section numbers were not checked")
    else:
        for line, heading in page.headings:
            match = re.match(r"\s*(\d+(?:\.\d+)*(?:\s*[、,，]\s*\d+(?:\.\d+)*)*)", heading)
            for number in re.findall(r"\d+(?:\.\d+)*", match.group(1)) if match else []:
                if number not in tree:
                    res.must(name, line_of(line), "section number is not in the issue tree: " + number)
    check_quoted(res, root, name, True)


def check_quoted(res, root, name, expected):
    """Compare the quotes of one file with the stored texts; `expected` says that a file without any is reported."""
    code, data, error = call(check_quotes, ["--sources-dir", root, os.path.join(root, name)])
    if data is None:
        res.skip(name, "quotes were not checked: " + error)
    elif data["status"] == "NOT RUN":
        if expected or re.search(r"“[^”\n]{8,}”", read_text(os.path.join(root, name))):
            res.skip(name, "no quote record names a source file, so the original words were not compared")
    else:
        for f in data["findings"]:
            res.must(name, line_of(f["line"]), '%s: "%s" (%s)' % (
                QUOTE_KINDS.get(f["kind"], f["kind"]), f["quote"], f["source"] or "no path"))
    for f in data["not_checked"] if data else []:
        res.ask(name, line_of(f["line"]), 'quote was not compared, give it its own row or block with one "source:": "%s"' % f["quote"])


def tree_refs(cell, tree):
    """Tree numbers named in a basis cell. A decimal with money, a scale or a unit that is not in the tree is a fact."""
    found = []
    for match in re.finditer(r"(?<![\d.])\d{1,2}(?:\.\d{1,2})+(?![\d.])", cell):
        after = cell[match.end():]
        fact = (re.match(r"\s*(?:" + UNIT + r"|" + check_numbers.SCALE_PLAIN + r")", after)
                or re.search(check_numbers.CURRENCY + r"\s?$", cell[:match.start()]))
        if match.group(0) in tree or not fact:
            found.append(match.group(0))
    found += re.findall(r"(?i)\bbranch(?:es)?\s*(\d+)(?![\d.])", cell)
    found += re.findall(r"^\s*(\d{1,2})(?=\s*(?:$|[、，：:；;]|,(?!\d)))", cell)
    return found


def check_judgments(res, page, tree, progress):
    """Check conclusions.html; return the set of judgment numbers, or None without the table."""
    name = "conclusions.html"
    rows = page.table("Strongest counter-evidence")
    if rows is None:
        res.skip(name, 'the judgment table is not found (header "Strongest counter-evidence")')
        return None
    outline = (progress or {}).get("steps", {}).get("Outline", {}).get("state")
    if tree is None:
        res.skip(name, "no issue tree numbers to compare with; the basis column was not checked")
    seen = set()
    for line, row in rows:
        number = column(row, "No.")
        where = "No. " + number if number else line_of(line)
        if number in seen:
            res.must(name, where, "judgment number used twice: " + number)
        seen.add(number)
        if tree is not None:
            refs = tree_refs(column(row, "Basis"), tree)
            if not refs:
                res.must(name, where, "the basis column names no issue tree number")
            for ref in refs:
                if ref not in tree:
                    res.must(name, where, "number in the basis column is not in the issue tree: " + ref)
        if not column(row, "Strongest counter-evidence"):
            res.must(name, where, '"Strongest counter-evidence" is empty')
        if outline and outline != "not started" and not column(row, "User's verdict"):
            res.must(name, where, 'the outline is "%s", but "User\'s verdict" is empty' % outline)
    return seen


def check_structure(res, page, tree, judgments):
    name = "outline.html"
    rows = page.table("Numbers used")
    if rows is None:
        res.skip(name, 'the plan by section is not found (header "Numbers used")')
        return
    if tree is None:
        res.skip(name, "no issue tree numbers to compare with; issue tree numbers were not checked")
    if judgments is None:
        res.skip(name, "no judgment table to compare with; judgment numbers were not checked")
    for line, row in rows:
        cell = column(row, "Numbers used")
        for ref in re.findall(r"J\d+|(?<![\dA-Za-z.])\d+(?:\.\d+)*", cell):
            known = judgments if ref.startswith("J") else tree
            if known is not None and ref not in known:
                res.must(name, line_of(line), "number used is neither in the issue tree nor a judgment number: " + ref)


def check_guide(res, name, path):
    lines = COMMENT.sub(doc_text.blank, read_text(path)).split("\n")
    title = next((l for l in lines if l.startswith("# ")), "")
    questions = [(n, "★" in l) for n, l in enumerate(lines, 1) if re.match(r" {0,1}\d+[.、．)）]", l)]
    if re.search(r"(?i)(?<![\d.])60[\s-]*(?:min(?:ute)?s?(?![A-Za-z])|分钟)", title):
        stars = sum(1 for _, star in questions if star)
        if not 10 <= len(questions) <= 13:
            res.must(name, "whole file", "a 60-minute guide needs 10 to 13 questions; question count: %d" % len(questions))
        if not 5 <= stars <= 7:
            res.must(name, "whole file", "a 60-minute guide needs 5 to 7 questions with ★; ★ count: %d" % stars)
    plain_seen = False
    for number, star in questions:
        if star and plain_seen:
            res.must(name, line_of(number), "a ★ question comes after a question without ★")
        plain_seen = plain_seen or not star


# ---------- deliverables ----------

def relative(path, root):
    return os.path.relpath(path, root).replace(os.sep, "/")


def files_in(root, folder, extensions):
    found = []
    for base, dirs, names in os.walk(os.path.join(root, folder)):
        dirs.sort()
        found += [relative(os.path.join(base, n), root) for n in sorted(names)
                  if n.lower().endswith(extensions) and not n.startswith((".", "~$"))]
    return found


def check_deliverables(res, root, names, part):
    """Structure, quotes and numbers of the files in final/ (or sample/).
    `part`: a sample holds one section, so recorded numbers may be missing in it."""
    reports = []
    for name in names:
        path = os.path.join(root, name)
        if name.lower().endswith(".docx"):
            res.skip(name, "numbers and layout of Word files are not checked")
            continue
        reports.append(path)
        check_quoted(res, root, name, False)
        code, data, error = call(check_render, [path])
        if data is None:
            res.skip(name, "page structure was not checked: " + error)
        else:
            for f in data["findings"]:
                res.must(name, line_of(f["line"]), "%s (%s)" % (RENDER_KINDS.get(f["kind"], f["kind"]), f["detail"]))

    if reports:
        numbers = os.path.join(root, "calculations", "numbers.json")
        if os.path.isfile(numbers):
            argv = reports + ["--numbers", numbers] + (["--allow-missing"] if part else [])
        else:
            argv = reports
            res.skip("calculations/numbers.json", "file does not exist; only the table totals of the text were checked")
        code, data, error = call(check_numbers, argv)
        if data is None:
            res.must("calculations/numbers.json", "", "the number check cannot run: " + error)
        else:
            for f in data["findings"]:
                source = ", ".join(relative(p, root) for p in f["file"].split(", "))
                where = line_of(f.get("line")) or ("item %s" % f["id"] if f.get("id") else "")
                put = res.ask if f["kind"] == "table-rounding-gap" else res.must
                put(source, where, "%s: %s%s" % (NUMBER_KINDS.get(f["kind"], f["kind"]),
                                                  "[%s] " % f["id"] if f.get("id") else "", f["detail"]))


def blocks_of(text, is_html, offset=0):
    """Visible text as [(line, text)]; `offset` is the number of lines before this piece."""
    if is_html:
        parser = check_numbers.BlockParser()
        parser.feed(text)
        parser.close()
        blocks = parser.blocks
    else:
        blocks = list(enumerate(text.split("\n"), 1))
    return [(n + offset, re.sub(r"https?://[^\s)）]+", " ", t).translate(FULL_WIDTH)) for n, t in blocks]


def quantity_of(text, m):
    """Return (shown token, number text, scale factor) when a match is a quantity, else None."""
    cur, num, scale, unit = m.group("cur", "num", "scale", "unit")
    if not (cur or scale or unit):
        return None
    before = text[:m.start()]
    year = bool(re.match(r"(?:19|20)\d\d$", num)) and not (cur or scale)
    if year and unit and (unit == "年" or unit != "%" and check_numbers.YEAR_LEAD.search(before)):
        return None
    if not cur:
        if re.search(r"[A-Za-z]-?$", before) or REFERENCE_WORD.search(before):
            return None
        # a section number at the start of a heading: "2.1 Customers"
        if "." in num and not scale and unit and unit[0].isupper() and not before.strip("#*|> \t"):
            return None
    factor = check_numbers.scale_factor(scale, bool(cur))
    plain_chinese = unit and not (cur or scale) and re.match(CN_UNIT, unit)
    return num + unit if plain_chinese else m.group(0).strip(), num, factor


def unit_numbers(blocks):
    """Yield (line, shown token, number text, scale factor) for every quantity."""
    for line, text in blocks:
        matches = [(m, quantity_of(text, m)) for m in QUANTITY.finditer(text)]
        matches = [(m, found, RANGE_START.search(text[:m.start()])) for m, found in matches if found]
        # "$20" in "$20-25 million" is the start of the range, not an amount of its own
        starts = set(s.start() for _, _, s in matches if s)
        for m, found, start in matches:
            if m.start() in starts and not (m.group("scale") or m.group("unit")):
                continue
            yield (line,) + found
            if start and not re.match(r"(?:19|20)\d\d$", start.group("num")):
                tail = text[m.end("num"):m.end()]
                shown = (start.group("cur") or "") + start.group("num") + tail.rstrip()
                yield line, shown, start.group("num"), found[2]


def scaled_value(number, factor):
    return float(check_numbers.to_decimal(number) * factor)


def values_of(blocks):
    """Return (numbers written without a scale word, numbers with one already multiplied out)."""
    bare, scaled = set(), set()
    for _, text in blocks:
        for m in ANY_NUM.finditer(text):
            money = bool(re.search(check_numbers.CURRENCY + r"\s?$", text[:m.start()]))
            factor, _rest = check_numbers.scale_after(text[m.end():], money)
            (bare if factor == 1 else scaled).add(scaled_value(m.group(0), factor))
    return bare, scaled


def is_in(number, factor, values):
    bare, scaled = values
    value = scaled_value(number, factor)
    return value in bare or value in scaled or scaled_value(number, 1) in bare


def split_opening(raw, is_html):
    """Return (opening blocks, later blocks): between the first two h2 headings, else the first paragraph."""
    raw = COMMENT.sub(doc_text.blank, raw)
    if is_html:
        heads = [m.start() for m in re.finditer(r"(?i)<h2\b", raw)]
        if len(heads) >= 2:
            start, end = heads[0], heads[1]
            close = re.compile(r"(?i)</h2\s*>").search(raw, start, end)
            start = close.end() if close else start
        else:
            para = re.search(r'(?is)<p\b(?![^>]*class="state")[^>]*>.*?</p\s*>', raw)
            if not para:
                return [], []
            start, end = para.start(), para.end()
    else:
        starts = [0]
        for line in raw.split("\n"):
            starts.append(starts[-1] + len(line) + 1)
        heads = [m.start() for m in re.finditer(r"(?m)^## ", raw)]
        if len(heads) >= 2:
            start, end = starts[raw.count("\n", 0, heads[0]) + 1], heads[1]
        else:
            para = re.search(r"(?m)^(?![ \t]*(?:#|$|(?i:status|state)[:：]|---)).+(?:\n(?![ \t]*(?:#|$)).+)*", raw)
            if not para:
                return [], []
            start, end = para.start(), para.end()
    return (blocks_of(raw[start:end], is_html, raw.count("\n", 0, start)),
            blocks_of(raw[end:], is_html, raw.count("\n", 0, end)))


def evidence_values(res, root):
    """Return (numbers written in notes, judgments and numbers.json as two sets; recomputed values
    with their scale factors) or None."""
    bare, scaled, computed, sources = set(), set(), [], 0
    for name in ("research-notes.html", "conclusions.html"):
        path = os.path.join(root, name)
        if os.path.isfile(path):
            sources += 1
            found = values_of(blocks_of(read_text(path), True))
            bare |= found[0]
            scaled |= found[1]
    path = os.path.join(root, "calculations", "numbers.json")
    if os.path.isfile(path):
        try:
            data = check_numbers.load_numbers(path)
            if check_numbers.validate_numbers(data):
                raise ValueError("wrong shape")
            values, _ = check_numbers.recompute(data["numbers"], 0.0)
            factors = {}
            for item in data["numbers"]:
                factor = factors[item.get("id")] = check_numbers.parse_unit(item.get("unit"))[0]
                if item.get("value") is not None:
                    value = check_numbers.as_decimal(item["value"])
                    (bare if factor == 1 else scaled).add(float(value * factor))
                for value in (item.get("inputs") or {}).values():
                    bare.add(float(check_numbers.as_decimal(value)))
            computed = [(abs(v), factors.get(i, 1)) for i, v in values.items()]
            sources += 1
        except Exception as exc:  # a broken numbers file is already reported by check_numbers
            res.skip("calculations/numbers.json", "cannot be read, so it was not used as a basis for numbers: %s" % exc)
    return ((bare, scaled), computed) if sources else None


def is_computed(number, factor, computed):
    value = float(check_numbers.to_decimal(number))
    half = check_numbers.half_unit(check_numbers.to_decimal(number))
    return any(((factor == 1 or own == 1) and abs(value - result) <= half + 1e-9)
               or abs(value * factor - result * own) <= half * factor + 1e-9 for result, own in computed)


def check_evidence(res, root, names):
    """Numbers of final/ without a basis, and opening numbers that do not come back."""
    reports = [n for n in names if not n.lower().endswith(".docx")]
    if not reports:
        return
    evidence = evidence_values(res, root)
    if evidence is None:
        res.skip("final/", "research notes, conclusions and numbers.json do not exist, so the basis of numbers was not checked")
    for name in reports:
        is_html = name.lower().endswith((".html", ".htm"))
        raw = read_text(os.path.join(root, name))
        if evidence is not None:
            written, computed = evidence
            listed = set()
            text = raw if is_html else COMMENT.sub(doc_text.blank, raw)
            for line, token, number, factor in unit_numbers(blocks_of(text, is_html)):
                if token in listed or is_in(number, factor, written) or is_computed(number, factor, computed):
                    continue
                listed.add(token)
                res.ask(name, line_of(line), "number without a basis: " + token)
        opening, later = split_opening(raw, is_html)
        again, listed = values_of(later), set()
        for line, token, number, factor in unit_numbers(opening):
            if not is_in(number, factor, again) and token not in listed:
                listed.add(token)
                res.ask(name, line_of(line), "number in the opening does not appear again later: " + token)


def check_stale(res, name, path, page=None):
    if path.lower().endswith(".docx"):
        return
    if path.lower().endswith((".html", ".htm")):
        state = (page or Page(read_text(path))).state
        found = [state] if state else []
    else:
        lines = COMMENT.sub(doc_text.blank, read_text(path)).split("\n")
        found = [(n, l) for n, l in enumerate(lines, 1) if l.strip()][:5]
    for line, text in found:
        if re.search(r"(?i)\bneeds update\b", text):
            res.ask(name, line_of(line), 'the state at the top says "needs update"')
            return True
    return False


def check_project(root):
    res = Result()
    known = template_placeholders()
    progress = check_progress(res, root)

    pages = {}
    for name in PAGES:
        path = os.path.join(root, name)
        if not os.path.isfile(path):
            res.skip(name, "file does not exist")
            continue
        pages[name] = Page(read_text(path))
        check_placeholders(res, name, visible_lines(path), known, True)
        check_stale(res, name, path, pages[name])
    tree = check_tree(res, pages["issue-tree.html"]) if "issue-tree.html" in pages else None
    if "research-notes.html" in pages:
        check_notes(res, root, pages["research-notes.html"], tree)
    judgments = None
    if "conclusions.html" in pages:
        judgments = check_judgments(res, pages["conclusions.html"], tree, progress)
    if "outline.html" in pages:
        check_structure(res, pages["outline.html"], tree, judgments)

    interviews = files_in(root, "interviews", (".md",))
    if not interviews:
        res.skip("interviews/", "no .md file")
    for name in interviews:
        path = os.path.join(root, name)
        check_placeholders(res, name, visible_lines(path), known, False)
        check_stale(res, name, path)
        if "guide" in os.path.basename(name).lower():
            check_guide(res, name, path)

    drafts = files_in(root, "final", DELIVERABLE_EXT)
    samples = files_in(root, "sample", DELIVERABLE_EXT)
    if drafts and not os.path.isfile(os.path.join(root, "progress.md")):
        res.must("progress.md", None, "file is missing, so nothing shows that the sample was confirmed or skipped "
                                      "before the full text was written")
    elif drafts and progress and not progress_file.sample_open(progress) and \
            progress["steps"].get("Full text", {}).get("state") != "needs update":
        res.must(drafts[0], None, "there is a full text, but the sample is not confirmed or skipped; an earlier "
                                  'version that waits for rework: set the row Full text to "needs update"')
    for name in samples + drafts:
        path = os.path.join(root, name)
        try:
            if name.lower().endswith(".docx"):
                check_placeholders(res, name, doc_text.docx_paragraphs(path), known, False, "paragraph")
            else:
                check_placeholders(res, name, visible_lines(path), known, False)
        except Exception as exc:  # a damaged Word file must not stop the other checks
            res.skip(name, "cannot be read: %s" % exc)
        if not check_stale(res, name, path) and name in drafts and progress and \
                progress["steps"].get("Full text", {}).get("state") == "needs update":
            res.ask(name, None, 'the row Full text says "needs update", but the file does not say so at the top' +
                    ("; a Word file cannot be checked for it" if name.lower().endswith(".docx") else ""))
    check_deliverables(res, root, drafts or samples, not drafts)
    check_evidence(res, root, drafts or samples)
    if not drafts:
        res.skip("final/", "no full text file" + ("; sample/ was checked instead, and only the recorded numbers the "
                                                  "sample writes were compared" if samples else
                                                  ", so structure and numbers were not checked"))
    return res


def main(argv=None):
    p = argparse.ArgumentParser(prog="check_project.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", help="the project folder")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    doc_text.utf8_streams()
    args = p.parse_args(argv)
    if not os.path.isdir(args.folder):
        print("error: not a folder: " + args.folder, file=sys.stderr)
        return 2
    res = check_project(os.path.abspath(args.folder))
    if args.json:
        print(json.dumps({"script": "check_project", "passed": not res.must_fix, "must_fix": res.must_fix,
                          "judge": res.judge, "not_checked": res.not_checked}, ensure_ascii=False, indent=2))
    else:
        for title, items in (("must fix", res.must_fix), ("please judge", res.judge), ("not checked", res.not_checked)):
            print("%s (%d)" % (title, len(items)))
            for f in items:
                where = " [%s]" % f["location"] if f["location"] else ""
                print("- %s%s: %s" % (f["file"], where, f["problem"]))
    return 1 if res.must_fix else 0


if __name__ == "__main__":
    sys.exit(main())
