import tempfile
import unittest
from pathlib import Path
from scripts.catalog import Coffee
from scripts.sources import HelloGitHub, index, parse


class SourcesTest(unittest.TestCase):
    #= openspec/specs/weekly-pipeline/spec.md#requirement-attribution
    ## The index MUST count a creator once per repository across issues and platforms.
    def test_overlap(self):
        path = next(Coffee().discover()).projects[0].lower()
        def fetch(url):
            if url.endswith("README.md"):
                return "/content/HelloGitHub1.md /content/HelloGitHub2.md"
            n = url[-4]
            return f"# 《HelloGitHub》第 {n} 期\n1、[test](https://github.com/{path})"
        with tempfile.TemporaryDirectory() as folder:
            source = HelloGitHub(Path(folder))
            source.sync(fetch)
            source.sync(fetch)
            creators = index(Coffee(), source)[path]
            self.assertEqual(len(creators), 2)
            self.assertEqual(len(creators["hellogithub"]), 2)
        with self.assertRaises(ValueError):
            parse(1, "# HelloGitHub 第1期\n1、[test](https://invalid.test/foo/bar)")
