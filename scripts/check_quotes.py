#!/usr/bin/env python3
"""Check that recorded quotes appear verbatim in the stored source text they name.

Python 3 standard library only. Exit code 0: at least one quote was checked and every
quote was found. 1: findings, or NOT RUN (no quote record in the files). 2: usage error.

Convention (one record per line; a table row or a bullet or a blockquote line; an HTML row,
list item or paragraph may run over several lines):
  - a quote is written between quotation marks: "..."  “...”  「...」  『...』
  - the stored text it comes from is named after `source:`
    (also with a full-width colon), as a path relative to --sources-dir (or to the file
    that holds the record), or as a markdown link; a `#location` suffix is ignored.
    In a table, a column headed source holds that path instead
    (an explicit label inside the row wins over the column)
  - an optional `quote:` marker says that the line is a quote record
    even when no source is named (that is then reported as `no-source`)
  Lines with quoted words but no source and no marker (scare quotes) are ignored.
  Example:  - quote: "grew by 12 percent" | source: sources/report-2023.md#p3

A run that finds no quote record at all prints NOT RUN and exits 1, because
nothing was compared (--allow-empty turns that into exit 0, still printing NOT RUN).
A path that does not resolve under --sources-dir, the holder's folder or as an
absolute path is `source-missing`; no other file is searched.

Matching: verbatim, case-sensitive, after whitespace is collapsed to one space.
Listed as not checked, without a change of the exit code: the quotes of a line, row or block that
names two or more different sources (give each quote its own row or block), quoted words next to a
source they cannot be tied to, and quoted words of the column "Original words" without a source.
A quote may hold an ellipsis (… or ... or [...]): each part must be found, in order.
A stored .html file is also tried after its tags are removed.
"""
import argparse
import html
import json
import os
import re
import sys
from html.parser import HTMLParser

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import doc_text

SOURCE_RE = re.compile(r"(?:source)\s*[:：]\s*", re.IGNORECASE)
QUOTE_MARK_RE = re.compile(r"(?:quote)\s*[:：]", re.IGNORECASE)
QUOTED_RE = re.compile(r'"([^"]+)"|“([^”]+)”|「([^」]+)」|『([^』]+)』')
ELLIPSIS_RE = re.compile(r"\[\s*(?:…|\.\.\.)\s*\]|…|\.\.\.")
DELIMS = "|`]);；，\n\"“「『"
SOURCE_HEADERS = {"source", "sources", "source text", "source file", "source path"}
QUOTE_HEADER = "original words"
SEPARATOR_CELL_RE = re.compile(r"^:?-{2,}:?$")


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)]


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def parse_source(line):
    """Return (source_name or None, line with the source part removed)."""
    m = SOURCE_RE.search(line)
    if not m:
        return None, line
    value, consumed = parse_value(line[m.end():])
    return value, line[:m.start()] + " " + line[m.end():][consumed:]


def parse_value(rest):
    """Return (path or None, characters consumed) for the text after a source label."""
    link = re.match(r"\[[^\]]*\]\(([^)]+)\)", rest)
    if link:
        value, consumed = link.group(1), link.end()
    else:
        rest2 = rest.lstrip("`")
        skipped = len(rest) - len(rest2)
        end = 0
        while end < len(rest2) and rest2[end] not in DELIMS:
            end += 1
        value, consumed = rest2[:end], skipped + end
    value = value.split("#")[0].strip().strip("`")
    return (value or None), consumed


class HtmlBlocks(HTMLParser):
    """Collect the text of an HTML page by element: rows as (line, header cells, cells), other blocks as (line, text).

    Text belongs to the innermost block, so a list item keeps its own words apart from a list inside it.
    Line breaks inside a block are kept as newlines, inside a table cell as spaces.
    """
    BLOCKS = set("address article aside blockquote body caption dd details div dl dt figcaption figure footer "
                 "h1 h2 h3 h4 h5 h6 header li main nav ol p pre section summary table td th tr ul".split())
    INLINE = set("a b strong em i u s q cite span mark code small sup sub abbr time font wbr".split())
    CLOSES = {"li": ("li",), "p": ("p",), "td": ("td", "th"), "th": ("td", "th"), "tr": ("tr",),
              "dt": ("dt", "dd"), "dd": ("dt", "dd")}  # an open element that a new one of this kind ends
    HOLDERS = {"li": ("ul", "ol"), "td": ("tr",), "th": ("tr",), "tr": ("table",), "dt": ("dl",), "dd": ("dl",)}

    WHOLE = ("blockquote", "figure", "li", "dd")  # read together with the paragraphs inside them

    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.found, self.columns, self.hidden = [], [None], 0  # rows may stand outside a table
        self.stack = [self.frame("")]

    def frame(self, tag):
        return {"tag": tag, "line": self.getpos()[0] if tag else 1, "text": [], "heads": [], "cells": []}

    def pop(self):
        frame = self.stack.pop()
        tag, text = frame["tag"], "".join(frame["text"])
        row = next((f for f in reversed(self.stack) if f["tag"] == "tr"), None)
        if tag in ("td", "th") and row:
            row["cells" if tag == "td" else "heads"].append(norm(text))
        elif tag == "tr":
            if frame["heads"]:
                names = [h.lower() for h in frame["heads"]]
                self.columns[-1] = names.index(QUOTE_HEADER) if QUOTE_HEADER in names else None
            if frame["cells"]:
                self.found.append((frame["line"], frame["cells"], self.columns[-1]))
        elif text.strip():
            cell = next((f for f in reversed(self.stack) if f["tag"] in ("td", "th", "table")), None)
            outer = next((f for f in reversed(self.stack) if f["tag"] in self.WHOLE + ("ul", "ol", "dl", "table")), None)
            if cell and cell["tag"] != "table":  # a paragraph or list inside a cell is part of the cell
                cell["text"].append(" " + text + " ")
            elif outer and outer["tag"] in self.WHOLE and tag not in ("li", "dd"):
                outer["text"].append("\n" + text + "\n")  # a quotation and its footer, a figure and its caption
            else:
                self.found.append((frame["line"], text, None))
        if tag == "table":
            self.columns.pop()

    def close_until(self, tags, holders=()):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i]["tag"] in tags:
                while len(self.stack) > i:
                    self.pop()
                return
            if self.stack[i]["tag"] in holders:
                return

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
        elif tag == "br":
            self.stack[-1]["text"].append("\n")
        elif tag in self.BLOCKS:
            self.close_until(self.CLOSES.get(tag, ()), self.HOLDERS.get(tag, ("td", "th", "li", "div", "blockquote")))
            self.stack.append(self.frame(tag))
            if tag == "table":
                self.columns.append(None)
        elif tag not in self.INLINE:
            self.stack[-1]["text"].append(" ")

    def handle_startendtag(self, tag, attrs):
        if tag not in ("script", "style"):
            self.handle_starttag(tag, attrs)
            if tag in self.BLOCKS:
                self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = max(0, self.hidden - 1)
        elif tag in self.BLOCKS:
            self.close_until((tag,), () if tag == "table" else ("table",))

    def handle_data(self, data):
        if not self.hidden:
            self.stack[-1]["text"].append(data.replace("\xa0", " "))

    def finish(self, text):
        self.feed(text)
        self.close()
        while self.stack:
            self.pop()
        return sorted(self.found, key=lambda item: item[0])


def quotes_in(text):
    return [next(g for g in m.groups() if g is not None) for m in QUOTED_RE.finditer(text)]


def several_sources(text):
    """True when a block names two or more different sources, so that no quote can be tied to one of them."""
    return len({parse_value(text[m.end():])[0] for m in SOURCE_RE.finditer(text)}) > 1


def item(number, quotes, source, line, named=False):
    """Return (line, quotes, source, marker, text, must be tied); several sources leave the quotes without one."""
    if quotes and several_sources(line):
        return number, quotes, None, False, line, True
    return number, quotes, source, bool(QUOTE_MARK_RE.search(line)), line, named


def html_items(text):
    """Yield one item for every table row and every other block.

    In a row that has the column "Original words", only that cell is read for quotes.
    """
    for number, content, column in HtmlBlocks().finish(text):
        if isinstance(content, list):
            line = " | ".join(content)
            source, rest = parse_source(line)
            quotes, named = quotes_in(rest), False
            if column is not None and column < len(content):
                cell = content[column]
                whole = len(cell) > 2 and cell[0] + cell[-1] in ('""', "“”", "「」", "『』") and cell[0] not in cell[1:]
                named = True
                quotes = [cell[1:-1]] if whole else quotes_in(cell)
        else:
            line, named = content, False
            source, rest = parse_source(line)
            quotes = quotes_in(rest)
        yield item(number, quotes, source, line, named)


def find_records(text, is_html=False):
    """Yield (line_number, [quotes], source or None, has_marker, raw_line)."""
    for number, quotes, source, marker, line, _ in (html_items if is_html else text_items)(text):
        if quotes and (source or marker):
            yield number, quotes, source, marker, line


def loose_quotes(text, is_html=False):
    """Return (line, quote) for quoted words that no single source is tied to, though one is expected."""
    items = [i for i in (html_items if is_html else text_items)(text) if i[4].strip(" |\n")]
    found = []
    lonely = [bool(source) and not quotes for _, quotes, source, _, _, _ in items]
    for i, (number, quotes, source, marker, _, named) in enumerate(items):
        if quotes and not source and not marker and (named or any(lonely[max(0, i - 1):i + 2])):
            found += [(number, quote) for quote in quotes]
    return found


def text_items(text):
    """Yield the same as html_items for every line of a Markdown or plain text that is not empty."""
    in_fence = False
    prev_cells, source_cols = None, None
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            prev_cells, source_cols = None, None
            continue
        if in_fence or not line.strip(" \t>"):
            continue
        source, rest = parse_source(line)
        if line.strip().startswith("|"):
            cells = split_row(line)
            if cells and all(SEPARATOR_CELL_RE.match(c) for c in cells if c) and prev_cells:
                source_cols = [i for i, c in enumerate(prev_cells)
                               if c.strip("*` ").lower() in SOURCE_HEADERS]
                prev_cells = None
                continue
            if source is None and source_cols:
                for i in source_cols:
                    if i < len(cells) and cells[i]:
                        value, _ = parse_value(cells[i])
                        if value:
                            source = value
                            rest = " | ".join(c for j, c in enumerate(cells) if j != i)
                            break
            prev_cells = cells
        else:
            prev_cells, source_cols = None, None
        yield item(number, quotes_in(rest), source, line)


def strip_html(text):
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    text = re.sub(r"(?i)</?(?:a|b|strong|em|i|u|span|mark|code|small|sup|sub)\b[^>]*>", "", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return html.unescape(text).replace("\xa0", " ")


class SourceStore(object):
    def __init__(self, sources_dir):
        self.sources_dir = sources_dir
        self.cache = {}

    def resolve(self, name, holder_dir):
        candidates = []
        if os.path.isabs(name):
            candidates.append(name)
        if self.sources_dir:
            candidates.append(os.path.join(self.sources_dir, name))
        candidates.append(os.path.join(holder_dir, name))
        if "\\" in name:  # a path written on Windows
            candidates += [c.replace("\\", "/") for c in candidates]
        for cand in candidates:
            if os.path.isfile(cand):
                return cand
        return None

    def texts(self, path):
        if path not in self.cache:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                raw = fh.read()
            variants = [norm(raw)]
            if path.lower().endswith((".html", ".htm")):
                variants.append(norm(strip_html(raw)))
            self.cache[path] = variants
        return self.cache[path]


def quote_in(quote, variants):
    parts = [norm(p) for p in ELLIPSIS_RE.split(quote)]
    parts = [p for p in parts if p]
    if not parts:
        return True
    for text in variants:
        pos = 0
        for part in parts:
            idx = text.find(part, pos)
            if idx < 0:
                break
            pos = idx + len(part)
        else:
            return True
    return False


def check_file(path, store):
    findings = []
    checked = 0
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    holder = os.path.dirname(os.path.abspath(path))
    for number, quotes, source, marker, line in find_records(text, path.lower().endswith((".html", ".htm"))):
        if source is None:
            findings.append({"file": path, "line": number, "kind": "no-source", "quote": quotes[0],
                             "source": None, "detail": "quote record names no stored source text"})
            continue
        found = store.resolve(source, holder)
        if found is None:
            findings.append({"file": path, "line": number, "kind": "source-missing", "quote": quotes[0],
                             "source": source, "detail": "stored source text not found"})
            continue
        variants = store.texts(found)
        for quote in quotes:
            checked += 1
            if not quote_in(quote, variants):
                findings.append({"file": path, "line": number, "kind": "quote-not-found", "quote": quote,
                                 "source": source, "detail": "not found verbatim in " + found})
    loose = [{"file": path, "line": number, "quote": quote}
             for number, quote in loose_quotes(text, path.lower().endswith((".html", ".htm")))]
    return findings, checked, loose


def build_parser():
    p = argparse.ArgumentParser(
        prog="check_quotes.py",
        description=__doc__.split("\n\n")[0],
        epilog="\n".join(__doc__.split("\n")[3:]),
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+", help="source ledger(s) or report(s) that hold quote records")
    p.add_argument("--sources-dir", help="folder of stored source texts (the sources/ folder)")
    p.add_argument("--allow-empty", action="store_true",
                   help="exit 0 although no quote record was found (NOT RUN is still printed)")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    return p


def main(argv=None):
    doc_text.utf8_streams()
    args = build_parser().parse_args(argv)
    for path in args.files:
        if not os.path.isfile(path):
            print("error: not a file: " + path, file=sys.stderr)
            return 2
    store = SourceStore(args.sources_dir)
    findings, checked, loose = [], 0, []
    for path in args.files:
        f, c, l = check_file(path, store)
        loose.extend(l)
        findings.extend(f)
        checked += c
    not_run = checked == 0 and not findings
    status = "FAIL" if findings else ("NOT RUN" if not_run else "PASS")
    result = {"script": "check_quotes", "passed": status == "PASS", "status": status,
              "quotes_checked": checked, "findings": findings, "not_checked": loose}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for f in findings:
            print("%s:%d: %s: %s [%s]" % (f["file"], f["line"], f["kind"], f["quote"], f["detail"]))
        print("%d quote(s) checked, %d finding(s): %s" % (checked, len(findings), status))
        for f in loose:
            print("%s:%d: not checked, no source tied to it: %s" % (f["file"], f["line"], f["quote"]))
        if not_run:
            print("note: no quote records found, nothing was compared; see --help for the convention")
    if findings:
        return 1
    return 0 if (not not_run or args.allow_empty) else 1


if __name__ == "__main__":
    sys.exit(main())
