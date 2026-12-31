import unittest

from helpers import TempDirMixin, run_json, run_main
import check_quotes


class QuoteTests(TempDirMixin, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.write("sources/a.md", "The market grew\nby   12 percent in 2023,\nled by exports.\n")
        self.write("sources/b.txt", "Second source: growth came mainly from exports。 增长主要来自出口。")

    def ledger(self, text):
        return self.write("ledger.md", text)

    def run_check(self, text):
        led = self.ledger(text)
        return run_json(check_quotes, [led, "--sources-dir", self.dir + "/sources"])

    def test_verbatim_after_whitespace_normalisation_passes(self):
        code, data = self.run_check('- quote: "market grew by 12 percent in 2023" | source: a.md\n')
        self.assertEqual(code, 0)
        self.assertEqual(data["findings"], [])
        self.assertEqual(data["quotes_checked"], 1)

    def test_html_row_is_read_by_its_visible_text(self):
        self.write("sources/c.txt", "Stores A & B share stock.")
        head = "<tr><th>Actor</th><th>Facts</th><th>Original words</th><th>Reference</th></tr>\n"
        row = (head + '<tr><td><a href="x.html">“Twin shops”</a></td><td>the “related” practice</td><td>“Stores A &amp; B %s <strong>stock</strong>.”</td>'
               '<td>S1, source: c.txt#1</td></tr>\n')
        for word, code in (("share", 0), ("split", 1)):
            page = self.write("research-notes.html", row % word)
            got, data = run_json(check_quotes, [page, "--sources-dir", self.dir + "/sources"])
            self.assertEqual((got, data["quotes_checked"]), (code, 1))

    def test_changed_word_is_reported_with_line(self):
        code, data = self.run_check('ok line\n- quote: "market grew by 15 percent" | source: a.md\n')
        self.assertEqual(code, 1)
        f = data["findings"][0]
        self.assertEqual(f["kind"], "quote-not-found")
        self.assertEqual(f["line"], 2)

    def test_curly_and_corner_quotes_and_table_row(self):
        text = "| Who | Words |\n|---|---|\n| x | quote：「增长主要来自出口。」 source： b.txt |\n"
        code, data = self.run_check(text)
        self.assertEqual(code, 0)
        self.assertEqual(data["quotes_checked"], 1)

    def test_ellipsis_segments_must_each_appear_in_order(self):
        ok = '- quote: "market grew … led by exports." | source: a.md\n'
        bad = '- quote: "led by exports. … market grew" | source: a.md\n'
        self.assertEqual(self.run_check(ok)[0], 0)
        self.assertEqual(self.run_check(bad)[0], 1)

    def test_missing_source_file_is_its_own_finding(self):
        code, data = self.run_check('- quote: "anything" | source: nope.md\n')
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "source-missing")

    def test_quote_marker_without_source_is_reported(self):
        code, data = self.run_check('- quote: "something said"\n')
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "no-source")

    def test_plain_quoted_words_without_marker_are_ignored(self):
        code, data = self.run_check('The so-called "rule" is only a recommendation.\n')
        self.assertEqual(code, 1)
        self.assertEqual(data["quotes_checked"], 0)
        self.assertEqual(data["status"], "NOT RUN")
        self.assertFalse(data["passed"])
        led = self.ledger('The so-called "rule" is only a recommendation.\n')
        code, text = run_main(check_quotes, [led, "--sources-dir", self.dir + "/sources"])
        self.assertEqual(code, 1)
        self.assertIn("NOT RUN", text)
        self.assertNotIn("PASS", text)
        code, text = run_main(check_quotes, [led, "--allow-empty"])
        self.assertEqual(code, 0)
        self.assertIn("NOT RUN", text)

    def test_table_column_and_inline_label_are_read(self):
        self.write("sources/r.md", "Revenue grew by 12 percent last year.")
        table = '| # | Note | Words | Source |\n|---|---|---|---|\n| 1 | x | "grew by 99 percent" | r.md |\n'
        code, data = self.run_check(table)
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "quote-not-found")
        code, data = self.run_check(table.replace("99", "12"))
        self.assertEqual((code, data["quotes_checked"]), (0, 1))
        code, data = self.run_check('He said “grew by 77 percent” source：r.md\n')
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "quote-not-found")

    def test_source_is_never_taken_from_another_folder_by_file_name(self):
        self.write("sources/a/x.md", "alpha only")
        code, data = self.run_check('- quote: "alpha only" | source: c/x.md\n')
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "source-missing")

    def test_source_given_as_markdown_link_and_with_location(self):
        code, data = self.run_check('> "led by exports" source: [a](a.md#p2)\n')
        self.assertEqual(code, 0)

    def test_html_source_is_compared_after_tag_stripping(self):
        self.write("sources/c.html", "<p>Prices <b>rose</b> sharply&nbsp;in May.</p>")
        code, data = self.run_check('- quote: "Prices rose sharply in May." | source: c.html\n')
        self.assertEqual(code, 0)

    def test_html_row_over_several_lines(self):
        self.write("sources/r.md", "Revenue grew by 12 percent last year.")
        text = ('<table>\n<tr>\n<th>Original words</th>\n<th>Reference</th>\n</tr>\n<tr>\n<td>“grew by %s percent”</td>\n'
                '<td>source: r.md</td>\n</tr>\n</table>\n<ul>\n<li>“grew by 12\npercent”\nsource: r.md</li>\n</ul>\n')
        for number, code in (("99", 1), ("12", 0)):
            notes = self.write("notes.html", text % number)
            got, data = run_json(check_quotes, [notes, "--sources-dir", self.dir + "/sources"])
            self.assertEqual((got, data["quotes_checked"]), (code, 2))

    def html(self, text):
        self.write("sources/r.md", "Revenue grew by 12 percent last year.")
        self.write("sources/s.md", "Costs fell by 5 percent.")
        notes = self.write("notes.html", text)
        code, data = run_json(check_quotes, [notes, "--sources-dir", self.dir + "/sources"])
        return code, data["quotes_checked"], [f["quote"] for f in data["findings"]]

    def test_html_records_follow_the_elements(self):
        good, bad = "“grew by 12 percent”", "“grew by 99 percent”"
        head = "<table><thead><tr><th>Original words</th><th>Reference</th></tr></thead><tbody>"
        row = "<tr><td>%s</td><td>source: r.md</td></tr>"
        wrong = ["grew by 99 percent"]
        for text in (head + row % good + (row % bad).replace("</td><td>", "</td>\n<td>") + "</tbody></table>",
                     head + "<tr><td>%s<td>source: r.md<tr><td>%s<td>source: r.md</table>" % (good, bad),
                     head + row % ("<p>%s</p>" % good) + row % ("<ul><li>%s</li></ul>" % bad) + "</tbody></table>",
                     "<ul><li>%s source: r.md</li><li>%s\n<ul><li>detail</li></ul>\nsource: r.md</li></ul>" % (good, bad),
                     "<p>%s source: r.md<br>%s<br>source: r.md</p>" % (good, bad),
                     "<p>%s source: r.md</p><blockquote><p>%s</p><footer>source: r.md</footer></blockquote>" % (good, bad),
                     "<p>%s source: r.md</p><figure><p>%s</p><figcaption>source: r.md</figcaption></figure>" % (good, bad),
                     "<ul><li><p>%s</p><p>source: r.md</p></li><li><p>%s</p><p>source: r.md</p></li></ul>" % (good, bad),
                     "<div>source: r.md %s</div><div>source: r.md\n%s\nmore words</div>" % (good, bad)):
            self.assertEqual(self.html(text), (1, 2, wrong), text)
            self.assertEqual(self.html(text.replace("99", "12")), (0, 2, []), text)

    def test_quotes_that_cannot_be_tied_are_named(self):
        self.write("sources/r.md", "Revenue grew by 12 percent last year.")
        good = "“grew by 12 percent” source: r.md"
        for name, text, loose in (
                ("a.html", "<p>%s</p><section><p>“never said”</p></section><section>source: r.md</section>", ["never said"]),
                ("a.html", "<p>%s</p><table><tr><th>Original words</th></tr><tr><td>“never said”</td></tr></table>", ["never said"]),
                ("a.md", "%s\n\n> “never said”\n>\n> source: r.md\n", ["never said"]),
                ("a.html", "<p>%s</p><p>the “related” practice</p><p>plain</p>", []),
                ("a.md", "%s\n\nthe “related” practice\n", [])):
            path = self.write(name, text % good)
            code, data = run_json(check_quotes, [path, "--sources-dir", self.dir + "/sources"])
            self.assertEqual((code, data["quotes_checked"]), (0, 1), text)
            self.assertEqual([f["quote"] for f in data["not_checked"]], loose, text)
            self.assertEqual("never said" in run_main(check_quotes, [path, "--sources-dir", self.dir + "/sources"])[1],
                             bool(loose))

    def test_quotes_of_a_block_with_two_sources_are_named(self):
        self.write("sources/r.md", "Revenue grew by 12 percent last year.")
        self.write("sources/s.md", "Costs fell by 5 percent.")
        first, second = "“grew by 12 percent”", "“Revenue grew”"  # the second is claimed for s.md, but stands in r.md
        row = "<tr><td>%s, %s</td><td>source: r.md; source: s.md</td></tr>" % (first, second)
        for name, text in (
                ("a.html", "<ul><li><p>source: r.md %s</p><p>%s source: s.md</p></li></ul>" % (first, second)),
                ("a.html", "<p>%s source: r.md; %s source: s.md</p>" % (first, second)),
                ("a.html", "<table><tr><th>Original words</th><th>Reference</th></tr>%s</table>" % row),
                ("a.md", "- source: r.md, %s; %s source: s.md\n" % (first, second))):
            path = self.write(name, text)
            code, data = run_json(check_quotes, [path, "--sources-dir", self.dir + "/sources"])
            self.assertEqual((code, data["status"], data["quotes_checked"]), (1, "NOT RUN", 0), text)
            self.assertEqual(len(data["not_checked"]), 2, text)

    def test_the_same_source_named_twice_is_one_source(self):
        text = "<li>“grew by 12 percent” source: r.md#p1<br>“%s” source: r.md#p2</li>"
        self.assertEqual(self.html(text % "last year"), (0, 2, []))
        self.assertEqual(self.html(text % "next year"), (1, 2, ["next year"]))

    def test_html_script_text_is_no_record(self):
        self.assertEqual(self.html("<script>var a = \"x\"; // source: r.md</script><p>“grew by 12 percent” source: r.md</p>"),
                         (0, 1, []))

    def test_report_file_can_be_checked_too(self):
        rep = self.write("report.md", '> “by 12 percent in 2023” — source: a.md\n')
        code, data = run_json(check_quotes, [rep, "--sources-dir", self.dir + "/sources"])
        self.assertEqual(code, 0)

    def test_text_output_and_help(self):
        led = self.ledger('- quote: "nope nope" | source: a.md\n')
        code, text = run_main(check_quotes, [led, "--sources-dir", self.dir + "/sources"])
        self.assertEqual(code, 1)
        self.assertIn("quote-not-found", text)
        code, text = run_main(check_quotes, ["--help"])
        self.assertEqual(code, 0)
        self.assertIn("--sources-dir", text)


if __name__ == "__main__":
    unittest.main()
