"""Collect only explicitly numbered IT Coffee videos. No sign-in or scraping fallback."""
from collections import defaultdict
import json
import os
import re
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

from scripts.catalog import DATA, read, save
from scripts.sync_weekly import download, RAW

PLAYLIST = "PLqkIviEoQbqO7K7lbC7u5-lBOVysGyirv"
MID = 65564239
PATTERN = re.compile(r"github\s*一周热点(?:汇总)?\s*第?\s*(\d{1,3})(?!\d)", re.I)
IDS = {"youtube": r"[\w-]{11}", "bilibili": r"BV[A-Za-z0-9]{10}"}


def youtube(fetch=download, key=None):
    if not key:
        raw = fetch("https://www.youtube.com/feeds/videos.xml?playlist_id=" + PLAYLIST)
        if "<!DOCTYPE" in raw:
            raise ValueError("Invalid feed")
        for e in ET.fromstring(raw).findall("{*}entry"):
            yield e.findtext("{*}title", ""), e.findtext("{*}videoId", "")
        return
    token = ""
    for _ in range(30):
        args = dict(part="snippet", playlistId=PLAYLIST, maxResults=50, key=key)
        if token:
            args["pageToken"] = token
        page = json.loads(fetch("https://www.googleapis.com/youtube/v3/playlistItems?" + urlencode(args)))
        for item in page["items"]:
            snippet = item["snippet"]
            yield snippet["title"], snippet["resourceId"]["videoId"]
        token = page.get("nextPageToken")
        if not token:
            return
    raise ValueError("Unexpected pagination")


def bilibili(fetch=download):
    raw = json.loads(fetch("https://api.bilibili.com/x/polymer/web-dynamic/v1/feed/space?host_mid=" + str(MID)))
    if raw.get("code") != 0:
        raise ValueError("Bilibili unavailable")
    for item in raw["data"]["items"]:
        modules = item["modules"]
        if item.get("type") != "DYNAMIC_TYPE_AV" or modules["module_author"]["mid"] != MID:
            continue
        video = modules["module_dynamic"]["major"]["archive"]
        yield video["title"], video["bvid"]


def from_articles(issues, fetch=download):
    for row in issues[:6]:
        n = row["number"]
        if row["source"] != f"https://itcoffee66.github.io/githubweekly/{n}.html":
            continue
        article = fetch(f"{RAW}/{n}.md")
        for video in re.findall(r"本期视频链接\]\(https://www\.bilibili\.com/video/(BV\w{10})[/?) ]", article):
            yield f"GitHub一周热点第{n}期", video


#= openspec/specs/weekly-pipeline/spec.md#requirement-video
## Discovery MUST preserve curated identifiers and reject conflicting episode matches.
def reconcile(rows, candidates):
    mapping = {v["number"]: dict(v) for v in rows}
    matches, owners = defaultdict(set), defaultdict(set)
    for v in rows:
        for platform in IDS:
            if platform in v:
                owners[platform, v[platform]].add(v["number"])
    for platform, title, identifier in candidates:
        labels = PATTERN.findall(title)
        if len(labels) != 1 or not re.fullmatch(IDS[platform], identifier, flags=re.ASCII):
            continue
        n = int(labels[0])
        if not n:
            continue
        matches[n, platform].add(identifier)
        owners[platform, identifier].add(n)
    for (n, platform), ids in sorted(matches.items(), reverse=True):
        existing = mapping.get(n, {}).get(platform)
        if len(ids) != 1 or (existing and existing not in ids) or len(owners[platform, next(iter(ids))]) > 1:
            print(f"::warning::Review conflicting {platform} IDs for issue {n}")
            continue
        mapping.setdefault(n, {"number": n})[platform] = next(iter(ids))
    return list(mapping.values())


def sync():
    rows = read(DATA / "videos.json")
    candidates = []
    sources = [
        ("youtube", lambda: youtube(key=os.getenv("YOUTUBE_API_KEY"))),
        ("bilibili", bilibili),
        ("bilibili", lambda: from_articles(read(DATA / "issues.json"))),
    ]
    for platform, discover in sources:
        try:
            results = list(discover())
            print(f"{platform}: {len(results)} candidates")
            candidates.extend((platform, title, identifier) for title, identifier in results)
        except (OSError, ValueError, KeyError, TypeError, ET.ParseError) as exc:
            # Never log request URLs, which may contain the optional API key.
            print(f"::warning::{platform} source unavailable ({type(exc).__name__}). Existing links retained.")
    updated = reconcile(rows, candidates)
    if updated != rows:
        save(DATA / "videos.json", updated)


if __name__ == "__main__":
    sync()
