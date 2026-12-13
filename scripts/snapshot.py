"""Bounded GitHub GraphQL batches, with monthly REST contributor estimates."""
import json
import os
import re
import time
from datetime import date, datetime, timezone
from urllib.error import HTTPError
from urllib.request import Request, build_opener

from scripts.catalog import DATA, Coffee, canonical, read, save
from scripts.sync_weekly import NoRedirect

FIELDS = """
nameWithOwner isArchived stargazerCount forkCount
primaryLanguage { name } licenseInfo { spdxId }
issues(states:OPEN) { totalCount }
latestRelease { tagName publishedAt }
defaultBranchRef { target { ... on Commit { committedDate } } }
repositoryTopics(first:15) { nodes { topic { name } } }
"""


def api(path, payload=None):
    req = Request("https://api.github.com/" + path,
                  json.dumps(payload).encode() if payload else None,
                  headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                           "Content-Type": "application/json", "User-Agent": "twig-catalog"})
    for attempt in range(3):
        try:
            with build_opener(NoRedirect).open(req, timeout=25) as response:
                return json.load(response), response.headers
        except HTTPError as exc:
            if exc.code < 500 or attempt == 2:
                raise
            time.sleep(2 ** attempt)


def repositories(paths, request=api):
    for start in range(0, len(paths), 15):
        batch = paths[start:start + 15]
        selections = []
        for i, path in enumerate(batch):
            owner, name = canonical(path).split("/")
            selections.append(f'r{i}:repository(owner:"{owner}",name:"{name}"){{{FIELDS}}}')
        reply, _ = request("graphql", {"query": "query { " + " ".join(selections) + " }"})
        if any(e.get("type") != "NOT_FOUND" for e in reply.get("errors", [])):
            raise ValueError("Unexpected GraphQL error, refusing partial snapshot")
        for i, path in enumerate(batch):
            row = reply["data"][f"r{i}"]
            if row is None:
                yield path, {"unavailable": True}
                continue
            target = (row["defaultBranchRef"] or {}).get("target") or {}
            yield path, dict(repository=row["nameWithOwner"], stars=row["stargazerCount"],
                             forks=row["forkCount"], openIssues=row["issues"]["totalCount"],
                             archived=row["isArchived"], lastCommit=target.get("committedDate"),
                             language=(row["primaryLanguage"] or {}).get("name"),
                             license=(row["licenseInfo"] or {}).get("spdxId"),
                             latestRelease=row["latestRelease"],
                             topics=[n["topic"]["name"] for n in row["repositoryTopics"]["nodes"]])


def contributors(path, request=api):
    try:
        items, headers = request(f"repos/{canonical(path)}/contributors?per_page=1")
    except HTTPError as exc:
        if exc.code in (404, 409):
            return None
        raise
    last = re.search(r'[?&]page=(\d+)[^>]*>; rel="last"', headers.get("Link", ""))
    return int(last[1]) if last else len(items)


#= openspec/specs/weekly-pipeline/spec.md#requirement-history
## The collector MUST preserve an existing dated snapshot and reject incomplete runs during outages.
def collect(paths, day, directory=DATA / "snapshots", fetch=repositories, count=contributors):
    output = directory / f"{day}.json"
    if output.exists():
        return
    previous = {}
    for old in sorted(directory.glob(f"{day:%Y-%m}-*.json")):
        previous.update(read(old))
    refs = sorted({canonical(p) for p in paths})
    rows = dict(fetch(refs))
    valid = [key for key, row in rows.items() if not row.get("unavailable")]
    if not valid or sorted(rows) != refs or len(valid) < len(refs)*0.9:
        raise ValueError("Unexpected coverage loss")
    for key in valid:
        row = rows[key]
        prior = previous.get(key, {})
        value = prior.get("contributors")
        if value is None:
            value = count(row["repository"])
            row["contributorsAsOf"] = str(day)
        else:
            row["contributorsAsOf"] = prior["contributorsAsOf"]
        row["contributors"] = value
    save(output, rows)
    print(f"{day}: {len(valid)} public repositories, {len(rows)-len(valid)} unavailable")


if __name__ == "__main__":
    refs = [p for issue in Coffee().discover() for p in issue.projects]
    for item in (DATA / "hellogithub").glob("*.json"):
        refs.extend(read(item)["projects"])
    collect(refs, datetime.now(timezone.utc).date())
