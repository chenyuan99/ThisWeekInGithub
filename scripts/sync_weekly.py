"""Add missing IT咖啡馆 issues from its Atom feed; never execute remote content."""

import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

SITE = "https://itcoffee66.github.io/githubweekly"
FEED = SITE + "/feed.xml"
RAW = "https://raw.githubusercontent.com/itcoffee66/githubweekly/main/_weekly"
DATA = Path(__file__).resolve().parents[1] / "data" / "issues.json"
SHANGHAI = ZoneInfo("Asia/Shanghai")
MAX_BYTES = 2_000_000
# Only the project's explicit link lines count. Exclude links in prose and code.
PROJECT = re.compile(
    r"^[ \t]*(?:[-*] *)?(?:官网链接|GitHub *(?:链接)?|链接)[：:] *"
    r"(?:<|\[[^\]\n]*\]\()?https://github\.com/"
    r"([a-z0-9][a-z0-9-]{0,38}/[a-z0-9_.-]{1,100})(?=[/?#>\s)]|$)",
    re.I | re.M | re.ASCII,
)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    # Fixed hosts only, including when the publisher's server redirects.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download(url):
    opener = urllib.request.build_opener(NoRedirect)
    with opener.open(url, timeout=25) as response:
        content = response.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError("Response too large")
    return content.decode("utf-8-sig")


def entries(xml):
    """Read the site's Atom format or RSS 2.0. Treat every URL as data."""
    if "<!DOCTYPE" in xml or "<!ENTITY" in xml:
        raise ValueError("Unexpected XML declaration")
    root = ET.fromstring(xml)
    atom = root.tag == "{http://www.w3.org/2005/Atom}feed"
    items = root.findall("{*}entry" if atom else "channel/item")
    if not items or len(items) > 100:
        raise ValueError("Unexpected feed size")
    for item in items:
        if atom:
            link = item.find("{*}link[@rel='alternate']")
            url = link.get("href", "") if link is not None else item.findtext("{*}id", "")
            stamp = item.findtext("{*}published", "") or item.findtext("{*}updated", "")
            published = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        else:
            url = item.findtext("link", "")
            published = parsedate_to_datetime(item.findtext("pubDate", ""))
        match = re.fullmatch(re.escape(SITE) + r"/([1-9][0-9]{0,5})\.html", url.strip())
        if not match:
            raise ValueError("Unexpected issue permalink")
        number = int(match[1])
        label = re.search(r"第\s*(\d+)\s*期", item.findtext("{*}title", ""))
        if label and int(label[1]) != number:
            raise ValueError(f"Issue number mismatch for {number}")
        if published.tzinfo is not None:
            published = published.astimezone(SHANGHAI)
        yield number, published.date().isoformat()


def project_refs(markdown):
    unique = {}
    for repo in PROJECT.findall(markdown):
        repo = repo.removesuffix(".git")
        if repo.split("/")[1] in ("", ".", ".."):
            raise ValueError("Invalid repository name")
        unique.setdefault(repo.lower(), repo)
    if not 1 <= len(unique) <= 30:
        raise ValueError("Unexpected project count; check the upstream Markdown format")
    return list(unique.values())


def sync(path=DATA, fetch=download):
    rows = json.loads(path.read_text(encoding="utf-8"))
    existing = {row["number"]: row for row in rows}
    by_number = {n: row.copy() for n, row in existing.items()}
    if len(by_number) != len(rows):
        raise ValueError("Duplicate local issue numbers")
    # Upstream Atom only links to the full article, so get the source Markdown
    # for new issues. Existing editorial titles, dates and selections take priority.
    seen = {}
    for number, date in entries(fetch(FEED)):
        if seen.setdefault(number, date) != date:
            raise ValueError(f"Conflicting feed dates for issue {number}")
        source = f"{SITE}/{number}.html"
        row = by_number.get(number)
        if not row or not row.get("projects"):
            projects = project_refs(fetch(f"{RAW}/{number}.md"))
            if row:
                row["projects"] = projects
            else:
                names = "、".join(ref.split("/")[1] for ref in projects[:3])
                title = names + (" 等" if len(projects) > 3 else "")
                by_number[number] = dict(number=number, date=date, title=title,
                                         projects=projects, source=source)
        if row and (not row.get("source") or row["source"].startswith(
                ("https://www.bilibili.com/", "https://www.youtube.com/"))):
            row["source"] = source

    if by_number == existing:
        print("No issue changes.")
        return
    updated = [by_number[n] for n in sorted(by_number, reverse=True)]
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)
    print(f"Added {len(updated) - len(rows)} issues; refreshed archive.")


if __name__ == "__main__":
    sync()
