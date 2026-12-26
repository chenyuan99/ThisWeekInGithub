import json
import tempfile
import unittest
from pathlib import Path

from scripts.sync_weekly import FEED, RAW, SITE, entries, project_refs, sync


def atom(*numbers):
    # Mirrors itcoffee66/githubweekly/assets/feed.xml: content is external.
    items = "".join(f"""
        <entry>
          <title>GitHub一周热点第{n}期</title>
          <link href="{SITE}/{n}.html" rel="alternate" type="text/html"/>
          <published>2026-12-18T16:00:00Z</published>
          <updated>2026-12-20T00:00:00Z</updated>
          <content type="text/html" src="{SITE}/{n}.html"/>
          <summary>本期精选 &amp; 更多</summary>
        </entry>""" for n in numbers)
    return f'<feed xmlns="http://www.w3.org/2005/Atom">{items}</feed>'


MARKDOWN = """
- 官网链接：https://github.com/Org/First
- 链接：[Other](https://github.com/Org/Other)
- GitHub 链接：<https://github.com/org/FIRST>
- GitHub：https://github.com/Org/Third.git
- 链接：https://github.com.evil.invalid/Other/Repo
- 官网链接：https://example.com
See [context](https://github.com/Org/Unrelated) for details.
"""


class FeedTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "issues.json"
        self.issue = dict(number=141, date="2026-12-12", title="本地标题",
                          projects=["org/Existing"], source="https://www.bilibili.com/video/xyz/")
        self.original = json.dumps([self.issue])
        self.path.write_text(self.original)

    def test_atom_idempotence_and_editorial_preservation(self):
        sync(self.path, {FEED: atom(142, 141, 142), f"{RAW}/142.md": MARKDOWN}.__getitem__)
        result = self.path.read_text()
        latest, prior = json.loads(result)
        self.assertEqual(prior, dict(self.issue, source=f"{SITE}/141.html"))
        self.assertEqual(latest, dict(number=142, date="2026-12-19", title="First、Other、Third",
                                      projects=["Org/First", "Org/Other", "Org/Third"],
                                      source=f"{SITE}/142.html"))
        sync(self.path, {FEED: atom(141, 142)}.__getitem__)
        self.assertEqual(self.path.read_text(), result)

    def test_article_replaces_youtube_citation_only(self):
        issue = dict(self.issue, source="https://www.youtube.com/watch?v=sc-jtlUkm-8", number=143)
        self.path.write_text(json.dumps([issue]))
        sync(self.path, {FEED: atom(143)}.__getitem__)
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")),
                         [dict(issue, source=f"{SITE}/143.html")])

    def test_rss_date(self):
        rss = f"""<rss><channel><item>
          <link>{SITE}/142.html</link><pubDate>Fri, 18 Dec 2026 16:00:00 GMT</pubDate>
        </item></channel></rss>"""
        self.assertEqual(list(entries(rss)), [(142, "2026-12-19")])

    def test_missing_projects_only(self):
        self.path.write_text(json.dumps([dict(self.issue, projects=[])]))
        sync(self.path, {FEED: atom(141), f"{RAW}/141.md": MARKDOWN}.__getitem__)
        updated = json.loads(self.path.read_text())[0]
        self.assertEqual(updated["projects"], project_refs(MARKDOWN))
        self.assertEqual(updated["title"], self.issue["title"])

    def test_rejects_untrusted_or_mismatched_feed(self):
        for feed in [atom(), "<!DOCTYPE feed>" + atom(142),
                     atom(142).replace(SITE, "https://example.com"),
                     atom(142).replace("第142期", "第145期")]:
            with self.subTest(feed=feed), self.assertRaises(ValueError):
                sync(self.path, {FEED: feed}.__getitem__)
            self.assertEqual(self.path.read_text(), self.original)

    def test_incomplete_batches_do_not_replace_archive(self):
        with self.assertRaises(ValueError):
            sync(self.path, {FEED: atom(141, 142, 143), f"{RAW}/142.md": MARKDOWN,
                             f"{RAW}/143.md": "No recognized project links"}.__getitem__)
        self.assertEqual(self.path.read_text(), self.original)
