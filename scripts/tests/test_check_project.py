import json
import os
import re
import unittest
import zipfile

from helpers import SCRIPTS, TempDirMixin, run_json, run_main

import check_project

TEMPLATES = os.path.join(os.path.dirname(SCRIPTS), "templates")
PAGES = ["problem-statement", "issue-tree", "research-notes", "conclusions", "outline"]


def template(name):
    with open(os.path.join(TEMPLATES, name), "r", encoding="utf-8") as fh:
        return fh.read()


def fill(text, values, default="content"):
    """Replace every placeholder outside comments; `values` maps the inner text to the new text."""
    parts = re.split(r"(<!--.*?-->)", text, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"\[\[([^\[\]\n]*)\]\]", lambda m: values.get(m.group(1), default), parts[i])
    return "".join(parts)


def page(name):
    text = template(name + ".html")
    values = {"awaiting confirmation, confirmed or needs update": "confirmed",
              "exploratory or decision": "decision", "date": "2027-01-05"}
    if name == "issue-tree":
        values.update({"state": "open", "reason and date": "out of scope, 5 January 2027"})
    if name == "research-notes":
        text = text.replace("<h3>1.1 ", "<h3>1.2 ")
        values.update({"original words": "there were 320 stores", "sources/file-name.txt": "sources/a.txt",
                       "specific practice, definition, figure": "320 stores", "number": "2.1"})
    if name == "conclusions":
        values.update({"numbers and key facts": "1.1, 2.1: 320 stores",
                       "evidence; if none was found, say where it was searched": "searched the annual report, none found",
                       "agree, revise, disagree or unsure; the user's words": 'agree: "yes"'})
    if name == "outline":
        values.update({"issue tree and judgment numbers": "1.1, J1"})
    return fill(text, values)


PROGRESS = fill(template("progress.md"), {"exploratory or decision": "decision", "current step": "Full text"})
for _step, _row in [("Framing", 'confirmed | 2027-01-05 | "right"'), ("Issue tree", 'confirmed | 2027-01-05 | "fine"'),
                    ("Judgments", 'confirmed | 2027-01-05 | "agreed"'), ("Outline", 'confirmed | 2027-01-05 | "good"'),
                    ("Sample", 'skipped | 2027-01-05 | "no sample"')]:
    PROGRESS = PROGRESS.replace("| %s | not started | | |" % _step, "| %s | %s |" % (_step, _row))


def guide(title="60 minutes", stars=6, plain=5):
    lines = ["# Interview guide: store manager, %s" % title, "", "Learn what is done. Issue tree numbers: 1.1", "",
             "## Must ask"]
    n = 0
    for _ in range(stars):
        n += 1
        lines += ["%d. ★ How is it done today" % n, "   - practice"]
    lines += ["", "## If time allows"]
    for _ in range(plain):
        n += 1
        lines += ["%d. Anything else" % n, "   - ideas"]
    return "\n".join(lines) + "\n"


DRAFT = """# Report

## 1. Conclusion

There are 320 stores today.

## 2. Analysis

The 320 stores are unevenly spread.
"""


class Base(TempDirMixin, unittest.TestCase):
    def project(self):
        for name in PAGES:
            self.write(name + ".html", page(name))
        self.write("progress.md", PROGRESS)
        self.write("sources/a.txt", "The annual report says there were 320 stores.\n")
        self.write("interviews/guide-store-manager.md", guide())
        self.write("interviews/minutes-a.md", fill(template("interview-minutes.md"), {}))
        self.write("calculations/numbers.json", json.dumps({"numbers": [{"id": "stores", "value": 320}]}))
        self.write("final/report.md", DRAFT)

    def run_check(self):
        code, data = run_json(check_project, [self.dir])
        return code, data

    def edit(self, rel, old, new, count=1):
        path = os.path.join(self.dir, rel)
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(old, text)
        self.write(rel, text.replace(old, new, count))

    def found(self, data, group, file, needle):
        hits = [f for f in data[group] if f["file"] == file and needle in f["location"] + " " + f["problem"]]
        self.assertTrue(hits, "%s / %s / %s not in %s" % (group, file, needle,
                                                           json.dumps(data[group], ensure_ascii=False)))
        return hits

    def assert_must(self, file, needle):
        code, data = self.run_check()
        self.assertEqual(code, 1)
        return self.found(data, "must_fix", file, needle)

    def assert_clean(self):
        code, data = self.run_check()
        self.assertEqual((code, data["must_fix"]), (0, []))
        return data


class Whole(Base):
    def test_filled_project_passes(self):
        self.project()
        data = self.assert_clean()
        self.assertEqual(data["judge"], [])
        self.assertEqual(data["not_checked"], [])

    def test_empty_folder(self):
        code, data = self.run_check()
        self.assertEqual((code, data["must_fix"]), (0, []))
        names = [f["file"] for f in data["not_checked"]]
        for name in ["issue-tree.html", "progress.md", "interviews/", "final/"]:
            self.assertIn(name, names)

    def test_only_progress(self):
        self.write("progress.md", PROGRESS)
        self.assert_clean()

    def test_usage_errors(self):
        self.assertEqual(run_main(check_project, [])[0], 2)
        self.assertEqual(run_main(check_project, [os.path.join(self.dir, "no")])[0], 2)

    def test_text_output(self):
        code, text = run_main(check_project, [self.dir])
        self.assertEqual(code, 0)
        for head in ["must fix", "please judge", "not checked"]:
            self.assertIn(head, text)


class Placeholders(Base):
    def test_page_any_bracket(self):
        self.project()
        self.edit("problem-statement.html", "<li>content</li>", "<li>[[my own placeholder]]</li>")
        self.assert_must("problem-statement.html", "[[my own placeholder]]")

    def test_comment_ignored(self):
        self.project()
        self.edit("problem-statement.html", "<h1>", "<!-- [[date]] --><h1>")
        self.assert_clean()

    def test_guide_and_draft_only_template_text(self):
        self.project()
        self.edit("interviews/minutes-a.md", "## 4. To be confirmed", "## 4. To be confirmed\n[[important]]")
        self.edit("final/report.md", "unevenly spread", "unevenly spread [[formal label]]")
        self.assert_clean()
        self.edit("interviews/minutes-a.md", "[[important]]", "[[topic]]")
        self.edit("final/report.md", "[[formal label]]", "[[section title]]")
        self.assert_must("interviews/minutes-a.md", "[[topic]]")
        self.assert_must("final/report.md", "[[section title]]")

    def test_sample_folder(self):
        self.project()
        self.write("sample/sample.md", "# Sample\n\n[[section title]]\n")
        self.assert_must("sample/sample.md", "[[section title]]")


class Progress(Base):
    def check(self, old, new, needle):
        self.project()
        self.edit("progress.md", old, new)
        self.assert_must("progress.md", needle)

    def test_missing_field(self):
        self.check("Type: decision\n", "", "Type")

    def test_missing_marker(self):
        self.check("Plugin: strategy-research\n", "", "Plugin")

    def test_missing_step_row(self):
        self.check("| Full text | not started | | |\n", "", "Full text")

    def test_bad_state(self):
        self.check("| Full text | not started |", "| Full text | under way |", "under way")

    def test_confirmed_without_words(self):
        self.check('"good"', '""', "user's words")

    def test_pending_but_waits_none(self):
        self.check("| Full text | not started |", "| Full text | awaiting confirmation |", "Waiting for")

    def test_waits_names_step_not_pending(self):
        self.check("Waiting for: none", "Waiting for: Judgments", "Judgments")

    def test_pending_consistent_and_guide_allowed(self):
        self.project()
        self.edit("progress.md", "| Full text | not started |", "| Full text | awaiting confirmation |")
        self.edit("progress.md", "Waiting for: none", "Waiting for: full text")
        self.assert_clean()
        self.edit("progress.md", "Waiting for: full text", "Waiting for: Full text, interview guide")
        self.assert_clean()


    def test_unknown_status_and_type(self):
        self.check("Status: in progress", "Status: sent", '"sent" is not one of')
        self.check("Type: decision", "Type: commercial", '"commercial" is not one of')

    def test_other_status_words(self):
        self.project()
        self.edit("progress.md", "Status: in progress", "status: Done")
        self.assert_clean()

    def test_full_text_before_the_sample_is_settled(self):
        self.project()
        self.edit("progress.md", "| Sample | skipped | 2027-01-05 | \"no sample\" |", "| Sample | not started | | |")
        self.assert_must("final/report.md", "the sample is not confirmed or skipped")

    def test_earlier_full_text_during_rework(self):
        self.project()
        self.edit("progress.md", "| Sample | skipped | 2027-01-05 | \"no sample\" |", "| Sample | needs update | | |")
        self.edit("progress.md", "| Full text | not started |", "| Full text | needs update |")
        self.found(self.assert_clean(), "judge", "final/report.md", "the file does not say so")
        self.edit("final/report.md", "# Report\n", "# Report\n\nneeds update\n")
        self.assertEqual(len(self.assert_clean()["judge"]), 1)

    def test_quote_without_a_tied_source_is_named(self):
        self.project()
        self.edit("research-notes.html", "<h2>3.", "<p>“a passage of its own”</p><p>source: sources/a.txt</p><h2>3.")
        self.found(self.assert_clean(), "judge", "research-notes.html", "a passage of its own")

    def test_full_text_without_progress(self):
        self.project()
        os.remove(os.path.join(self.dir, "progress.md"))
        self.assert_must("progress.md", "file is missing")


class Tree(Base):
    def check(self, old, new, needle):
        self.project()
        self.edit("issue-tree.html", old, new)
        self.assert_must("issue-tree.html", needle)

    def test_duplicate_leaf(self):
        self.check('<div class="node leaf">2.2 ', '<div class="node leaf">2.1 ', "twice")

    def test_bad_tag(self):
        self.check(">assumed</span>", ">guessed</span>", "guessed")

    def test_missing_tag(self):
        self.check('<span class="tag">assumed</span>', "", "tag")

    def test_leaf_not_in_table(self):
        self.check("<td>1.2, 2.1, 2.2</td>", "<td>1.2, 2.1</td>", "2.2")

    def test_table_number_not_in_tree(self):
        self.check("<td>1.2, 2.1, 2.2</td>", "<td>1.2, 2.1, 2.2, 9.9</td>", "9.9")

    def test_bad_state(self):
        self.check("<td>open</td>", "<td>under way</td>", "under way")

    def test_state_with_place(self):
        self.project()
        self.edit("issue-tree.html", "<td>open</td>", "<td>Not found (searched the annual report)</td>")
        self.assert_clean()

    def test_focus_without_analysis(self):
        self.check("<td>1.1 (priority)</td><td>content</td><td>content</td>",
                   "<td>1.1 (priority)</td><td>content</td><td></td>", "Analysis and exhibit")

    def test_non_focus_may_be_empty(self):
        self.project()
        self.edit("issue-tree.html", "<td>1.2, 2.1, 2.2</td><td>content</td><td>content</td>",
                  "<td>1.2, 2.1, 2.2</td><td>content</td><td></td>")
        self.assert_clean()

    def test_branch_called_other(self):
        self.check("<strong>2 content</strong>", "<strong>2 Others</strong>", "Others")

    def test_cut_without_date(self):
        self.check("out of scope, 5 January 2027", "out of scope", "date")


class Notes(Base):
    def test_h3_not_in_tree(self):
        self.project()
        self.edit("research-notes.html", "<h3>1.2 ", "<h3>7.1 ")
        self.assert_must("research-notes.html", "7.1")

    def test_quote_not_found(self):
        self.project()
        self.edit("research-notes.html", "“there were 320 stores”", "“there were 999 stores”")
        self.assert_must("research-notes.html", "999")

    def test_no_quote_record(self):
        self.project()
        self.edit("research-notes.html", "“there were 320 stores”", "none")
        data = self.assert_clean()
        self.found(data, "not_checked", "research-notes.html", "quote")


class Judgments(Base):
    def check(self, old, new, needle):
        self.project()
        self.edit("conclusions.html", old, new)
        self.assert_must("conclusions.html", needle)

    def test_duplicate_number(self):
        self.project()
        self.edit("conclusions.html", "</tbody></table></div><p><strong>Information needed",
                  "<tr><td>J1</td><td>a</td><td>1.1</td><td>high</td><td>none</td><td>agree</td></tr>"
                  "</tbody></table></div><p><strong>Information needed")
        self.assert_must("conclusions.html", "twice")

    def test_no_tree_number(self):
        self.check("1.1, 2.1: 320 stores", "320 stores", "basis")

    def test_number_not_in_tree(self):
        self.check("1.1, 2.1: 320 stores", "1.1, 8.8: 320 stores", "8.8")

    def test_decimal_fact_is_not_a_reference(self):
        self.project()
        self.edit("conclusions.html", "1.1, 2.1: 320 stores", "1.1: revenue $3.5 billion, 12.5% share, 2.5 million users, 收入 3.5 亿元")
        self.assert_clean()

    def test_empty_counter_evidence(self):
        self.check("searched the annual report, none found", "", "counter-evidence")

    def test_empty_verdict(self):
        self.check('agree: "yes"', "", "verdict")

    def test_empty_verdict_before_structure(self):
        self.project()
        self.edit("conclusions.html", 'agree: "yes"', "")
        self.edit("progress.md", "| Outline | confirmed |", "| Outline | not started |")
        self.assert_clean()


class Outline(Base):
    def test_unknown_number(self):
        self.project()
        self.edit("outline.html", "1.1, J1", "1.1, J7, 5.5")
        self.assert_must("outline.html", "J7")
        self.assert_must("outline.html", "5.5")


class Guide(Base):
    def check(self, text, needle):
        self.project()
        self.write("interviews/guide-store-manager.md", text)
        self.assert_must("interviews/guide-store-manager.md", needle)

    def test_too_few_questions(self):
        self.check(guide(stars=5, plain=4), "question count: 9")

    def test_too_many_questions(self):
        self.check(guide(stars=6, plain=8), "question count: 14")

    def test_star_count(self):
        self.check(guide(stars=4, plain=7), "★ count: 4")
        self.check(guide(stars=8, plain=3), "★ count: 8")

    def test_star_after_plain(self):
        self.check(guide(title="30 minutes", stars=1, plain=1) + "3. ★ late one\n", "★")

    def test_other_length_has_no_count(self):
        self.project()
        self.write("interviews/guide-store-manager.md", guide(title="30 minutes", stars=2, plain=1))
        self.assert_clean()


class Deliverables(Base):
    def test_render(self):
        self.project()
        self.write("final/a.html", '<html><body><p><a href="#no">x</a></p></body></html>')
        self.assert_must("final/a.html", "anchor")

    def test_numbers(self):
        self.project()
        self.write("calculations/numbers.json", json.dumps({"numbers": [{"id": "stores", "value": 320, "labels": ["There are"]}]}))
        self.assert_clean()
        self.edit("final/report.md", "There are 320 stores", "There are 330 stores")
        self.assert_must("final/report.md", "330")

    def test_docx(self):
        self.project()
        ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        with zipfile.ZipFile(os.path.join(self.dir, "final", "b.docx"), "w") as z:
            z.writestr("word/document.xml", '<w:document xmlns:w="%s"><w:body><w:p><w:r><w:t>Hello [[section title]]</w:t>'
                       "</w:r></w:p></w:body></w:document>" % ns)
        code, data = self.run_check()
        self.assertEqual(code, 1)
        self.found(data, "must_fix", "final/b.docx", "[[section title]]")
        self.found(data, "not_checked", "final/b.docx", "numbers and layout")


class ReviewRound(Base):
    """Cases found by an earlier review."""
    def numbers(self, *items):
        self.write("calculations/numbers.json", json.dumps({"numbers": list(items)}))

    def test_sample_needs_only_its_own_numbers(self):
        self.project()
        os.rename(os.path.join(self.dir, "final"), os.path.join(self.dir, "sample"))
        self.numbers({"id": "stores", "value": 320, "labels": ["There are"]},
                     {"id": "riders", "value": 36, "labels": ["daily riders"]})
        self.assert_clean()
        self.edit("sample/report.md", "There are 320 stores", "There are 330 stores")
        self.assert_must("sample/report.md", "330")

    def test_full_text_needs_every_number(self):
        self.project()
        self.numbers({"id": "riders", "value": 36, "labels": ["daily riders"]})
        self.assert_must("final/report.md", "daily riders")

    def test_quote_and_link_in_markdown_draft(self):
        self.project()
        self.write("final/report.md", DRAFT + '\n- quote: "there were 999 stores" | source: sources/a.txt\n\n[notes](missing.md)\n')
        self.assert_must("final/report.md", "there were 999 stores")
        self.assert_must("final/report.md", "linked file does not exist")

    def test_wrong_unit(self):
        self.project()
        self.numbers({"id": "stores", "value": 320, "unit": "stores", "labels": ["There are"]})
        self.assert_clean()
        self.edit("final/report.md", "There are 320 stores", "There are 320 hours")
        self.assert_must("final/report.md", "320 hours")

    def test_rounding_in_a_table_is_judged(self):
        self.project()
        table = "\n| Item | Value |\n|---|---|\n| a | 3.3 |\n| b | 3.3 |\n| c | 3.3 |\n| Total | %s |\n"
        self.write("final/report.md", DRAFT + table % "10.0")
        self.found(self.assert_clean(), "judge", "final/report.md", "rounding")
        self.write("final/report.md", DRAFT + table % "11.0")
        self.assert_must("final/report.md", "table total does not add up")

    def test_tree_without_the_analysis_column(self):
        self.project()
        path = os.path.join(self.dir, "issue-tree.html")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        text = re.sub(r"(<tr><td>1\.1 \(priority\)</td><td>.*?</td>)<td>.*?</td>", r"\1", text)
        text = re.sub(r"(<tr><td>1\.2, 2\.1, 2\.2</td><td>.*?</td>)<td>.*?</td>", r"\1", text)
        self.write("issue-tree.html", text.replace("<th>Analysis and exhibit</th>", ""))
        self.found(self.assert_clean(), "not_checked", "issue-tree.html", "Analysis and exhibit")

    def test_pending_step_missing_in_waits(self):
        self.project()
        self.edit("progress.md", "| Full text | not started | | |", "| Full text | awaiting confirmation | | |")
        self.edit("progress.md", "Waiting for: none", "Waiting for: interview guide")
        self.assert_must("progress.md", "Full text")


class Placeholder(Base):
    def test_links_arrays_and_code_are_no_placeholders(self):
        self.project()
        self.edit("problem-statement.html", "<li>content</li>",
                  '<li>see [[1]](#x) and [[note]](a.md) and [[1, 2], [3, 4]]<code>x = [[a]]</code></li>'
                  '<script>var m = [["a"]];</script>')
        code, data = self.run_check()
        self.assertEqual([f for f in data["must_fix"] if "placeholder" in f["problem"]], [])

    def test_untouched_progress_template(self):
        self.write("progress.md", template("progress.md"))
        self.assert_must("progress.md", "[[current step]]")


class Numbers(Base):
    def draft(self, sentence, notes=None):
        """Run a project whose draft adds `sentence`; return the numbers found without a basis."""
        self.project()
        if notes:
            self.edit("research-notes.html", "<h2>3. What was not found</h2>",
                      "<p>%s</p><h2>3. What was not found</h2>" % notes)
        self.write("final/report.md", DRAFT + "\n" + sentence + "\n")
        data = self.assert_clean()
        mark = "number without a basis: "
        return [f["problem"][len(mark):] for f in data["judge"] if f["problem"].startswith(mark)]

    def test_quantities_without_a_basis(self):
        found = self.draft("Spend was $121 million by 119 million users, US$1.3bn, €47m, up 15%, 12 percentage "
                           "points, over 37 hours at 40 stores.")
        self.assertEqual(found, ["$121 million", "119 million users", "US$1.3bn", "€47m", "15%",
                                 "12 percentage points", "37 hours", "40 stores"])

    def test_chinese_quantities(self):
        found = self.draft("Growth 45％, revenue 1,234.5万元, 12家。")
        self.assertEqual(found, ["45%", "1,234.5万元", "12家"])

    def test_near_misses_are_no_quantity(self):
        self.assertEqual(self.draft(
            "In 2025 stores grew. FY2025 and 2025. The 2025 users survey of March 2027, 5 January 2027, 2027-01-05. "
            "See section 2.1 users, page 3 items, J1, Q3 units, COVID-19 cases, version 3.2.1, the 3rd store."), [])
        self.assertEqual(self.draft("## 2.1 Customers\n\n## 3. Stores"), [])

    def test_same_amount_in_another_scale_has_a_basis(self):
        notes = "Revenue was $1,200 million and there were 1.5 million users."
        self.assertEqual(self.draft("Revenue of $1.2 billion, or US$1.2bn, from 1,500,000 users.", notes), [])

    def test_another_scale_of_the_same_digits_has_none(self):
        self.assertEqual(self.draft("Revenue of $3.7 billion.", "Revenue was $3.7 million."), ["$3.7 billion"])

    def test_ranges(self):
        self.assertEqual(self.draft("Between 10 to 15% and $20-25 million."), ["15%", "10%", "25 million", "$20 million"])

    def test_supported_by_numbers_file_with_its_unit(self):
        self.project()
        self.write("calculations/numbers.json", json.dumps({"numbers": [
            {"id": "stores", "value": 320}, {"id": "rev", "unit": "USD billion", "formula": "a*b",
                                             "inputs": {"a": 0.6, "b": 2}}]}))
        self.edit("final/report.md", "unevenly spread", "unevenly spread. Revenue of $1,200 million")
        self.assertEqual(self.assert_clean()["judge"],
                         [])

    def test_opening_number_not_repeated(self):
        self.project()
        self.edit("final/report.md", "The 320 stores are unevenly spread", "They are unevenly spread")
        self.found(self.assert_clean(), "judge", "final/report.md", "does not appear again")

    def test_opening_is_first_paragraph_without_headings(self):
        self.project()
        self.write("final/report.md", "# Report\n\nStatus: draft\n\nThere are 320 stores.\n\nThe rest.\n")
        self.found(self.assert_clean(), "judge", "final/report.md", "does not appear again")

    def test_opening_in_html(self):
        self.project()
        self.write("final/a.html", "<html><body><h2>A</h2><p>320 stores</p><h2>B</h2><p>no figure</p></body></html>")
        self.found(self.assert_clean(), "judge", "final/a.html", "does not appear again")


class Stale(Base):
    def test_stale_state(self):
        self.project()
        self.edit("outline.html", "confirmed", "needs update")
        self.found(self.assert_clean(), "judge", "outline.html", "needs update")

    def test_stale_markdown(self):
        self.project()
        self.edit("final/report.md", "# Report", "# Report\n\nState: Needs update")
        self.found(self.assert_clean(), "judge", "final/report.md", "needs update")


if __name__ == "__main__":
    unittest.main()
