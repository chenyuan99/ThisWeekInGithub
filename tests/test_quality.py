import unittest
from scripts.quality import review, snapshot, validate


class Publication(unittest.TestCase):
    def test_current_data(self):
        validate()

    #= openspec/specs/weekly-pipeline/spec.md#requirement-review
    ## The publisher MUST reject elevated editorial claims without evidence.
    def test_evidence(self):
        record = dict(status="verified", reviewer="editor", reviewedOn="2025-01-01",
                      evidence="https://example.org/notes")
        review({})
        review(record)
        for key in ("reviewer", "reviewedOn", "evidence"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                review({**record, key: ""})
        for change in (dict(status="tested"), dict(status="approved"),
                       dict(evidence="javascript:alert(1)"), dict(reviewedOn="2999-01-01")):
            with self.assertRaises(ValueError):
                review({**record, **change})
        review(dict(record, status="tested", testRecord="Built tag v1 on Linux and ran demo successfully"))

    def test_metrics(self):
        row = dict(repository="Owner/repo", stars=0, forks=2, openIssues=1, contributors=None)
        snapshot({"owner/repo": row})
        for invalid in ({}, {"owner/repo": {"unavailable": True}},
                        {"owner/repo": dict(row, stars=-1)}):
            with self.assertRaises(ValueError):
                snapshot(invalid)
