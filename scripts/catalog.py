"""Shared offline contracts. All remote documents are untrusted data."""
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable, Protocol

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    content = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)
    return True


#= openspec/specs/weekly-pipeline/spec.md#requirement-identity
## The pipeline MUST identify each edition by creator and issue and normalize repository paths case-insensitively.
def canonical(ref):
    if not isinstance(ref, str) or not re.fullmatch(
        r"[a-zA-Z0-9][a-zA-Z0-9-]{0,38}/[a-zA-Z0-9._-]{1,100}", ref
    ) or ref.split("/")[1] in (".", ".."):
        raise ValueError(f"Invalid repository: {ref!r}")
    return ref.lower()


@dataclass(frozen=True)
class Edition:
    creator: str
    number: int
    source: str
    projects: tuple[str, ...]

    def __post_init__(self):
        if type(self.number) is not int or self.number < 1:
            raise ValueError("Bad issue number")
        valid = {
            "itcoffee66": [f"https://itcoffee66.github.io/githubweekly/{self.number}.html"],
            "hellogithub": [f"https://hellogithub.com/periodical/volume/{self.number}"],
        }
        if self.source not in valid.get(self.creator, []) and not (
            self.creator == "itcoffee66" and re.fullmatch(
                r"https://www\.(?:bilibili\.com/video/BV[0-9A-Za-z]{10}/|youtube\.com/watch\?v=[a-zA-Z0-9_-]{11})",
                self.source)
        ):
            raise ValueError("Unexpected attribution URL")
        if not self.projects or len({canonical(p) for p in self.projects}) != len(self.projects):
            raise ValueError("Empty or duplicate repository list")

    @property
    def key(self):
        return self.creator, self.number


class Source(Protocol):
    def discover(self) -> Iterable[Edition]: ...


class Coffee:
    def __init__(self, path=DATA / "issues.json"):
        self.path = path

    def discover(self):
        for row in read(self.path):
            date.fromisoformat(row["date"])
            yield Edition("itcoffee66", row["number"], row["source"], tuple(row["projects"]))


def editions(*sources):
    seen = set()
    for source in sources:
        for item in source.discover():
            if item.key in seen:
                raise ValueError(f"Duplicate issue {item.key}")
            seen.add(item.key)
            yield item
