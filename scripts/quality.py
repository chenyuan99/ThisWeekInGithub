"""Offline publication checks shared by collectors and pull requests."""
from datetime import date, datetime, timezone
from urllib.parse import urlsplit

from scripts.catalog import DATA, Coffee, canonical, read
from scripts.sources import HelloGitHub, index


def required(record, field):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing {field}")
    return value.strip()


#= openspec/specs/weekly-pipeline/spec.md#requirement-review
## The publisher MUST reject elevated editorial claims without evidence.
def review(record):
    status = record.get("status", "discovered")
    if status == "discovered":
        return
    if status not in ("verified", "tested"):
        raise ValueError("Unknown editorial status")
    required(record, "reviewer")
    if date.fromisoformat(required(record, "reviewedOn")) > datetime.now(timezone.utc).date():
        raise ValueError("Future review")
    evidence = urlsplit(required(record, "evidence"))
    if evidence.scheme != "https" or not evidence.hostname or evidence.username is not None:
        raise ValueError("Expected public HTTPS evidence")
    if status == "tested":
        required(record, "testRecord")


def snapshot(rows):
    if not rows or sum(row.get("unavailable") is True for row in rows.values()) > len(rows) / 10:
        raise ValueError("Insufficient snapshot coverage")
    for ref, row in rows.items():
        if canonical(ref) != ref:
            raise ValueError(ref)
        if row == {"unavailable": True}:
            continue
        canonical(row["repository"])
        for field in ("stars", "forks", "openIssues", "contributors"):
            value = row[field]
            if field == "contributors" and value is None:
                continue
            if type(value) is not int or value < 0:
                raise ValueError(f"{ref} invalid {field}")


def validate():
    catalog = index(Coffee(), HelloGitHub())
    seen = set()
    for key, project in read(DATA / "projects.json").items():
        ref = canonical(key)
        if ref not in catalog or ref in seen:
            raise ValueError(f"Missing source or duplicate project {key}")
        seen.add(ref)
        required(project, "name")
        for field in ("description", "category"):
            pair = project[field]
            if not isinstance(pair, list) or len(pair) != 2 or not all(
                    isinstance(s, str) and s.strip() for s in pair):
                raise ValueError(f"{key} needs English and Chinese {field}")
        review(project)
    for path in (DATA / "snapshots").glob("*.json"):
        date.fromisoformat(path.stem)
        snapshot(read(path))
    print(f"Validated {len(catalog)} cited repositories and {len(seen)} editorial entries")


if __name__ == "__main__":
    validate()
