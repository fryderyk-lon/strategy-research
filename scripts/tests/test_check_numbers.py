import json
import unittest

from helpers import TempDirMixin, run_json, run_main
import check_numbers


def numbers_file(items, sums=None):
    return json.dumps({"numbers": items, "sums": sums or []})


class RecomputeTests(TempDirMixin, unittest.TestCase):
    def run_nums(self, items, sums=None, extra=None, report=None):
        path = self.write("numbers.json", numbers_file(items, sums))
        argv = ["--numbers", path] + (extra or [])
        if report is not None:
            argv.append(self.write("report.md", report))
        return run_json(check_numbers, argv)

    def test_formula_matches_claimed_value(self):
        code, data = self.run_nums([
            {"id": "size", "value": 120.0, "inputs": {"users": 1000, "arpu": 0.12}, "formula": "users*arpu"}])
        self.assertEqual(code, 0)
        self.assertEqual(data["findings"], [])

    def test_formula_mismatch_reported(self):
        code, data = self.run_nums([
            {"id": "size", "value": 130, "inputs": {"a": 10, "b": 12}, "formula": "a*b"}])
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "recompute-mismatch")

    def test_claimed_decimals_set_the_rounding_allowance(self):
        ok = [{"id": "x", "value": 3.33, "formula": "10/3"}]
        bad = [{"id": "x", "value": 3.2, "formula": "10/3"}]
        self.assertEqual(self.run_nums(ok)[0], 0)
        self.assertEqual(self.run_nums(bad)[0], 1)
        self.assertEqual(self.run_nums(bad, extra=["--tolerance", "0.15"])[0], 0)

    def test_items_can_use_other_items_in_any_order(self):
        code, data = self.run_nums([
            {"id": "total", "value": 30, "formula": "a+b"},
            {"id": "a", "value": 10},
            {"id": "b", "value": 20}])
        self.assertEqual(code, 0)

    def test_unknown_name_cycle_and_bad_formula_are_findings_not_crashes(self):
        for item in ({"id": "x", "value": 1, "formula": "y+1"},
                     {"id": "x", "value": 1, "formula": "__import__('os')"},
                     {"id": "x", "value": 1, "formula": "1/0"},
                     {"id": "x", "value": 1, "formula": "x+1"}):
            code, data = self.run_nums([item])
            self.assertEqual(code, 1, item)
            self.assertEqual(data["findings"][0]["kind"], "cannot-compute")

    def test_functions_sum_min_max_round(self):
        code, _ = self.run_nums([
            {"id": "s", "value": 6, "formula": "sum([1,2,3])"},
            {"id": "m", "value": 3, "formula": "max(1,3)"},
            {"id": "r", "value": 2.5, "formula": "round(2.46, 1)"}])
        self.assertEqual(code, 0)

    def test_csv_input(self):
        path = self.write("n.csv",
                          "id,value,unit,formula,inputs,labels\n"
                          "size,120,USD million,a*b,a=10;b=12,market size\n")
        rep = self.write("r.md", "The market size is about $120 million.\n")
        code, data = run_json(check_numbers, ["--numbers", path, rep])
        self.assertEqual(code, 0)
        self.assertEqual(data["report_matches"], 1)

    def test_explicit_sum_check(self):
        items = [{"id": "a", "value": 10}, {"id": "b", "value": 20}, {"id": "t", "value": 31}]
        sums = [{"total": "t", "parts": ["a", "b"]}]
        code, data = self.run_nums(items, sums)
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "sum-mismatch")
        self.assertEqual(self.run_nums(items, sums, extra=["--tolerance", "1"])[0], 0)


class ReportTests(TempDirMixin, unittest.TestCase):
    ITEMS = [{"id": "size", "value": 120.0, "unit": "USD million", "labels": ["market size"]}]

    def check(self, report, items=None, extra=None, name="report.md"):
        n = self.write("numbers.json", numbers_file(items or self.ITEMS))
        r = self.write(name, report)
        return run_json(check_numbers, ["--numbers", n, r] + (extra or []))

    def test_same_number_in_summary_and_table_passes(self):
        code, data = self.check("Summary: market size is $120.0 million.\n\n| Measure | Value |\n|---|---|\n| Market size | 120 |\n")
        self.assertEqual(code, 0)
        self.assertEqual(data["report_matches"], 2)

    def test_different_number_in_body_is_reported_with_line(self):
        code, data = self.check("Summary: market size is $120 million.\n\nBody: market size $112 million.\n")
        self.assertEqual(code, 1)
        f = data["findings"][0]
        self.assertEqual(f["kind"], "report-mismatch")
        self.assertEqual(f["line"], 3)

    def test_coarser_rounding_in_the_report_is_accepted(self):
        items = [{"id": "x", "value": 12.34, "labels": ["share"]}]
        self.assertEqual(self.check("share was 12.3 here", items)[0], 0)
        self.assertEqual(self.check("share was 12.4 here", items)[0], 1)

    def test_thousands_separator_and_year_are_not_confused(self):
        items = [{"id": "x", "value": 1234.5, "labels": ["revenue"]}]
        self.assertEqual(self.check("revenue in 2024 (2024年): 1,234.5", items)[0], 0)

    def test_pattern_gives_precise_control(self):
        items = [{"id": "x", "value": 7, "patterns": ["Q3 count=(\\d+)"]}]
        self.assertEqual(self.check("Q3 count=7 and Q3 count=8", items)[0], 1)

    def test_label_not_found_is_a_finding_unless_allowed(self):
        code, data = self.check("nothing relevant here")
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "label-not-found")
        self.assertEqual(data["status"], "FAIL")
        code, data = self.check("nothing relevant here", extra=["--allow-missing"])
        self.assertEqual(code, 0)
        self.assertEqual(data["status"], "NOT CHECKED")
        self.assertFalse(data["passed"])
        self.assertTrue(any("market size" in n for n in data["notes"]))
        code, text = run_main(check_numbers, ["--numbers", self.dir + "/numbers.json", self.dir + "/report.md",
                                              "--allow-missing"])
        self.assertIn("NOT CHECKED", text)
        self.assertNotIn("PASS", text)

    def test_item_matched_in_one_of_two_reports_is_not_missing(self):
        n = self.write("n.json", numbers_file([{"id": "x", "value": 5, "labels": ["alpha"]}]))
        a = self.write("a.md", "alpha 5")
        b = self.write("b.md", "other words")
        code, data = run_json(check_numbers, ["--numbers", n, a, b])
        self.assertEqual(code, 0)

    def test_item_without_value_is_compared_with_its_recomputed_result(self):
        items = [{"id": "cagr", "formula": "(2/1)**(1/3)-1", "labels": ["compound growth"]}]
        code, data = self.check("compound growth 99%", items)
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "report-mismatch")
        self.assertEqual(self.check("compound growth 0.26", items)[0], 0)

    def test_malformed_numbers_files_exit_2_not_a_traceback(self):
        r = self.write("rep.md", "a 1")
        for text in ['[1,2]', '{"numbers":[{"id":"x","value":"abc","labels":["a"]}]}',
                     '{"numbers":[{"id":"x","value":1}],"sums":[{"parts":["x"]}]}',
                     '{"numbers":"x"}', '{"numbers":[{"id":"x","value":1,"patterns":["("]}]}',
                     '{"numbers":[{"id":"x","inputs":[1]}]}']:
            n = self.write("bad.json", text)
            code, out = run_main(check_numbers, ["--numbers", n, r])
            self.assertEqual(code, 2, text)
            self.assertNotIn("Traceback", out)

    def test_html_report_text_and_cells(self):
        html = "<p>Market size $120 million</p><table><tr><td>Market size</td><td>99</td></tr></table>"
        code, data = self.check(html, name="report.html")
        self.assertEqual(code, 1)
        self.assertEqual(len(data["findings"]), 1)

    def test_code_fences_are_skipped(self):
        code, data = self.check("```\nmarket size 5\n```\n", extra=["--allow-missing"])
        self.assertEqual(code, 0)
        self.assertEqual(data["report_matches"], 0)


class TableSumTests(TempDirMixin, unittest.TestCase):
    def run_report(self, text, name="r.md", extra=None):
        p = self.write(name, text)
        return run_json(check_numbers, [p] + (extra or []))

    def test_column_total_that_adds_up_passes(self):
        code, data = self.run_report("| Region | Sales |\n|---|---|\n| East | 10 |\n| North | 20.5 |\n| Total | 30.5 |\n")
        self.assertEqual(code, 0)
        self.assertEqual(data["tables_checked"], 1)

    def test_column_total_that_does_not_add_up_is_reported(self):
        code, data = self.run_report("| 地区 | 销量 |\n|---|---|\n| 华东 | 10 |\n| 华北 | 20 |\n| 合计 | 31 |\n")
        self.assertEqual(code, 1)
        self.assertEqual(data["findings"][0]["kind"], "table-sum-mismatch")

    def test_rounding_gap_needs_the_tolerance_argument(self):
        text = "| 项 | 占比 |\n|---|---|\n| a | 33.3 |\n| b | 33.3 |\n| c | 33.3 |\n| Total | 100.0 |\n"
        self.assertEqual(self.run_report(text)[0], 1)
        self.assertEqual(self.run_report(text, extra=["--tolerance", "0.15"])[0], 0)

    def test_row_total_column(self):
        text = "| Region | Q1 | Q2 | Total |\n|---|---|---|---|\n| East | 1 | 2 | 3 |\n| North | 4 | 5 | 10 |\n"
        code, data = self.run_report(text)
        self.assertEqual(code, 1)
        self.assertEqual(len(data["findings"]), 1)

    def test_html_table(self):
        html = ("<table><tr><th>x</th><th>v</th></tr><tr><td>a</td><td>1</td></tr>"
                "<tr><td>b</td><td>2</td></tr><tr><td>Total</td><td>4</td></tr></table>")
        code, data = self.run_report(html, name="r.html")
        self.assertEqual(code, 1)

    def test_help_and_usage_error(self):
        code, text = run_main(check_numbers, ["--help"])
        self.assertEqual(code, 0)
        self.assertIn("--tolerance", text)
        code, _ = run_main(check_numbers, [])
        self.assertEqual(code, 2)


class EnglishNumberTests(TempDirMixin, unittest.TestCase):
    def check(self, value, unit, report):
        n = self.write("n.json", numbers_file([{"id": "x", "value": value, "unit": unit, "labels": ["market size"]}]))
        return run_json(check_numbers, ["--numbers", n, self.write("r.md", report)])[0]

    def test_the_same_amount_written_in_other_scales(self):
        for text in ["$1.2 billion", "$1,200 million", "US$1.2bn", "1.2bn", "1.2 billion dollars"]:
            self.assertEqual(self.check(1.2, "USD billion", "Market size: %s." % text), 0, text)
            self.assertEqual(self.check(1200, "USD million", "Market size: %s." % text), 0, text)

    def test_near_misses(self):
        for text in ["$1.3 billion", "$1.2 million", "$1,200 billion", "€1.2 billion"]:
            self.assertEqual(self.check(1.2, "USD billion", "Market size: %s." % text), 1, text)

    def test_unit_words(self):
        self.assertEqual(self.check(40, "stores", "Market size: 40 stores."), 0)
        self.assertEqual(self.check(40, "stores", "Market size: 40 new outlets-to-be."), 0)
        self.assertEqual(self.check(40, "stores", "Market size: 40 hours."), 1)
        self.assertEqual(self.check(12, "percentage points", "Market size: 12%."), 1)
        self.assertEqual(self.check(15, "percent", "Market size: 15%."), 0)
        self.assertEqual(self.check(120, "million users", "Market size: 120 million users."), 0)

    def test_years_codes_ordinals_and_dates_are_passed_over(self):
        for text in ["in 2025: 40", "FY2025 was 40", "in Q3 reached 40", "for the 3rd time 40",
                     "on 5 January 2025 stood at 40"]:
            self.assertEqual(self.check(40, "", "Market size %s." % text), 0, text)

    def test_table_with_mixed_scales(self):
        table = ("| Part | Revenue |\n|---|---|\n| a | $800 million |\n| b | $1.2 billion |\n"
                 "| Total | $%s billion |\n")
        for total, code in (("2", 0), ("3", 1)):
            path = self.write("r.md", table % total)
            self.assertEqual(run_json(check_numbers, [path])[0], code, total)


if __name__ == "__main__":
    unittest.main()
