import tempfile
import unittest
from datetime import date
from pathlib import Path
from scripts.snapshot import collect, contributors


class SnapshotTest(unittest.TestCase):
    #= openspec/specs/weekly-pipeline/spec.md#requirement-history
    ## The collector MUST preserve an existing dated snapshot and reject incomplete runs during outages.
    def test_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            refs = ["Org/One", "org/one"]
            day = date(2026, 12, 12)
            fetch = lambda paths: [(p, {"repository": p, "stars": 23}) for p in paths]
            collect(refs, day, directory, fetch, lambda p: 12)
            collect(refs, day, directory, self.fail, self.fail)
            collect(refs, day.replace(day=13), directory, fetch, self.fail)
            with self.assertRaises(ValueError):
                collect(refs, day.replace(day=14), directory, lambda p: [], self.fail)
            self.assertEqual(len(list(directory.glob("*.json"))), 2)

    def test_pagination(self):
        self.assertEqual(81, contributors("org/repo", lambda _: (
            [{}], {"Link": '<https://api.github.com/x?per_page=1&page=81>; rel="last"'})))
