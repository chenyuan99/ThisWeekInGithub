"""Offline integration checks with the weekly Duvet config and synthetic citations."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from scripts.check_coverage import ROOT, check


SPEC = "openspec/specs/weekly-pipeline/spec.md"
BASELINE = ".duvet/requirements.jsonl"
CHECKER = ROOT / "scripts/vendor/check_requirements.py"
FIRST = "The importer MUST reject blank identifiers."
SECOND = "The index SHALL group entries by creator."


class WeeklyTraceability(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for path in (".duvet", "scripts", "tests", str(Path(SPEC).parent)):
            (self.root / path).mkdir(parents=True)
        shutil.copy(ROOT / ".duvet/config.toml", self.root / ".duvet")
        rows = [
            [SPEC + "#requirement-import", "Requirement: Import", "MUST", FIRST],
            [SPEC + "#requirement-index", "Requirement: Index", "MUST", SECOND],
        ]
        (self.root / BASELINE).write_text("".join(json.dumps(row) + "\n" for row in rows))

    def fixture(self, first=FIRST, omit=None):
        (self.root / SPEC).write_text(
            f"# Example\n\n## Requirements\n\n### Requirement: Import\n\n{first}\n\n"
            f"### Requirement: Index\n\n{SECOND}\n"
        )
        for role in ("scripts", "tests"):
            citations = f"#= {SPEC}#requirement-index\n## {SECOND}\n"
            if role != omit:
                citations += f"#= {SPEC}#requirement-import\n## {first}\n"
            (self.root / role / "sample.py").write_text(citations)

    def command(self, expected, *args):
        result = subprocess.run(args, cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stderr

    def extract(self, expected):
        return self.command(expected, sys.executable, "-I", CHECKER, "--baseline", BASELINE)

    def report(self, expected):
        self.command(expected, "duvet", "report", "--ci", "--require-citations", "--require-tests")
        return json.loads((self.root / ".duvet/reports/report.json").read_text())["statuses"]

    def test_lowercase_in_body_and_both_quotes(self):
        self.fixture(FIRST.replace("MUST", "must"))
        self.assertEqual(len(self.report(0)), 1)
        findings = self.extract(1)
        self.assertIn("body needs uppercase MUST or SHALL", findings)
        self.assertIn("lost or changed", findings)
        self.assertIn("#requirement-import", findings)

    def test_replacement_with_equal_count_and_stale_output(self):
        self.fixture()
        self.extract(0)
        check(self.report(0), 2)
        # Leave the passing report and generated TOML in place.
        self.fixture("The importer MUST reject duplicate identifiers.")
        findings = self.extract(1)
        self.assertIn("matched Duvet quotes: 2", findings)
        self.assertIn("lost or changed", findings)
        self.assertIn(FIRST, findings)
        self.assertIn("new or changed", findings)

    def test_missing_role(self):
        for role in ("scripts", "tests"):
            with self.subTest(role=role):
                self.fixture(omit=role)
                self.extract(0)
                statuses = self.report(1)
                with self.assertRaisesRegex(ValueError, "needs implementation and test"):
                    check(statuses, 2)
