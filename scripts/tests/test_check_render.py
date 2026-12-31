import unittest
from unittest import mock

from helpers import TempDirMixin, run_json, run_main
import check_render

GOOD_HTML = """<!doctype html>
<html><body>
<h1 id="top">Title</h1>
<nav><a href="#s1">Section</a> <a href="#">up</a></nav>
<h2 id="s1">Section</h2>
<p><a href="data.csv#x">data</a></p>
<figure><img src="a.png" alt="A chart"><figcaption>Chart. Source: X</figcaption></figure>
<table><caption>c</caption>
<tr><th>a</th><th>b</th></tr>
<tr><td>1</td><td>2</td></tr></table>
<p>Source: Y</p>
</body></html>
"""

GOOD_MD = """# Title

See [section](#section-one) and [file](data.csv).

## Section one

![A chart](a.png)
Source: X

| a | b |
|---|---|
| 1 | 2 |

Source: Y
"""


def kinds(data):
    return sorted(set(f["kind"] for f in data["findings"]))


class HtmlTests(TempDirMixin, unittest.TestCase):
    def check(self, html, extra=None, name="r.html"):
        self.write("data.csv", "a,b\n")
        self.write("a.png", "x")
        p = self.write(name, html)
        return run_json(check_render, [p] + (extra or []))

    def test_good_page_passes_and_says_what_was_not_run(self):
        code, data = self.check(GOOD_HTML)
        self.assertEqual(code, 0, data["findings"])
        joined = " ".join(data["not_run"])
        self.assertIn("external links", joined)
        self.assertIn("source lines", joined)
        self.assertIn("browser", joined)

    def test_dangling_and_duplicate_anchors(self):
        code, data = self.check(GOOD_HTML.replace('href="#s1"', 'href="#nope"').replace(
            '<h2 id="s1">', '<h2 id="top">'))
        self.assertEqual(code, 1)
        self.assertEqual(kinds(data), ["anchor-missing", "duplicate-id"])

    def test_missing_relative_file_and_missing_fragment_in_local_html(self):
        self.write("other.html", '<h1 id="a">x</h1>')
        html = GOOD_HTML.replace("data.csv#x", "gone.csv") + '<a href="other.html#b">o</a>'
        code, data = self.check(html)
        self.assertEqual(kinds(data), ["anchor-missing", "link-missing"])

    def test_images_need_alt_empty_alt_is_decorative_note(self):
        code, data = self.check(GOOD_HTML.replace(' alt="A chart"', ""))
        self.assertEqual(kinds(data), ["alt-missing"])
        code, data = self.check(GOOD_HTML.replace('alt="A chart"', 'alt=""'))
        self.assertEqual(code, 0)
        self.assertTrue(any("decorative" in n for n in data["notes"]))

    def test_svg_needs_a_name(self):
        code, data = self.check(GOOD_HTML + "<svg width='1'></svg>")
        self.assertEqual(kinds(data), ["alt-missing"])
        code, data = self.check(GOOD_HTML + "<svg><title>t</title></svg><svg aria-label='x'></svg>")
        self.assertEqual(code, 0)

    def test_table_width_must_be_consistent_colspan_and_rowspan_counted(self):
        bad = GOOD_HTML.replace("<td>1</td><td>2</td>", "<td>1</td>")
        self.assertEqual(kinds(self.check(bad)[1]), ["table-malformed"])
        good = ("<table><tr><th>a</th><th>b</th><th>c</th></tr>"
                "<tr><td colspan='2'>x</td><td rowspan='2'>y</td></tr>"
                "<tr><td>p</td><td>q</td></tr></table><p>Source: Y</p>")
        self.assertEqual(self.check(GOOD_HTML.split("<table>")[0] + good)[0], 0)

    def test_unbalanced_table_tags(self):
        bad = GOOD_HTML.replace("</table>", "")
        self.assertIn("table-malformed", kinds(self.check(bad)[1]))

    def test_source_marker_for_figures_and_tables(self):
        code, data = self.check(GOOD_HTML, ["--source-marker", "Source:"])
        self.assertEqual(code, 0, data["findings"])
        self.assertNotIn("source lines", " ".join(data["not_run"]))
        code, data = self.check(GOOD_HTML.replace("<p>Source: Y</p>", "<p>Other</p>"),
                                ["--source-marker", "Source:"])
        self.assertEqual(kinds(data), ["source-line-missing"])
        code, data = self.check(GOOD_HTML.replace("Chart. Source: X", "Chart."),
                                ["--source-marker", "Source:", "--source-marker", "Sources:"])
        self.assertEqual(kinds(data), ["source-line-missing"])

    def test_external_links_only_with_flag(self):
        html = GOOD_HTML + '<a href="https://example.test/ok">a</a><a href="https://example.test/bad">b</a>'
        with mock.patch.object(check_render, "fetch_status",
                               side_effect=lambda url, timeout: 404 if url.endswith("bad") else 200) as m:
            code, data = self.check(html)
            self.assertEqual(code, 0)
            m.assert_not_called()
            code, data = self.check(html, ["--external"])
        self.assertEqual(kinds(data), ["external-link-bad"])
        self.assertNotIn("external links", " ".join(data["not_run"]))


class MarkdownTests(TempDirMixin, unittest.TestCase):
    def check(self, md, extra=None):
        self.write("data.csv", "a,b\n")
        self.write("a.png", "x")
        p = self.write("r.md", md)
        return run_json(check_render, [p] + (extra or []))

    def test_good_markdown_passes(self):
        code, data = self.check(GOOD_MD, ["--source-marker", "Source:"])
        self.assertEqual(code, 0, data["findings"])

    def test_dangling_anchor_and_duplicate_headings(self):
        code, data = self.check(GOOD_MD.replace("#section-one", "#section-two"))
        self.assertEqual(kinds(data), ["anchor-missing"])
        code, data = self.check(GOOD_MD + "\n## Section one\n")
        self.assertEqual(kinds(data), ["duplicate-id"])

    def test_non_ascii_heading_anchor(self):
        code, data = self.check("# Overview\n\n[go](#méthodes-et-données)\n\n## Méthodes et données\n")
        self.assertEqual(code, 0, data["findings"])

    def test_missing_file_image_alt_and_ragged_table(self):
        md = GOOD_MD.replace("(data.csv)", "(gone.csv)").replace("![A chart]", "![]").replace(
            "| 1 | 2 |", "| 1 |")
        code, data = self.check(md)
        self.assertEqual(kinds(data), ["link-missing", "table-malformed"])
        # empty alt is a decorative note, not a finding; the text had alt-less syntax only
        self.assertTrue(any("decorative" in n for n in data["notes"]))

    def test_links_in_code_are_ignored(self):
        code, data = self.check("# T\n\n`[x](#nope)`\n\n```\n[y](gone.md)\n```\n")
        self.assertEqual(code, 0)

    def test_source_line_after_table_and_image(self):
        md = GOOD_MD.replace("Source: Y", "next paragraph")
        code, data = self.check(md, ["--source-marker", "Source:"])
        self.assertEqual(kinds(data), ["source-line-missing"])
        md = GOOD_MD.replace("Source: X\n", "")
        code, data = self.check(md, ["--source-marker", "Source:"])
        self.assertEqual(kinds(data), ["source-line-missing"])

    def test_not_run_lists_md_limits(self):
        code, data = self.check(GOOD_MD)
        self.assertIn("browser", " ".join(data["not_run"]))


class CliTests(TempDirMixin, unittest.TestCase):
    def test_help_unknown_type_missing_file(self):
        code, text = run_main(check_render, ["--help"])
        self.assertEqual(code, 0)
        self.assertIn("--source-marker", text)
        p = self.write("x.txt", "hi")
        self.assertEqual(run_main(check_render, [p])[0], 2)
        self.assertEqual(run_main(check_render, [self.dir + "/none.md"])[0], 2)

    def test_text_output_lists_findings(self):
        p = self.write("r.md", "# T\n\n[x](#nope)\n")
        code, text = run_main(check_render, [p])
        self.assertEqual(code, 1)
        self.assertIn("anchor-missing", text)
        self.assertIn("Not run", text)


if __name__ == "__main__":
    unittest.main()
