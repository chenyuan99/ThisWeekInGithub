import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from PIL import Image
from scripts.catalog import read, save
from scripts.icons import candidates, discover, find, normalize, select_issues

SHA = "a" * 40


def blob(path, **changes):
    return {**dict(path=path, mode="100644", size=2000), **changes}


def png(size=(256, 256)):
    buf = io.BytesIO()
    Image.new("RGB", size, "red").save(buf, "PNG")
    return buf.getvalue()


class Icons(unittest.TestCase):
    def test_only_new_and_latest(self):
        issues = [{"number": n} for n in (145, 144, 143, 142)]
        self.assertEqual(select_issues(issues, issues[2:]), issues[:2])
        self.assertEqual(select_issues(issues, issues), issues[:1])

    def test_rank_and_restrict_paths(self):
        tree = [blob("web/favicon.png"), blob("icons/128x128.png"),
                blob("assets/logo.png"), blob("icon.png", mode="120000"),
                blob("../icon.png"), blob("examples/icon.png"), blob("assets/banner.png"),
                blob("http://other/icon.png"), blob("large/icon.png", size=3_000_000)]
        self.assertEqual(candidates(tree, "app"),
                         ["icons/128x128.png", "assets/logo.png", "web/favicon.png"])

    def test_fallback_and_pinning(self):
        tree = [blob("icon.png"), blob("logo.png"), blob("docs/favicon.png")]
        def fetch(url, *args):
            if url.endswith("commits/HEAD"):
                return SHA.encode()
            self.assertIn(SHA, url)
            if "recursive" in url:
                return json.dumps(dict(tree=tree)).encode()
            if url.endswith("/icon.png"):
                raise OSError()
            if url.endswith("/logo.png"):
                return png((450, 120))
            self.assertEqual(url, f"https://raw.githubusercontent.com/org/app/{SHA}/docs/favicon.png")
            return png()
        data, source = find("org/app", fetch)
        self.assertEqual(source, f"https://github.com/org/app/blob/{SHA}/docs/favicon.png")
        self.assertEqual(Image.open(io.BytesIO(data)).size, (128, 128))
        for content in (b"<svg/>", png((12, 12)), png((2049, 2049))):
            with self.assertRaises((OSError, ValueError)):
                normalize(content)

    #= openspec/specs/weekly-pipeline/spec.md#requirement-icons
    ## Discovery MUST preserve curated artwork and keep missing images optional.
    def test_weekly(self):
        calls = []
        def lookup(repo, **kwargs):
            calls.append(repo)
            if repo == "org/unavailable":
                raise TimeoutError()
            if repo == "org/banner":
                return None
            return png((64, 64)), f"https://github.com/{repo}/blob/{SHA}/icon.png"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            save(root / "data/projects.json", {"Org/A": {"icon": "chosen.png"}, "org/b": {"logo": "custom"}})
            manifest = root / "data/icons.json"
            save(manifest, {})
            issues = [{"projects": ["org/a", "org/B", "org/unavailable", "org/banner", "Org/C", "org/c"]}]
            with redirect_stdout(io.StringIO()) as log:
                discover(issues, root, lookup)
            self.assertIn("TimeoutError", log.getvalue())
            self.assertEqual(calls, ["org/unavailable", "org/banner", "org/c"])
            saved = read(manifest)
            self.assertEqual(list(saved), ["org/c"])
            self.assertTrue((root / "dist/icons" / saved["org/c"]["icon"]).is_file())
            discover([{"projects": ["org/C"]}], root, lookup)
            self.assertEqual(len(calls), 3)
            self.assertEqual(read(manifest), saved)
