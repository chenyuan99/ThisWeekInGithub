import json
import unittest
from scripts.videos import MID, bilibili, from_articles, reconcile, youtube


class VideoTest(unittest.TestCase):
    #= openspec/specs/weekly-pipeline/spec.md#requirement-video
    ## Discovery MUST preserve curated identifiers and reject conflicting episode matches.
    def test_conflicts_and_reposts(self):
        old = [{"number": 101, "youtube": "a"*11}]
        raw = [("youtube", "Github一周热点101期", "b"*11),
               ("youtube", "Github一周热点102期", "a"*11),
               ("bilibili", "Github一周热点101期", "BV1234567890"),
               ("youtube", "unrelated 2026", "c"*11)]
        new = reconcile(old, raw)
        self.assertEqual(new, [dict(old[0], bilibili="BV1234567890")])
        self.assertEqual(new, reconcile(new, raw))

    def test_external_formats(self):
        xml = '<feed><entry><title>A</title><videoId>B</videoId></entry></feed>'
        self.assertEqual(list(youtube(lambda url: xml)), [("A", "B")])
        pages = iter(['{"nextPageToken":"p","items":[]}',
                      '{"items":[{"snippet":{"title":"A","resourceId":{"videoId":"B"}}}]}'])
        self.assertEqual(list(youtube(lambda _: next(pages), "fixture")), [("A", "B")])
        item = {"type":"DYNAMIC_TYPE_AV", "modules":{"module_author":{"mid":MID},
                "module_dynamic":{"major":{"archive":{"title":"C","bvid":"D"}}}}}
        self.assertEqual(list(bilibili(lambda _: json.dumps({"code":0,"data":{"items":[item]}}))), [("C","D")])
        issues = [{"number":111,"source":"https://itcoffee66.github.io/githubweekly/111.html"}]
        self.assertEqual(list(from_articles(issues,lambda _: "[本期视频链接](https://www.bilibili.com/video/BV1234567890/)"))[0][1],"BV1234567890")
