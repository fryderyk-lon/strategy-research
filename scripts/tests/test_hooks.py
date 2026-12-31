import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
PROGRESS = """# Progress
Plugin: strategy-research
Status: {state}
Current step: writing the sample
Waiting for: Sample

| Step | State | Date | User's words |
|---|---|---|---|
| Sample | {sample} | | {words} |
"""


class Hooks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.project = self.root / "research-projects" / "2027-01-01-test"
        self.project.mkdir(parents=True)
        self.write()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, sample="awaiting confirmation", words="", state="in progress"):
        (self.project / "progress.md").write_text(PROGRESS.format(sample=sample, words=words, state=state), encoding="utf-8")

    def run_hook(self, name, payload, *args):
        payload.setdefault("cwd", str(self.root))
        done = subprocess.run([sys.executable, str(SCRIPTS / name), *args], input=json.dumps(payload),
                              capture_output=True, text=True, env={"PYTHONUTF8": "1"})
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def gate(self, tool, **tool_input):
        return "deny" in self.run_hook("gate.py", {"tool_name": tool, "tool_input": tool_input})

    def test_blocks_until_confirmed_with_words(self):
        target = str(self.project / "final" / "report.html")
        self.assertTrue(self.gate("Write", file_path=target))
        self.write("confirmed")
        self.assertTrue(self.gate("Write", file_path=target))
        self.write("confirmed", "“Yes, write it all”")
        self.assertFalse(self.gate("Write", file_path=target))
        self.write("skipped", "“Skip the sample”")
        self.assertFalse(self.gate("Edit", file_path=target))
        self.write("needs update", "“Fine”")
        self.assertTrue(self.gate("Write", file_path=target))

    def test_leaves_other_files_alone(self):
        self.assertFalse(self.gate("Write", file_path=str(self.project / "sample" / "section.html")))
        self.assertFalse(self.gate("Write", file_path=str(self.root / "final" / "a.md")))

    def test_bash(self):
        self.assertTrue(self.gate("Bash", command=f"cp a.html '{self.project}/final/a.html'"))
        self.assertTrue(self.gate("Bash", command=f"cd '{self.project}' && echo x > final/a.html"))
        self.assertTrue(self.gate("Bash", command="mkdir -p research-projects/2027-01-01-test/final"))
        self.assertFalse(self.gate("Bash", command=f"ls '{self.project}/final'"))
        self.assertFalse(self.gate("Bash", command="echo final"))

    def test_reminder(self):
        out = self.run_hook("remind.py", {})
        self.assertIn("waiting for Sample", out)
        self.assertIn("read progress.md", self.run_hook("remind.py", {}, "--reread"))
        self.assertIn("writing the sample", self.run_hook("remind.py", {"cwd": str(self.project)}))
        self.write(state="done")
        self.assertEqual("", self.run_hook("remind.py", {}))

    def test_other_progress_files_are_ignored(self):
        (self.project / "progress.md").write_text("# Progress\nStatus: in progress\n", encoding="utf-8")
        self.assertEqual("", self.run_hook("remind.py", {}))
        self.assertFalse(self.gate("Write", file_path=str(self.project / "final" / "a.md")))

    def test_bash_targets(self):
        inside = {"cwd": str(self.project / "final")}
        there = {"cwd": str(self.project)}

        def bash(command, where):
            return "deny" in self.run_hook("gate.py", dict(where, tool_name="Bash", tool_input={"command": command}))

        for command, where in [
            ("printf x > report.md", inside), ("printf x > final/report.md", there), ("cat a | tee final/a.md", there),
            ("cp sample/a.html final/ 2>/dev/null", there), ("sed -i '' 's/a/b/' final/a.md", there),
            ("cat > final/a.md <<'EOF'\nit's > x\nEOF", there), ("pandoc a.md -o final/a.docx", there),
            ("python3 -c \"open('final/a.md','w').write('x')\"", there), ("cd final\necho x >> a.md", there),
            ("(cd sample && pwd) && printf x > final/report.md", there),
            ("python3 -c \"from pathlib import Path; Path('report.md').write_text('x')\"", inside),
        ]:
            self.assertTrue(bash(command, where), command)
        for command, where in [
            ("ls final && pwd", there), ("cp final/report.md archive/report.md", there), ("ls 2>&1", inside),
            ("cat final/a.md > archive/a.md", there), ("grep -o x final/a.md", there), ("python3 check.py final/a.md", there),
            ("cat > sample/a.md <<'EOF'\nfinal > final/a.md\nEOF", there), ("cp report.md ../archive/", inside),
            ("python3 -c \"import shutil; shutil.copyfile('final/report.md', 'archive/report.md')\"", there),
        ]:
            self.assertFalse(bash(command, where), command)
        self.assertFalse(self.gate("Write", file_path=str(self.project / "final" / ".." / "sample" / "a.md")))

    def test_a_file_that_got_past_the_gate_is_reported(self):
        import os
        self.assertEqual("", self.run_hook("after_write.py", {}))
        (self.project / "final").mkdir()
        (self.project / "final" / "report.md").write_text("x", encoding="utf-8")
        os.utime(self.project / "progress.md", (1, 1))
        self.assertIn("report.md", self.run_hook("after_write.py", {}))
        self.write("skipped", "“Skip the sample”")
        os.utime(self.project / "progress.md", (1, 1))
        self.assertEqual("", self.run_hook("after_write.py", {}))
        self.write()  # reopened later: the old text is no new file
        future = (self.project / "final" / "report.md").stat().st_ctime + 5
        os.utime(self.project / "progress.md", (future, future))
        self.assertEqual("", self.run_hook("after_write.py", {}))

    def test_reminder_keeps_the_detail_of_the_field(self):
        path = self.project / "progress.md"
        path.write_text(path.read_text(encoding="utf-8").replace("Waiting for: Sample", "Waiting for: the comparison table in section 2"), encoding="utf-8")
        self.assertIn("the comparison table in section 2", self.run_hook("remind.py", {}))

    def test_names_without_regard_to_case_and_full_width_colon(self):
        (self.project / "progress.md").write_text(
            "# Progress\nplugin： Strategy-Research\nSTATUS： In Progress\nWaiting for: None\n\n"
            "| Step | State | Date | User's words |\n|---|---|---|---|\n| sample | Confirmed | | \"ok\" |\n",
            encoding="utf-8")
        self.assertFalse(self.gate("Write", file_path=str(self.project / "final" / "a.md")))
        self.assertIn("waiting for none", self.run_hook("remind.py", {}))

    def test_bad_input_does_not_stop_work(self):
        for name in ("gate.py", "remind.py", "after_write.py"):
            done = subprocess.run([sys.executable, str(SCRIPTS / name)], input="{", capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_reminder_puts_current_project_first(self):
        import os
        for n in range(4):
            other = self.root / "research-projects" / f"other-{n}"
            other.mkdir()
            (other / "progress.md").write_text(PROGRESS.format(sample="awaiting confirmation", words="", state="in progress"), encoding="utf-8")
        os.utime(self.project / "progress.md", (1, 1))
        out = self.run_hook("remind.py", {"cwd": str(self.project)})
        self.assertIn("2027-01-01-test", out.splitlines()[1])
        self.assertIn("2 more", out)

    def test_reminder_drops_an_answered_step(self):
        self.write("confirmed", "“Fine”")
        self.assertIn("waiting for none", self.run_hook("remind.py", {}))


if __name__ == "__main__":
    unittest.main()
