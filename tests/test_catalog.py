import unittest
from scripts.catalog import Coffee, Edition, canonical, editions


class CatalogTest(unittest.TestCase):
    #= openspec/specs/weekly-pipeline/spec.md#requirement-identity
    ## The pipeline MUST identify each edition by creator and issue and normalize repository paths case-insensitively.
    def test_identity(self):
        first = next(Coffee().discover())
        other = Edition("hellogithub", first.number,
                        f"https://hellogithub.com/periodical/volume/{first.number}", first.projects)
        self.assertNotEqual(first.key, other.key)
        self.assertEqual(canonical("Org/Repo"), canonical("org/repo"))
        with self.assertRaises(ValueError):
            list(editions(Coffee(), Coffee()))
        for invalid in ("../no", "org/..", "org/a/b", "org/a?b"):
            with self.assertRaises(ValueError):
                canonical(invalid)
