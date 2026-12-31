#!/usr/bin/env python3
"""Check the source of an HTML or Markdown report for structural defects.

Python 3 standard library only. Exit code 0: no findings. 1: findings. 2: usage error.
The output always lists the checks that were not run.

Checks run
  - internal anchors: every #fragment link resolves, ids (HTML) or heading anchors
    (Markdown, GitHub-style slugs) are unique
  - relative links and images: the target file exists; a #fragment into another local
    .html or .md file exists there
  - external http(s) links: only with --external (HEAD, then GET); otherwise listed as not run
  - tables: every row has the same width (colspan and rowspan counted in HTML; header,
    separator and rows agree in Markdown); table tags are balanced in HTML
  - images: every img (HTML) or ![](...) (Markdown) has an alt attribute; an empty alt is
    accepted as decorative and counted in a note; every inline svg has a title, aria-label
    or aria-labelledby (or is aria-hidden)
  - source lines: only when --source-marker is given. Every figure and table (and every
    non-decorative image outside them) must carry the marker text inside it or in the next
    block of text below it (HTML) or the next non-blank line below it (Markdown).

Not decided by this tool: how the page looks when rendered (layout, overflow, print,
themes, contrast), whether alt text is meaningful, whether a source line points to a
specific page. Open the rendered page and look at those.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import doc_text

SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
BLOCK_TAGS = {"p", "li", "tr", "br", "div", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6",
              "table", "caption", "figure", "figcaption", "ul", "ol", "tbody", "thead", "tfoot",
              "header", "footer", "nav", "main", "aside", "details", "summary", "blockquote", "pre"}
VOID_SKIP = {"script", "style"}


def finding(kind, line, detail):
    return {"kind": kind, "line": line, "detail": detail}


def is_local_ref(ref):
    ref = ref.strip()
    if not ref or ref.startswith("//") or SCHEME_RE.match(ref) or "{{" in ref or ref.startswith("{"):
        return False
    return True


def is_external(ref):
    return bool(re.match(r"^https?://", ref.strip(), re.IGNORECASE))


# ---------- HTML ----------

class HtmlScan(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.ids = []                # (id, line)
        self.refs = []               # (url, line, tag)
        self.images = []             # (line, alt or None, inside)
        self.svgs = []               # (line, named)
        self.tables = []             # {line, rows:[[(colspan,rowspan)]], closed}
        self.problems = []           # findings found while parsing
        self.blocks = []             # text blocks
        self.units = []              # {line, what, start, end, decorative}
        self._buf = []
        self._skip = 0
        self._table_stack = []
        self._fig_stack = []
        self._svg_stack = []
        self._table_unit = []
        self._svg_unit_stack = []

    # block bookkeeping for source lines
    def _flush(self):
        text = "".join(self._buf).strip()
        if text:
            self.blocks.append(re.sub(r"\s+", " ", text))
        self._buf = []

    def _unit_start(self, what, line):
        unit = {"line": line, "what": what, "start": len(self.blocks) + (1 if "".join(self._buf).strip() else 0),
                "end": None, "decorative": False}
        self.units.append(unit)
        return unit

    def _unit_end(self, unit):
        self._flush()
        unit["end"] = len(self.blocks)

    def handle_starttag(self, tag, attrs):
        a = dict((k, v if v is not None else "") for k, v in attrs)
        line = self.getpos()[0]
        if tag in VOID_SKIP:
            self._skip += 1
        if "id" in a:
            self.ids.append((a["id"], line))
        if tag == "a" and "name" in a:
            self.ids.append((a["name"], line))
        for attr in ("href", "src"):
            if attr in a and tag in ("a", "img", "link", "script", "source", "audio", "video", "iframe", "area"):
                self.refs.append((a[attr], line, tag))
        if tag in BLOCK_TAGS:
            self._flush()
        if tag == "figure":
            unit = self._unit_start("figure", line)
            self._fig_stack.append(unit)
        elif tag == "table":
            self.tables.append({"line": line, "rows": [], "open_row": None, "closed": False, "carry": None})
            self._table_stack.append(self.tables[-1])
            if not self._fig_stack and not self._table_unit:
                self._table_unit.append(self._unit_start("table", line))
            else:
                self._table_unit.append(None)
        elif tag == "tr" and self._table_stack:
            t = self._table_stack[-1]
            t["open_row"] = []
            t["rows"].append((t["open_row"], line))
        elif tag in ("td", "th") and self._table_stack and self._table_stack[-1]["open_row"] is not None:
            def span(name):
                try:
                    return max(1, int(a.get(name, "1") or "1"))
                except ValueError:
                    return 1
            self._table_stack[-1]["open_row"].append((span("colspan"), span("rowspan")))
        elif tag == "img":
            inside = bool(self._fig_stack or self._table_stack)
            self.images.append((line, a.get("alt"), inside))
            if not inside and a.get("alt") != "":
                unit = self._unit_start("image", line)
                self._unit_end(unit)
        elif tag == "svg":
            named = ("aria-label" in a or "aria-labelledby" in a or a.get("aria-hidden") == "true"
                     or a.get("role") in ("presentation", "none"))
            entry = {"line": line, "named": named}
            self.svgs.append(entry)
            self._svg_stack.append(entry)
            standalone = not self._fig_stack and not self._table_stack and a.get("aria-hidden") != "true"
            self._svg_unit_stack.append(self._unit_start("svg", line) if standalone else None)
        elif tag == "title" and self._svg_stack:
            self._svg_stack[-1]["named"] = True

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag in ("svg",):
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        line = self.getpos()[0]
        if tag in VOID_SKIP and self._skip:
            self._skip -= 1
        if tag in ("td", "th"):
            self._buf.append(" ")
        if tag in BLOCK_TAGS:
            self._flush()
        if tag == "figure":
            if self._fig_stack:
                self._unit_end(self._fig_stack.pop())
            else:
                self.problems.append(finding("table-malformed", line, "stray </figure>"))
        elif tag == "table":
            if self._table_stack:
                t = self._table_stack.pop()
                t["closed"] = True
                unit = self._table_unit.pop()
                if unit is not None:
                    self._unit_end(unit)
            else:
                self.problems.append(finding("table-malformed", line, "stray </table>"))
        elif tag == "svg" and self._svg_stack:
            self._svg_stack.pop()
            unit = self._svg_unit_stack.pop()
            if unit is not None:
                self._unit_end(unit)

    def handle_data(self, data):
        if not self._skip:
            self._buf.append(data)

    def finish(self):
        HTMLParser.close(self)
        self._flush()
        for u in self.units:
            if u["end"] is None:
                u["end"] = len(self.blocks)
        for t in self.tables:
            if not t["closed"]:
                self.problems.append(finding("table-malformed", t["line"], "table is never closed"))


def table_widths(rows):
    """rows: [(cells[(colspan,rowspan)], line)]; return list of (width, line)."""
    carry = {}
    widths = []
    for cells, line in rows:
        active = sorted(c for c, r in carry.items() if r > 0)
        col = 0
        new = {}
        for colspan, rowspan in cells:
            while carry.get(col, 0) > 0 or col in new:
                col += 1
            for c in range(col, col + colspan):
                if rowspan > 1:
                    new[c] = rowspan - 1
            col += colspan
        extra = max(active) + 1 if active else 0
        width = max(col, extra)
        for c in active:
            carry[c] -= 1
        for c, r in new.items():
            carry[c] = r
        widths.append((width, line))
    return widths


def parse_ids_of(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return None
    if path.lower().endswith((".html", ".htm")):
        scan = HtmlScan()
        scan.feed(text)
        scan.finish()
        return set(i for i, _ in scan.ids)
    if path.lower().endswith((".md", ".markdown")):
        return set(markdown_anchors(text)[0]) | set(re.findall(r'\b(?:id|name)="([^"]+)"', text))
    return None


class LocalChecker(object):
    def __init__(self, base_dir):
        self.base = base_dir
        self.id_cache = {}

    def check(self, ref, line, own_ids, findings, externals, kind_label="link"):
        ref = ref.strip()
        if ref.startswith("<") and ref.endswith(">"):
            ref = ref[1:-1]
        if is_external(ref):
            externals.append((ref, line))
            return
        if ref.startswith("#"):
            frag = urllib.parse.unquote(ref[1:])
            if frag in ("", "top"):
                return
            if frag not in own_ids and frag.lower() not in set(i.lower() for i in own_ids):
                findings.append(finding("anchor-missing", line, "no id or heading for #" + frag))
            return
        if not is_local_ref(ref):
            return
        path, _, frag = ref.partition("#")
        path = path.split("?")[0]
        if not path:
            return
        if path.startswith("/"):
            return
        target = os.path.normpath(os.path.join(self.base, urllib.parse.unquote(path)))
        if not os.path.exists(target):
            findings.append(finding("link-missing", line, "%s target does not exist: %s" % (kind_label, ref)))
            return
        if frag and os.path.isfile(target):
            if target not in self.id_cache:
                self.id_cache[target] = parse_ids_of(target)
            ids = self.id_cache[target]
            frag = urllib.parse.unquote(frag)
            if ids is not None and frag not in ids and frag.lower() not in set(i.lower() for i in ids):
                findings.append(finding("anchor-missing", line, "#%s not found in %s" % (frag, path)))


def has_marker(text, markers):
    low = text.lower()
    return any(m.lower() in low for m in markers)


def check_html(text, base_dir, markers):
    scan = HtmlScan()
    scan.feed(text)
    scan.finish()
    findings = list(scan.problems)
    notes = []
    seen = {}
    for i, line in scan.ids:
        seen.setdefault(i, []).append(line)
    for i, lines in sorted(seen.items(), key=lambda kv: kv[1][0]):
        if len(lines) > 1:
            findings.append(finding("duplicate-id", lines[1], 'id "%s" used %d times (lines %s)' % (
                i, len(lines), ", ".join(str(x) for x in lines))))
    checker = LocalChecker(base_dir)
    externals = []
    own_ids = set(seen)
    for ref, line, tag in scan.refs:
        checker.check(ref, line, own_ids, findings, externals, "image" if tag == "img" else "link")
    decorative = 0
    for line, alt, _inside in scan.images:
        if alt is None:
            findings.append(finding("alt-missing", line, "img has no alt attribute"))
        elif alt.strip() == "":
            decorative += 1
    for s in scan.svgs:
        if not s["named"]:
            findings.append(finding("alt-missing", s["line"], "svg has no title, aria-label or aria-labelledby"))
    if decorative:
        notes.append("%d image(s) with empty alt were accepted as decorative; the tool cannot tell if they are" % decorative)
    for t in scan.tables:
        widths = table_widths(t["rows"])
        if widths and len(set(w for w, _ in widths)) > 1:
            first = widths[0][0]
            bad = [(w, ln) for w, ln in widths if w != first]
            findings.append(finding("table-malformed", bad[0][1], "rows differ in width (first row %d, row at line %d has %d)" % (
                first, bad[0][1], bad[0][0])))
    units = 0
    if markers:
        for u in scan.units:
            units += 1
            span = scan.blocks[u["start"]:u["end"]]
            nxt = scan.blocks[u["end"]:u["end"] + 1]
            if not has_marker(" ".join(span + nxt), markers):
                findings.append(finding("source-line-missing", u["line"], "%s has no source line (marker: %s)" % (
                    u["what"], " / ".join(markers))))
    stats = {"anchors": len(seen), "links": len(scan.refs), "tables": len(scan.tables),
             "images": len(scan.images) + len(scan.svgs), "source_units": units}
    return findings, notes, externals, stats


# ---------- Markdown ----------

def slugify(heading):
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"[`*~]", "", t)
    t = t.strip().lower()
    t = re.sub(r"[^\w\- ]", "", t, flags=re.UNICODE)
    return t.replace(" ", "-")


def md_lines(text):
    """Return [(number, line, in_code)] with fenced code marked."""
    out = []
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        m = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence is None and m:
            fence = m.group(1)[0]
            out.append((number, line, True))
            continue
        if fence is not None:
            out.append((number, line, True))
            if m and m.group(1)[0] == fence:
                fence = None
            continue
        out.append((number, line, False))
    return out


def markdown_anchors(text):
    """Return (set of anchors, list of findings for duplicate headings)."""
    anchors = set()
    findings = []
    counts = {}
    for number, line, code in md_lines(text):
        if code:
            continue
        m = re.match(r"^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
        if not m:
            continue
        title = m.group(1)
        custom = re.search(r"\{#([^}\s]+)\}\s*$", title)
        slug = custom.group(1) if custom else slugify(title)
        if slug in counts:
            findings.append(finding("duplicate-id", number, 'heading anchor "#%s" repeats (first at line %d)' % (
                slug, counts[slug])))
            n = 1
            while "%s-%d" % (slug, n) in anchors:
                n += 1
            anchors.add("%s-%d" % (slug, n))
        else:
            counts[slug] = number
            anchors.add(slug)
    return anchors, findings


def blank_code_spans(line):
    return re.sub(r"(`+)(.+?)\1", lambda m: " " * len(m.group(0)), line)


def split_row(line):
    s = line.strip()
    cells, cur, in_code, i = [], "", False, 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            cur += s[i:i + 2]
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
        if ch == "|" and not in_code:
            cells.append(cur)
            cur = ""
        else:
            cur += ch
        i += 1
    cells.append(cur)
    if s.startswith("|"):
        cells = cells[1:]
    if s.endswith("|") and not s.endswith("\\|") and cells:
        cells = cells[:-1]
    return cells


SEP_RE = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")


def check_markdown(text, base_dir, markers):
    findings, notes = [], []
    anchors, dup = markdown_anchors(text)
    findings.extend(dup)
    lines = md_lines(text)
    html_ids = set(re.findall(r'\b(?:id|name)="([^"]+)"', "\n".join(l for _, l, c in lines if not c)))
    own = anchors | html_ids
    checker = LocalChecker(base_dir)
    externals = []
    decorative = 0
    n_links = n_images = 0
    table_spans = []
    # tables
    i = 0
    tables = 0
    while i < len(lines):
        number, line, code = lines[i]
        if not code and "|" in line and i + 1 < len(lines) and not lines[i + 1][2] \
                and "|" in lines[i + 1][1] and SEP_RE.match(lines[i + 1][1]) and "-" in lines[i + 1][1]:
            tables += 1
            width = len(split_row(line))
            sep_w = len(split_row(lines[i + 1][1]))
            if sep_w != width:
                findings.append(finding("table-malformed", number, "header has %d cells, separator row has %d" % (width, sep_w)))
            j = i + 2
            while j < len(lines) and not lines[j][2] and lines[j][1].strip() and "|" in lines[j][1]:
                w = len(split_row(lines[j][1]))
                if w != width:
                    findings.append(finding("table-malformed", lines[j][0], "row has %d cells, header has %d" % (w, width)))
                j += 1
            table_spans.append((i, j - 1))
            i = j
            continue
        i += 1
    in_table = set()
    for a, b in table_spans:
        in_table.update(range(a, b + 1))
    units = []
    for idx, (number, line, code) in enumerate(lines):
        if code:
            continue
        work = blank_code_spans(line)
        for m in re.finditer(r"!\[([^\]]*)\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)", work):
            n_images += 1
            alt, src = m.group(1), m.group(2)
            if alt.strip() == "":
                decorative += 1
            checker.check(src, number, own, findings, externals, "image")
            if alt.strip() and idx not in in_table:
                units.append(("image", number, idx, m.group(0)))
        no_img = re.sub(r"!\[([^\]]*)\]\(\s*(<[^>]*>|[^)\s]+)[^)]*\)", " ", work)
        for m in re.finditer(r"\[[^\]]*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)", no_img):
            n_links += 1
            checker.check(m.group(1), number, own, findings, externals)
        m = re.match(r"^\s{0,3}\[[^\]]+\]:\s*(\S+)", work)
        if m:
            n_links += 1
            checker.check(m.group(1), number, own, findings, externals)
        for m in re.finditer(r"<(https?://[^>\s]+)>", work):
            externals.append((m.group(1), number))
        for m in re.finditer(r'<a\s[^>]*href="([^"]+)"', work):
            n_links += 1
            checker.check(m.group(1), number, own, findings, externals)
    if decorative:
        notes.append("%d image(s) with empty alt were accepted as decorative; the tool cannot tell if they are" % decorative)
    units_checked = 0
    if markers:
        for a, b in table_spans:
            units.append(("table", lines[a][0], b, None))
        for what, number, idx, raw in units:
            units_checked += 1
            ok = False
            if what == "image":
                rest = lines[idx][1].replace(raw, " ")
                ok = has_marker(rest, markers)
            k = idx + 1
            while not ok and k < len(lines) and not lines[k][1].strip():
                k += 1
            if not ok and k < len(lines):
                ok = has_marker(lines[k][1], markers)
            if not ok:
                findings.append(finding("source-line-missing", number, "%s has no source line below it (marker: %s)" % (
                    what, " / ".join(markers))))
    stats = {"anchors": len(anchors), "links": n_links, "tables": tables, "images": n_images,
             "source_units": units_checked}
    return findings, notes, externals, stats


# ---------- external links ----------

def fetch_status(url, timeout):
    headers = {"User-Agent": "check_render/1.0"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (400, 403, 405, 501):
                continue
            return exc.code
    return 0


def check_external(externals, timeout):
    findings = []
    seen = {}
    for url, line in externals:
        if url in seen:
            continue
        try:
            status = fetch_status(url, timeout)
        except Exception as exc:  # network errors of any kind are findings
            findings.append(finding("external-link-bad", line, "%s: %s" % (url, exc)))
            seen[url] = None
            continue
        seen[url] = status
        if status >= 400 or status == 0:
            findings.append(finding("external-link-bad", line, "%s: HTTP status %s" % (url, status)))
    return findings, len(seen)


def build_parser():
    doc = __doc__.split("\n")
    p = argparse.ArgumentParser(prog="check_render.py", description=doc[0], epilog="\n".join(doc[2:]),
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("report", help="the report file (.html, .htm, .md or .markdown)")
    p.add_argument("--external", action="store_true", help="also request external http(s) links")
    p.add_argument("--timeout", type=float, default=10.0, help="seconds per external request (default 10)")
    p.add_argument("--source-marker", action="append", default=[], metavar="TEXT",
                   help="text that marks a source line, e.g. 'Source:'; repeat for several")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    return p


def main(argv=None):
    doc_text.utf8_streams()
    args = build_parser().parse_args(argv)
    path = args.report
    if not os.path.isfile(path):
        print("error: not a file: " + path, file=sys.stderr)
        return 2
    low = path.lower()
    if low.endswith((".html", ".htm")):
        kind = "html"
    elif low.endswith((".md", ".markdown")):
        kind = "markdown"
    else:
        print("error: only .html, .htm, .md and .markdown files are checked", file=sys.stderr)
        return 2
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    base = os.path.dirname(os.path.abspath(path))
    if kind == "html":
        findings, notes, externals, stats = check_html(text, base, args.source_marker)
    else:
        findings, notes, externals, stats = check_markdown(text, base, args.source_marker)
    not_run = ["how the page looks when rendered in a browser (layout, wide tables, print, themes, contrast)",
               "whether alt text and source wording are meaningful (only their presence is checked)"]
    if args.external:
        ext, n = check_external(externals, args.timeout)
        findings.extend(ext)
        notes.append("%d external link(s) requested" % n)
    else:
        not_run.append("external links (%d found; use --external to request them)" % len(set(u for u, _ in externals)))
    if not args.source_marker:
        not_run.append("source lines under figures and tables (no --source-marker given)")
    if kind == "markdown":
        not_run.append("anchors follow GitHub-style heading slugs; other renderers may differ")
        not_run.append("HTML fragments inside the Markdown (only their id attributes and <a href> are read)")
    findings.sort(key=lambda f: f["line"] or 0)
    result = {"script": "check_render", "file": path, "type": kind, "passed": not findings,
              "stats": stats, "findings": findings, "notes": notes, "not_run": not_run}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for f in findings:
            print("%s:%s: %s: %s" % (path, f["line"], f["kind"], f["detail"]))
        for n in notes:
            print("note: " + n)
        print("Not run:")
        for n in not_run:
            print("  - " + n)
        print("%d finding(s): %s" % (len(findings), "PASS" if not findings else "FAIL"))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
