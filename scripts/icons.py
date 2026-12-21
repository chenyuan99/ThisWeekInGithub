"""Discover small project icons for review alongside a weekly issue."""
import hashlib
import io
import json
import re
import subprocess
import time
from urllib.request import Request, build_opener

from scripts.catalog import ROOT, canonical, read, save
from scripts.sync_weekly import NoRedirect

MAX_BYTES = 2_000_000
PATH = re.compile(r"(?:[\w.-]+/)*[\w.-]+\.(png|svg)", re.ASCII | re.I)
IGNORE = {"node_modules", "vendor", "fixtures", "examples", "tests", "test", "third_party"}
SIZE = re.compile(r"(?:128x128|256x256|512x512)(?:@2x)?")
NAMES = ("app-icon", "appicon", "icon", "codex-icon", "logo", "mark", "apple-touch-icon", "favicon")


def download(url, limit=MAX_BYTES, accept="application/json"):
    req = Request(url, headers={"User-Agent": "TWIG-weekly-icons", "Accept": accept})
    with build_opener(NoRedirect).open(req, timeout=8) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("response too large")
    return data


def candidates(tree, name):
    ranked = []
    for item in tree:
        path = item["path"]
        if item["mode"] != "100644" or not PATH.fullmatch(path) or len(path) > 200:
            continue
        parts = path.lower().split("/")
        if any(p.startswith(".") or p in IGNORE for p in parts):
            continue
        stem = parts[-1].rsplit(".", 1)[0].replace("_", "-")
        if stem in NAMES:
            rank = NAMES.index(stem)
        elif "icons" in parts and (SIZE.fullmatch(stem) or stem == name):
            rank = 2
        elif stem in (name + "-logo", name + "-icon"):
            rank = 3
        elif re.fullmatch(r"(?:android-chrome|favicon|icon)-\d+(?:x\d+)?", stem):
            rank = 7
        else:
            continue
        if 0 < item.get("size", 0) <= MAX_BYTES:
            ranked.append((rank, len(parts), path))
    return [path for _, _, path in sorted(ranked)]


def normalize(raw):
    from PIL import Image
    with Image.open(io.BytesIO(raw), formats=["PNG"]) as image:
        w, h = image.size
        if min(w, h) < 48 or max(w, h) > 2048 or max(w, h) > min(w, h) * 1.25 or image.is_animated:
            raise ValueError("not a static square icon")
        pixels = image.convert("RGBA")
        if not pixels.getbbox():
            raise ValueError("empty image")
        pixels.thumbnail((128, 128), Image.Resampling.LANCZOS)
        pixels.info.clear()
        out = io.BytesIO()
        pixels.save(out, format="PNG")
        return out.getvalue()


def find(repo, fetch=download, deadline=float("inf")):
    api = f"https://api.github.com/repos/{repo}"
    sha = fetch(api + "/commits/HEAD", 128, "application/vnd.github.sha").decode().strip()
    if not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("invalid commit")
    tree = json.loads(fetch(f"{api}/git/trees/{sha}?recursive=1", 8_000_000))["tree"]
    paths = candidates(tree, repo.split("/")[1])
    prefix = f"https://github.com/{repo}/blob/{sha}/"
    svg = next((p for p in paths if p.lower().endswith(".svg")), None)
    for path in [p for p in paths if p.lower().endswith(".png")][:4]:
        if time.monotonic() >= deadline:
            break
        try:
            raw = fetch(f"https://raw.githubusercontent.com/{repo}/{sha}/{path}", MAX_BYTES, "image/png")
            return normalize(raw), prefix + path
        except (OSError, ValueError, SyntaxError):
            continue
    if svg:
        print(f"Review SVG manually for {repo}: {prefix}{svg}")
    return None


#= openspec/specs/weekly-pipeline/spec.md#requirement-icons
## Discovery MUST preserve curated artwork and keep missing images optional.
def discover(issues, root=ROOT, lookup=find):
    meta = read(root / "data/projects.json")
    manifest = root / "data/icons.json"
    known = read(manifest)
    skip = {canonical(k) for k, v in meta.items() if v.get("icon") or v.get("logo")}
    skip.update(known)
    deadline = time.monotonic() + 120
    repos = dict.fromkeys(canonical(p) for issue in issues for p in issue["projects"])
    for repo in repos:
        if repo in skip:
            continue
        if time.monotonic() >= deadline:
            print("::warning::Icon discovery time budget exhausted")
            break
        try:
            result = lookup(repo, deadline=deadline)
        except Exception as error:
            print(f"::warning::Skipped icon for {repo} ({type(error).__name__})")
            continue
        if not result:
            print(f"No suitable PNG for {repo}")
            continue
        png, source = result
        filename = "auto-" + hashlib.sha256(png).hexdigest()[:24] + ".png"
        target = root / "dist/icons" / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(png)
        elif target.read_bytes() != png:
            raise ValueError("icon filename collision")
        known[repo] = dict(icon=filename, source=source)
        print(f"Review {repo}: {source}")
    save(manifest, known)


def select_issues(issues, previous):
    prior = {row["number"] for row in previous}
    latest = max(row["number"] for row in issues)
    return [row for row in issues if row["number"] == latest or row["number"] not in prior]


if __name__ == "__main__":
    archive = read(ROOT / "data/issues.json")
    baseline = json.loads(subprocess.check_output(["git", "show", "HEAD:data/issues.json"]))
    discover(select_issues(archive, baseline))
