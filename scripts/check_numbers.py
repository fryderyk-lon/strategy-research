#!/usr/bin/env python3
"""Recompute key numbers from their inputs and compare them with a report.

Python 3 standard library only. Exit code 0: nothing found. 1: findings. 2: usage
error or a numbers file that cannot be read or has the wrong shape.

What it does
  1. --numbers FILE (JSON or CSV): recomputes every number that has a `formula`
     from its `inputs` and compares it with the claimed `value`; checks explicit
     `sums` (total = parts).
  2. For each report (Markdown or HTML): finds the number written after each of an
     item's `labels` (or captured by its `patterns`) and compares it with the
     item's value (the recomputed result when the item has a formula but no
     `value`), so the same number is identical in summary, body and tables.
     An item with labels or patterns that matches nothing in any report is a
     finding (`label-not-found`), because then nothing was compared;
     --allow-missing turns that into a note and the result line says NOT CHECKED.
  3. In every Markdown or HTML table of the report: a row or column called
     Total / Sum / Grand total / Subtotal (or their Chinese words) must equal the sum
     of the numbers it totals.

English scale words are understood: "$1.2 billion", "$1,200 million" and 1.2bn are the
same number for an item whose unit is "USD billion". A lowercase m means million only
beside a currency. Labels are matched without regard to case.

JSON input: {"numbers": [item, ...], "sums": [sum, ...]}
  item: {"id": "size", "value": 120.0, "unit": "USD million", "formula": "users*arpu",
         "inputs": {"users": 1000, "arpu": 0.12}, "labels": ["market size"],
         "patterns": ["regex with one group that captures the number"],
         "tolerance": 0.05}
        A formula may use + - * / ** // %, parentheses, sum() min() max() abs()
        round(), the item's inputs and the ids of other items.
        `unit`: numbers are compared in the unit given; another known unit after the
        number in the report is a finding.
  sum:  {"total": "id", "parts": ["id", ...], "tolerance": 0}
CSV input: columns id,value,unit,formula,inputs,labels,tolerance; inputs as
  a=1;b=2 and labels separated by |.

Tolerance: a value written with d decimals may differ from the recomputed number by
half a unit of its last digit. --tolerance adds an absolute allowance on top (default
0); sums and table totals are exact unless it is given. A rounding gap that is
accepted this way still has to be explained in a note in the report.
"""
import argparse
import ast
import csv
import json
import math
import os
import re
import sys
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import doc_text

NUM_RE = re.compile(r"[-+−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")
TOTAL_RE = re.compile(r"^\s*(?:合计|总计|总额|总和|totals?|sum|grand total|subtotal)\s*[:：]?\s*$", re.IGNORECASE)
CELL_NUM_RE = re.compile(r"^(?P<pre>[^\d\-+−.]{0,4}?)\s*(?P<num>[-+−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)\s*"
                         r"(?P<post>(?i:thousand|million|billion|trillion)|[^\d\s]{0,3})$")

# ---------- English writing of money, scales and units (also used by check_project.py) ----------

CURRENCY = (r"(?:(?:US|HK|NZ|AU|CA|SG|A|C|S|R)\$|\$|€|£|¥|₹"
            r"|(?<![A-Za-z])(?:USD|EUR|GBP|CNY|RMB|HKD|JPY|CHF|SGD|AUD|CAD|INR)(?![A-Za-z]))")
_SCALE_WORD = r"(?i:thousand|million|billion|trillion|trn|bn|mn|tn)"
SCALE_PLAIN = r"(?:" + _SCALE_WORD + r"|k|M)(?![A-Za-z0-9])"
SCALE_MONEY = r"(?:" + _SCALE_WORD + r"|[kKmMbB])(?![A-Za-z0-9])"
SCALE_POWER = {"thousand": 3, "k": 3, "million": 6, "mn": 6, "m": 6, "billion": 9, "bn": 9, "b": 9,
               "trillion": 12, "tn": 12, "trn": 12}
EN_UNIT = (r"(?:%|(?i:percentage[ -]points?|per cent|percent|basis points?|bps|pp|dollars?|euros?|yuan|yen|pounds?"
           r"|USD|EUR|GBP|CNY|RMB|HKD|JPY|users?|people|persons?|customers?|subscribers?|members?|employees?|staff"
           r"|visitors?|passengers?|riders?|drivers?|merchants?|households?|companies|company|firms?|stores?|shops?"
           r"|outlets?|branch(?:es)?|sites?|cities|city|countries|country|units?|items?|orders?|transactions?|visits?"
           r"|downloads?|vehicles?|cars?|devices?|rooms?|seats?|times|tonnes?|tons?|kilomet(?:re|er)s?|km"
           r"|square met(?:re|er)s?|sqm|hectares?|kg|hours?|hrs?|minutes?|mins?|seconds?|days?|weeks?|months?|years?"
           r"|fold|x)(?![\w-])|×)")
CURRENCY_NAMES = {"$": "usd", "us$": "usd", "hk$": "hkd", "nz$": "nzd", "au$": "aud", "a$": "aud", "ca$": "cad",
                  "c$": "cad", "sg$": "sgd", "s$": "sgd", "r$": "brl", "€": "eur", "£": "gbp", "₹": "inr", "rmb": "cny",
                  "dollar": "dollar", "euro": "eur", "yuan": "cny", "yen": "jpy", "pound": "gbp"}
CURRENCY_NAMES.update((c, c) for c in ("usd", "eur", "gbp", "cny", "hkd", "jpy", "chf", "sgd", "aud", "cad", "inr"))
UNIT_NAMES = {"percent": "%", "per cent": "%", "percentage point": "pp", "percentage-point": "pp",
              "basis point": "bps", "hr": "hour", "min": "minute", "person": "people", "companie": "company",
              "citie": "city", "countrie": "country", "branche": "branch", "kilometer": "kilometre",
              "km": "kilometre", "square meter": "square metre", "sqm": "square metre", "×": "x", "fold": "x",
              "time": "times"}
MONTHS = (r"(?:January|February|March|April|May|June|July|August|September|October|November|December"
          r"|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.?")
YEAR_LEAD = re.compile(r"(?:\b(?:in|since|by|during|from|until|till|through|before|after|the|fiscal|year|FY|CY)"
                       r"|(?:^|\b)" + MONTHS + r"(?:\s+\d{1,2},?)?)\s*$", re.I)


def scale_factor(word, money):
    """10 to the power a scale word stands for; 1 when the word is no scale here."""
    if not word or (not money and word in ("m", "b", "B", "K")):
        return 1
    return 10 ** SCALE_POWER.get(word.lower(), 0)


def currency_of(text):
    low = text.strip().lower()
    return CURRENCY_NAMES.get(low) or CURRENCY_NAMES.get(low.rstrip("s"))


def unit_name(word):
    low = word.lower()
    if low != "bps" and low.endswith("s") and low != "times":
        low = low[:-1]
    return UNIT_NAMES.get(low, low)


def parse_unit(unit):
    """Return (scale factor, currency or None, unit name or None) of a recorded unit such as "USD million"."""
    text = (unit or "").strip().replace("％", "%")
    currency, factor = None, 1
    found = re.search(CURRENCY + r"|(?i:\b(?:dollars?|euros?|yuan|yen|pounds?)\b)", text)
    if found:
        currency = currency_of(found.group(0))
        text = (text[:found.start()] + " " + text[found.end():]).strip()
    scale = re.search(r"(?<![A-Za-z])" + (SCALE_MONEY if found else SCALE_PLAIN), text)
    if scale:
        factor = scale_factor(scale.group(0), bool(found))
        text = (text[:scale.start()] + " " + text[scale.end():]).strip()
    base = re.search(r"(?<![A-Za-z])" + EN_UNIT, text)
    return factor, currency, unit_name(base.group(0)) if base else None


def scale_after(after, money):
    """Return (factor, text after the scale word) for the text that follows a number."""
    found = re.match(r"[ \t-]?(" + (SCALE_MONEY if money else SCALE_PLAIN) + ")", after)
    if not found:
        return 1, after
    return scale_factor(found.group(1), money), after[found.end():]


def other_english_unit(unit, after, before):
    """A currency or English unit written with a number that differs from the recorded one."""
    _, currency, base = parse_unit(unit)
    if not currency and not base:
        return None
    prefix = re.search("(" + CURRENCY + r")\s?$", before)
    seen = currency_of(prefix.group(1)) if prefix else None
    _, rest = scale_after(after, bool(prefix or currency))
    found = re.match(r"[\s-]*(" + EN_UNIT + ")", rest)
    word = found.group(1) if found else None
    name = None
    if word:
        if currency_of(word):
            seen, word = seen or currency_of(word), None
        else:
            name = unit_name(word)
    shown = prefix.group(1) if prefix else found.group(1) if found else None
    dollars = ("usd", "hkd", "aud", "cad", "sgd", "nzd")
    if seen and currency and seen != currency and not ("dollar" in (seen, currency)
                                                      and (seen in dollars or currency in dollars)):
        return shown
    if seen and not currency:
        return shown
    if name and (currency and name in ("%", "pp", "bps") or base and name != base):
        return word
    return None


class FormulaError(Exception):
    pass


def to_decimal(text):
    try:
        return Decimal(str(text).replace(",", "").replace("−", "-"))
    except (InvalidOperation, ValueError):
        return None


def decimals_of(d):
    exp = d.as_tuple().exponent
    return max(0, -exp) if isinstance(exp, int) else 0


def half_unit(d):
    return 0.5 * (10 ** -decimals_of(d))


def safe_eval(expr, names):
    funcs = {"sum": sum, "min": min, "max": max, "abs": abs, "round": round}
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError as exc:
        raise FormulaError("syntax error: %s" % exc.msg)

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) \
                and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.Name):
            if node.id in names:
                return names[node.id]
            raise FormulaError("unknown name: " + node.id)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            v = ev(node.operand)
            return -v if isinstance(node.op, ast.USub) else v
        if isinstance(node, ast.BinOp):
            a, b = ev(node.left), ev(node.right)
            op = node.op
            try:
                if isinstance(op, ast.Add):
                    return a + b
                if isinstance(op, ast.Sub):
                    return a - b
                if isinstance(op, ast.Mult):
                    return a * b
                if isinstance(op, ast.Div):
                    return a / b
                if isinstance(op, ast.FloorDiv):
                    return a // b
                if isinstance(op, ast.Mod):
                    return a % b
                if isinstance(op, ast.Pow):
                    if abs(b) > 100:
                        raise FormulaError("exponent too large")
                    return a ** b
            except ZeroDivisionError:
                raise FormulaError("division by zero")
            except OverflowError:
                raise FormulaError("number too large")
        if isinstance(node, (ast.List, ast.Tuple)):
            return [ev(e) for e in node.elts]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in funcs \
                and not node.keywords:
            return funcs[node.func.id](*[ev(a) for a in node.args])
        raise FormulaError("not allowed in a formula: " + type(node).__name__)

    value = ev(tree)
    if isinstance(value, list) or not isinstance(value, (int, float)):
        raise FormulaError("formula does not give a single number")
    return float(value)


def load_numbers(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        raw = fh.read()
    if path.lower().endswith(".csv"):
        items = []
        for row in csv.DictReader(raw.splitlines()):
            item = {"id": (row.get("id") or "").strip()}
            if row.get("value", "").strip():
                item["value"] = Decimal(row["value"].strip())
            for key in ("unit", "formula"):
                if (row.get(key) or "").strip():
                    item[key] = row[key].strip()
            if (row.get("inputs") or "").strip():
                inputs = {}
                for pair in row["inputs"].split(";"):
                    if "=" in pair:
                        k, v = pair.split("=", 1)
                        inputs[k.strip()] = Decimal(v.strip())
                item["inputs"] = inputs
            if (row.get("labels") or "").strip():
                item["labels"] = [x.strip() for x in row["labels"].split("|") if x.strip()]
            if (row.get("tolerance") or "").strip():
                item["tolerance"] = Decimal(row["tolerance"].strip())
            items.append(item)
        return {"numbers": items, "sums": []}
    data = json.loads(raw, parse_float=Decimal, parse_int=Decimal)
    if isinstance(data, list):
        data = {"numbers": data}
    data.setdefault("numbers", [])
    data.setdefault("sums", [])
    return data


def validate_numbers(data):
    """Return an error message when the numbers file has the wrong shape, else None."""
    if not isinstance(data, dict):
        return "top level must be a list of items or an object with `numbers`"
    if not isinstance(data["numbers"], list) or not isinstance(data["sums"], list):
        return "`numbers` and `sums` must be lists"
    for n, item in enumerate(data["numbers"], 1):
        where = "numbers[%d]" % n
        if not isinstance(item, dict):
            return "%s must be an object with id, value, formula, inputs, labels" % where
        if item.get("id") is not None and not isinstance(item["id"], str):
            return "%s: id must be text" % where
        for key in ("value", "tolerance"):
            v = item.get(key)
            if v is not None and (isinstance(v, bool) or as_decimal(v) is None):
                return "%s: %s is not a number: %r" % (where, key, v)
        if item.get("formula") is not None and not isinstance(item["formula"], str):
            return "%s: formula must be text" % where
        inputs = item.get("inputs")
        if inputs is not None:
            if not isinstance(inputs, dict):
                return "%s: inputs must be an object of name: number" % where
            for k, v in inputs.items():
                if isinstance(v, bool) or as_decimal(v) is None:
                    return "%s: input %s is not a number: %r" % (where, k, v)
        for key in ("labels", "patterns"):
            v = item.get(key)
            if v is not None and (not isinstance(v, list) or not all(isinstance(x, str) for x in v)):
                return "%s: %s must be a list of text" % (where, key)
        for pattern in item.get("patterns") or []:
            try:
                re.compile(pattern)
            except re.error as exc:
                return "%s: bad pattern %r (%s)" % (where, pattern, exc)
    for n, sm in enumerate(data["sums"], 1):
        where = "sums[%d]" % n
        if not isinstance(sm, dict) or "total" not in sm or not isinstance(sm.get("parts"), list):
            return "%s must be an object with `total` and a list `parts`" % where
        for key in ["total"] + sm["parts"]:
            if isinstance(key, bool) or not isinstance(key, (str, Decimal, int, float)):
                return "%s: total and parts must be item ids or numbers" % where
        v = sm.get("tolerance")
        if v is not None and (isinstance(v, bool) or as_decimal(v) is None):
            return "%s: tolerance is not a number: %r" % (where, v)
    return None


def as_decimal(v):
    return v if isinstance(v, Decimal) else to_decimal(v)


def recompute(items, tolerance):
    """Return (values by id as float, findings)."""
    findings = []
    values = {}
    pending = {}
    for item in items:
        iid = item.get("id")
        if not iid:
            findings.append({"kind": "cannot-compute", "id": None, "detail": "item without id"})
            continue
        pending[iid] = item
        if "formula" not in item and item.get("value") is not None:
            values[iid] = float(as_decimal(item["value"]))
    computed = {}
    progress = True
    todo = [i for i in pending if "formula" in pending[i]]
    errors = {}
    while todo and progress:
        progress = False
        for iid in list(todo):
            item = pending[iid]
            names = dict(values)
            for k, v in (item.get("inputs") or {}).items():
                names[k] = float(as_decimal(v))
            try:
                result = safe_eval(item["formula"], names)
            except FormulaError as exc:
                errors[iid] = str(exc)
                if "unknown name" in str(exc):
                    continue
                todo.remove(iid)
                progress = True
                continue
            computed[iid] = result
            values[iid] = result
            todo.remove(iid)
            progress = True
    for iid in todo:
        findings.append({"kind": "cannot-compute", "id": iid,
                         "detail": "formula cannot be evaluated (%s)" % errors.get(iid, "circular reference")})
    for iid, err in errors.items():
        if iid not in todo:
            findings.append({"kind": "cannot-compute", "id": iid, "detail": "formula cannot be evaluated (%s)" % err})
    for iid, result in computed.items():
        item = pending[iid]
        claimed = as_decimal(item.get("value")) if item.get("value") is not None else None
        if claimed is None:
            values[iid] = result
            continue
        allow = max(tolerance, float(as_decimal(item["tolerance"])) if item.get("tolerance") is not None else 0.0,
                    half_unit(claimed)) + 1e-9
        values[iid] = float(claimed)
        if abs(result - float(claimed)) > allow:
            findings.append({"kind": "recompute-mismatch", "id": iid,
                             "detail": "claimed %s, recomputed %s from formula %s" % (
                                 claimed, ("%.10g" % result), item["formula"])})
    return values, findings


def check_sums(sums, values, tolerance):
    findings = []
    for s in sums:
        parts = s.get("parts", [])
        missing = [p for p in parts + [s.get("total")] if p not in values and not _is_number(p)]
        if missing:
            findings.append({"kind": "cannot-compute", "id": s.get("total"),
                             "detail": "sum refers to unknown id: " + ", ".join(str(m) for m in missing)})
            continue
        total = values[s["total"]] if s["total"] in values else float(to_decimal(s["total"]))
        got = sum(values[p] if p in values else float(to_decimal(p)) for p in parts)
        allow = max(tolerance, float(as_decimal(s["tolerance"])) if s.get("tolerance") is not None else 0.0) + 1e-9
        if abs(got - total) > allow:
            findings.append({"kind": "sum-mismatch", "id": s["total"],
                             "detail": "parts add up to %.10g, total is %.10g" % (got, total)})
    return findings


def _is_number(x):
    return not isinstance(x, str) or to_decimal(x) is not None


# ---------- report reading ----------

class BlockParser(HTMLParser):
    """Turns HTML into text blocks (with source line numbers) and tables."""
    BLOCK = {"p", "li", "tr", "br", "div", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6",
             "table", "caption", "figcaption", "ul", "ol", "tbody", "thead", "tfoot", "header", "footer"}

    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.blocks = []
        self.tables = []
        self._buf = []
        self._line = 1
        self._skip = 0
        self._table_stack = []

    def _flush(self):
        text = "".join(self._buf).strip()
        if text:
            self.blocks.append((self._line, re.sub(r"[ \t\r\n]+", " ", text)))
        self._buf = []
        self._line = self.getpos()[0]

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag in self.BLOCK:
            self._flush()
        if tag == "table":
            self._table_stack.append({"line": self.getpos()[0], "rows": []})
        elif tag == "tr" and self._table_stack:
            self._table_stack[-1]["rows"].append([])
            self._cell = None
        elif tag in ("td", "th") and self._table_stack and self._table_stack[-1]["rows"]:
            self._table_stack[-1]["rows"][-1].append("")
            self._cell = True

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag in ("td", "th"):
            self._buf.append(" | ")
        if tag in self.BLOCK:
            self._flush()
        if tag == "table" and self._table_stack:
            self.tables.append(self._table_stack.pop())

    def handle_data(self, data):
        if self._skip:
            return
        if not self._buf:
            self._line = self.getpos()[0]
        self._buf.append(data)
        if self._table_stack and self._table_stack[-1]["rows"] and self._table_stack[-1]["rows"][-1]:
            self._table_stack[-1]["rows"][-1][-1] += data

    def close(self):
        HTMLParser.close(self)
        self._flush()


def split_md_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)]


def read_report(path):
    """Return (blocks [(line, text)], tables [{'line', 'rows'}]) for .md or .html."""
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        raw = fh.read()
    if path.lower().endswith((".html", ".htm")):
        parser = BlockParser()
        parser.feed(raw)
        parser.close()
        return parser.blocks, parser.tables
    blocks, tables = [], []
    in_fence = False
    current = None
    for number, line in enumerate(raw.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            current = None
            continue
        if in_fence:
            continue
        blocks.append((number, line))
        if line.strip().startswith("|"):
            cells = split_md_row(line)
            if all(re.match(r"^:?-{2,}:?$", c) or c == "" for c in cells) and current is not None:
                continue
            if current is None:
                current = {"line": number, "rows": []}
                tables.append(current)
            current["rows"].append(cells)
        else:
            current = None
    return blocks, tables


UNITS = re.compile(r"(?:十|百|千|万|百万|千万|亿|万亿)?(?:美元|欧元|港元|日元|元|人次|人|家|件|套|台|辆|次|户|单|份|条|款|名|位|笔|张|吨"
                   r"|公里|千米|平方米|米|亩|小时|分钟|秒|天|周|年|月|倍)|万亿|亿|万|%|‰|百分点")
PEOPLE = ("人", "名", "位")


def other_unit(unit, after, before=""):
    """The unit written with a number when it is a known one and differs from the recorded unit."""
    wrong = other_english_unit(unit, after, before)
    if wrong:
        return wrong
    unit = re.sub(r"^个", "", (unit or "").strip().replace("％", "%"))
    after = re.sub(r"^\s*个?", "", after.replace("％", "%"))
    found = UNITS.match(after)
    if not unit or not found or after.startswith(unit) or not UNITS.match(unit):
        return None
    found = found.group(0)
    if unit.startswith(found) or (unit in PEOPLE and found in PEOPLE):
        return None
    return found


def scan_labels(item, claimed, blocks, tolerance, window):
    """Return (matches, mismatches, labels_seen) for one item against report blocks.
    `claimed` is the item's value or, when it has none, its recomputed result."""
    matches, mismatches = 0, []
    seen = False
    spots = []
    unit_factor, unit_currency, _ = parse_unit(item.get("unit"))
    for number, text in blocks:
        for label in item.get("labels") or []:
            start = 0
            while True:
                idx = text.lower().find(label.lower(), start)
                if idx < 0:
                    break
                start = idx + len(label)
                seen = True
                tail = text[start:start + window]
                for m in NUM_RE.finditer(tail):
                    if _looks_like_year(tail, m) or _is_no_quantity(tail, m):
                        continue
                    spots.append((number, m.group(0), tail[m.end():], tail[:m.start()]))
                    break
        for pattern in item.get("patterns") or []:
            for m in re.finditer(pattern, text):
                seen = True
                if m.groups() and m.group(1):
                    spots.append((number, m.group(1), text[m.end(1):], text[:m.start(1)]))
    for number, token, after, before in spots:
        reported = to_decimal(token)
        if reported is None:
            continue
        matches += 1
        allow = max(tolerance, half_unit(reported)) + 1e-9
        ok = abs(float(reported) - float(claimed)) <= allow
        money = bool(unit_currency or re.search(CURRENCY + r"\s?$", before))
        factor, rest = scale_after(after, money)
        shown = token
        if factor != 1:
            # "1,200 million" against a value recorded in billions: compare in the recorded unit
            shown = token + after[:len(after) - len(rest)]
            ratio = factor / unit_factor
            scaled = abs(float(reported) * ratio - float(claimed)) <= max(tolerance, half_unit(reported) * ratio) + 1e-9
            ok = scaled or (ok and not (item.get("unit") or "").strip())
        elif unit_factor != 1 and not ok:
            ok = abs(float(reported) / unit_factor - float(claimed)) <= max(tolerance, half_unit(reported) / unit_factor)
        if not ok:
            recorded = "%.10g" % claimed + (" " + item["unit"] if factor != 1 and item.get("unit") else "")
            mismatches.append((number, "report says %s, recorded value is %s" % (shown, recorded)))
        else:
            wrong = other_unit(item.get("unit"), after, before)
            if wrong:
                mismatches.append((number, "unit: report says %s %s, recorded unit is %s" % (token, wrong, item["unit"])))
    return matches, mismatches, seen


def _looks_like_year(tail, m):
    token = m.group(0)
    if not re.match(r"^(19|20)\d\d$", token):
        return False
    after = tail[m.end():m.end() + 1]
    before = tail[:m.start()]
    return (after in ("年", "/", "-") or before.endswith(("(", "（")) or bool(YEAR_LEAD.search(before))
            or bool(re.match(r"[AEF](?![A-Za-z0-9])", tail[m.end():])))


def _is_no_quantity(tail, m):
    """A code such as Q3 or J1, an ordinal such as 3rd, or the day of a date."""
    before, after = tail[:m.start()], tail[m.end():]
    if re.search(r"[A-Za-z]$", before) and not re.search(CURRENCY + "$", before):
        return True
    return bool(re.match(r"(?:st|nd|rd|th)\b|\s+" + MONTHS + r"(?![A-Za-z])", after))


def cell_number(cell):
    """Return (number as written, scale factor) of a table cell, or None."""
    m = CELL_NUM_RE.match(cell.strip().replace("**", ""))
    if not m:
        return None
    value = to_decimal(m.group("num"))
    money = bool(re.search(CURRENCY, m.group("pre")))
    return None if value is None else (value, scale_factor(m.group("post"), money))


def in_total_unit(parts, total):
    """Return (parts, total, allowed rounding of the parts) in the unit of the total cell.
    Cells with one and the same scale word keep their numbers as written."""
    base = total[1]
    values = [n if s == base else n * s / base for n, s in parts]
    halves = sum(half_unit(n) * s / base for n, s in parts)
    return values, total[0], halves


def sum_kind(diff, parts, total, halves):
    """A gap that rounding of the shown decimals can explain is named apart from a wrong total."""
    decimals = any(decimals_of(n) > 0 for n in parts + [total])
    allowed = halves + half_unit(total)
    return "table-rounding-gap" if decimals and diff <= allowed + 1e-9 else "table-sum-mismatch"


def check_table_sums(tables, tolerance):
    findings = []
    checked = 0
    for table in tables:
        rows = table["rows"]
        # total row (column sums)
        for ri, row in enumerate(rows):
            if row and TOTAL_RE.match(row[0] or "") and ri >= 2:
                checked += 1
                for ci in range(1, len(row)):
                    total = cell_number(row[ci]) if ci < len(row) else None
                    parts = []
                    for r in rows[1:ri]:
                        if ci < len(r):
                            v = cell_number(r[ci])
                            if v is not None:
                                parts.append(v)
                    if total is None or len(parts) < 2:
                        continue
                    parts, total, halves = in_total_unit(parts, total)
                    diff = abs(float(sum(parts)) - float(total))
                    if diff > tolerance + 1e-9:
                        findings.append({"kind": sum_kind(diff, parts, total, halves), "line": table["line"] + ri,
                                         "detail": "column %d: parts add up to %s, total says %s" % (
                                             ci + 1, sum(parts), total)})
        # total column (row sums)
        header = rows[0] if rows else []
        for ci, cell in enumerate(header):
            if ci > 0 and TOTAL_RE.match(cell or ""):
                checked += 1
                for ri in range(1, len(rows)):
                    row = rows[ri]
                    if ci >= len(row) or TOTAL_RE.match(row[0] or ""):
                        continue
                    total = cell_number(row[ci])
                    parts = [cell_number(c) for c in row[1:ci]]
                    parts = [p for p in parts if p is not None]
                    if total is None or len(parts) < 2:
                        continue
                    parts, total, halves = in_total_unit(parts, total)
                    diff = abs(float(sum(parts)) - float(total))
                    if diff > tolerance + 1e-9:
                        findings.append({"kind": sum_kind(diff, parts, total, halves), "line": table["line"] + ri,
                                         "detail": "row '%s': parts add up to %s, total says %s" % (
                                             row[0], sum(parts), total)})
    return findings, checked


def build_parser():
    doc = __doc__.split("\n")
    p = argparse.ArgumentParser(prog="check_numbers.py", description=doc[0],
                                epilog="\n".join(doc[2:]),
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("reports", nargs="*", help="report file(s), .md or .html")
    p.add_argument("--numbers", help="JSON or CSV list of numbers with inputs and formula")
    p.add_argument("--tolerance", type=float, default=0.0,
                   help="absolute rounding allowance added to every comparison (default 0)")
    p.add_argument("--window", type=int, default=80,
                   help="characters after a label in which its number is looked for (default 80)")
    p.add_argument("--allow-missing", action="store_true",
                   help="an item whose labels match nothing in the reports is a note, not a finding; "
                        "the result line then says NOT CHECKED if nothing at all was compared")
    p.add_argument("--strict", action="store_true", help="accepted for old callers; strict is now the default")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    return p


def main(argv=None):
    doc_text.utf8_streams()
    try:
        return _main(argv)
    except (KeyboardInterrupt, SystemExit):
        raise
    except Exception as exc:  # a crash must not look like findings (exit 1)
        print("error: %s: %s" % (type(exc).__name__, exc), file=sys.stderr)
        return 2


def _main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.numbers and not args.reports:
        parser.error("give --numbers and/or at least one report")
    for path in ([args.numbers] if args.numbers else []) + args.reports:
        if not os.path.isfile(path):
            print("error: not a file: " + path, file=sys.stderr)
            return 2
    findings, notes = [], []
    values, items, matches = {}, [], 0
    if args.numbers:
        try:
            data = load_numbers(args.numbers)
        except (ValueError, InvalidOperation, KeyError) as exc:
            print("error: cannot read numbers file: %s" % exc, file=sys.stderr)
            return 2
        problem = validate_numbers(data)
        if problem:
            print("error: numbers file has the wrong shape: " + problem, file=sys.stderr)
            return 2
        items = data["numbers"]
        values, f = recompute(items, args.tolerance)
        findings.extend(dict(x, file=args.numbers) for x in f)
        findings.extend(dict(x, file=args.numbers) for x in check_sums(data["sums"], values, args.tolerance))
    tables_checked = 0
    scanned = []
    item_matches = {}
    for report in args.reports:
        blocks, tables = read_report(report)
        for item in items:
            if not (item.get("labels") or item.get("patterns")):
                continue
            claimed = item["value"] if item.get("value") is not None else values.get(item.get("id"))
            if claimed is None:
                continue  # formula failed: already a cannot-compute finding
            claimed = float(as_decimal(claimed))
            if item not in scanned:
                scanned.append(item)
            m, bad, seen = scan_labels(item, claimed, blocks, args.tolerance, args.window)
            matches += m
            item_matches[id(item)] = item_matches.get(id(item), 0) + m
            for number, detail in bad:
                findings.append({"kind": "report-mismatch", "file": report, "line": number, "id": item["id"],
                                 "detail": detail})
        f, n = check_table_sums(tables, args.tolerance)
        tables_checked += n
        findings.extend(dict(x, file=report) for x in f)
    unmatched = [i for i in scanned if not item_matches.get(id(i))]
    for item in unmatched:
        what = ", ".join((item.get("labels") or []) + (item.get("patterns") or []))
        if not args.allow_missing:
            findings.append({"kind": "label-not-found", "file": ", ".join(args.reports), "id": item["id"],
                             "detail": "no number found for any label or pattern of the item, so nothing "
                                       "was compared: " + what})
        else:
            notes.append("label not found for %s (%s)" % (item["id"], what))
    not_checked = matches == 0 and not findings and bool(args.reports)
    if args.reports and not args.numbers:
        notes.append("no --numbers file: the text was not compared with recorded values, only table totals were")
    status = "FAIL" if findings else ("NOT CHECKED" if not_checked else "PASS")
    result = {"script": "check_numbers", "passed": status == "PASS", "status": status, "items": len(items),
              "report_matches": matches, "tables_checked": tables_checked,
              "findings": findings, "notes": notes}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    else:
        for f in findings:
            loc = "%s:%s" % (f.get("file"), f["line"]) if f.get("line") else str(f.get("file"))
            print("%s: %s: %s%s" % (loc, f["kind"], ("[%s] " % f["id"]) if f.get("id") else "", f["detail"]))
        for n in notes:
            print("note: " + n)
        print("%d item(s), %d report match(es), %d total row/column(s) checked, %d finding(s): %s" % (
            len(items), matches, tables_checked, len(findings), status))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
