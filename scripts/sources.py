"""Import numbered HelloGitHub links only. No translated or copied article text."""
import re
from scripts.catalog import DATA, Coffee, Edition, canonical, editions, read, save
from scripts.sync_weekly import download

RAW = "https://raw.githubusercontent.com/521xueweihan/HelloGitHub/master/"
FOLDER = DATA / "hellogithub"
LINK = re.compile(
    r"^\d+、\[[^\]]+\]\((?:https://hellogithub\.com/periodical/statistics/click\?target=)?"
    r"https://github\.com/([a-zA-Z0-9-]+/[a-zA-Z0-9._-]+)/?\)", re.M)


def parse(number, markdown):
    if not re.search(rf"^# .*HelloGitHub.*第\s*{number}\s*期", markdown, re.M):
        raise ValueError("Wrong edition")
    paths = LINK.findall(markdown)
    if len(paths) != len(re.findall(r"^\d+、\[", markdown, re.M)) or not 1 <= len(paths) <= 100:
        raise ValueError("Unrecognized project format")
    return Edition("hellogithub", number, f"https://hellogithub.com/periodical/volume/{number}",
                   tuple(paths))


class HelloGitHub:
    def __init__(self, folder=FOLDER):
        self.folder = folder

    def discover(self):
        for item in sorted(self.folder.glob("*.json")):
            row = read(item)
            if item.stem != str(row["number"]):
                raise ValueError("Incorrect issue filename")
            yield Edition("hellogithub", row["number"], row["source"], tuple(row["projects"]))

    def sync(self, fetch=download):
        ids = sorted(set(map(int, re.findall(r"/content/HelloGitHub(\d+)\.md", fetch(RAW+"README.md")))))
        if not ids:
            raise ValueError("No editions found")
        pending = []
        for n in ids[-3:]:
            if (self.folder / f"{n}.json").exists():
                continue
            pending.append(parse(n, fetch(RAW+f"content/HelloGitHub{n}.md")))
        for issue in pending:
            save(self.folder / f"{issue.number}.json", dict(number=issue.number, source=issue.source,
                                                           projects=issue.projects))


#= openspec/specs/weekly-pipeline/spec.md#requirement-attribution
## The index MUST count a creator once per repository across issues and platforms.
def index(*sources):
    result = {}
    for item in editions(*sources):
        for path in item.projects:
            creators = result.setdefault(canonical(path), {})
            creators.setdefault(item.creator, []).append({"number":item.number, "source":item.source})
    return result


if __name__ == "__main__":
    source = HelloGitHub()
    source.sync()
    catalog = index(Coffee(), source)
    print(len(catalog), "unique repos,", sum(len(v)>1 for v in catalog.values()), "multi-source")
