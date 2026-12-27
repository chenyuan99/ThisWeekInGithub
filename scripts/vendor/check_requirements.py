#!/usr/bin/env python3
"""Check tracked OpenSpec bodies and fresh Duvet 0.4.2 extraction (Python 3.11+)."""

import argparse
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib


ACCEPTED = re.compile(r"openspec/specs/[^/]+/spec\.md")
DELTA = re.compile(r"openspec/changes/(?!archive/)[^/]+/specs/[^/]+/spec\.md")
WORD = re.compile(r"\b(MUST|SHALL|REQUIRED|SHOULD|RECOMMENDED|MAY|OPTIONAL)\b", re.I)
LEVEL = dict(
    MUST="MUST",
    SHALL="MUST",
    REQUIRED="MUST",
    SHOULD="SHOULD",
    RECOMMENDED="SHOULD",
    MAY="MAY",
    OPTIONAL="MAY",
)


def log(message):
    # Keep untrusted titles and quotes on one prefixed line in CI logs.
    print(
        "requirements:",
        "".join(c if c.isprintable() else repr(c)[1:-1] for c in message).replace("##[", "# #["),
        file=sys.stderr,
    )


def read(root, name):
    path = (root / name).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"expected a file inside project: {name}")
    return path.read_text(encoding="utf-8-sig")


def selection(root, args):
    if args.spec:
        sources = args.spec
    else:
        config = tomllib.loads(read(root, args.config or ".duvet/config.toml"))
        entries = config.get("specification", [])
        if not isinstance(entries, list):
            raise ValueError("expected [[specification]] tables")
        sources = []
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("source"), str):
                raise ValueError("expected a specification source string")
            name = entry["source"].removeprefix("./")
            if not name:
                raise ValueError("empty specification source")
            if not name.startswith("openspec/") or name.startswith("openspec/changes/archive/"):
                log(f"skipping unrelated source {name}")
                continue
            if entry.get("format", "markdown") not in ("markdown", "md"):
                raise ValueError(f"expected Markdown format for {name}")
            sources.append(name)
    for name in sources:
        if (
            not (ACCEPTED.fullmatch(name) or DELTA.fullmatch(name))
            or ".." in name.split("/")
            or "." in name.split("/")
            or re.search(r'[\\:"#?*\[\]\x00-\x1f]', name)
        ):
            raise ValueError(f"expected a canonical accepted or active spec path: {name}")
    if len(set(sources)) != len(sources):
        raise ValueError("duplicate specification source")
    return sorted(sources)


@dataclass
class Requirement:
    title: str
    line: int
    lines: list[tuple[str, str]] = field(default_factory=list)


def blank(match):
    return " " * len(match[0])


def requirements(name, text):
    """Recognize OpenSpec ATX sections. Mask examples while retaining quote offsets."""
    accepted = ACCEPTED.fullmatch(name)
    active = bool(accepted)
    skipped_delta = comment = example = False
    active_section = False
    fence = current = None
    found = {}
    for number, raw in enumerate(text.splitlines(), 1):
        if fence:
            if fence.fullmatch(raw):
                fence = None
            continue
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})", raw)
        if opening and not comment:
            marker = opening[1]
            fence = re.compile(r" {0,3}" + marker[0] + "{%d,}" % len(marker) + r"\s*")
            continue

        line = re.sub(r"(`+).*?\1", blank, raw)
        line = re.sub(r"<(code|pre)\b[^>]*>.*?</\1>", blank, line, flags=re.I)
        if comment:
            end = line.find("-->")
            if end < 0:
                continue
            line = " " * (end + 3) + line[end + 3 :]
            comment = False
        line = re.sub(r"<!--.*?-->", blank, line)
        if "<!--" in line:
            comment = True
            line = line[: line.index("<!--")].ljust(len(line))

        heading = re.match(r"^ {0,3}(#{1,6})(?:\s+|$)", line)
        if heading:
            current = None
            example = False
            depth = len(heading[1])
            title = re.sub(r"\s+#+$", "", raw[heading.end() :].strip())
            if depth == 2:
                if accepted:
                    active = title.lower() == "requirements"
                else:
                    active = title.lower() in ("added requirements", "modified requirements")
                    active_section |= active
                    skipped_delta |= title.lower() in (
                        "removed requirements",
                        "renamed requirements",
                    )
            if active and depth == 3 and re.match(r"Requirement:\s*\S", title, re.I):
                if title in found:
                    raise ValueError(f"{name}:{number}: duplicate {title}")
                current = found[title] = Requirement(title, number)
            continue

        if current:
            if not raw.strip():
                example = False
            elif re.match(r"\s*(?:[-*+]\s+)?[*_]*(?:examples?|e\.g\.)[*_]*\s*[:：]", line, re.I):
                example = True
            if example or raw.startswith(("    ", "\t")) or line.lstrip().startswith(">"):
                line = " " * len(raw)
            line = re.sub(r"(?<!\w)'[^']*'(?!\w)", blank, line)
            line = re.sub(r"\]\([^)]*\)|[\"“]([^\"”]*)[\"”]|<[^>]*>", blank, line)
            current.lines.append((raw, line))
    if not found and (active_section or not skipped_delta):
        raise ValueError(f"{name}: no in-scope ### Requirement: headings, check ## section names")
    return found


def normalized(text):
    return " ".join(text.split())


def extract(binary, name, text):
    # Duvet uses explicit Markdown IDs as filenames and literal TOML strings.
    if re.search(r"\{[^{}\n]*#", text) or "'''" in text:
        raise ValueError(f"{name}: unsupported heading attributes or triple apostrophes")
    sections = {}
    with tempfile.TemporaryDirectory() as directory:
        copy = Path(directory, name)
        copy.parent.mkdir(parents=True)
        copy.write_text(text, encoding="utf-8")
        result = subprocess.run(
            [binary, "extract", "-f", "markdown", "-o", "out", name],
            cwd=directory,
            capture_output=True,
            timeout=60,
        )
        if result.returncode:
            raise ValueError(
                f"{name}: Duvet extraction failed ({result.returncode}): "
                + result.stderr[-800:].decode(errors="replace")
            )
        for path in sorted(Path(directory, "out").rglob("*.toml")):
            raw = path.read_text(encoding="utf-8")
            data = tomllib.loads(raw)
            header = re.match(r'target = "[^"\n]+"\n\n# ([^\n]+)\n#\n', raw)
            if (
                not header
                or set(data) != {"target", "spec"}
                or data["target"] != f"{name}#{path.stem}"
                or not isinstance(data["spec"], list)
                or not data["spec"]
            ):
                raise ValueError(f"{name}: inconsistent extraction target or format in {path.name}")
            for item in data["spec"]:
                if (
                    not isinstance(item, dict)
                    or item.get("level") not in ("MUST", "SHOULD", "MAY")
                    or not isinstance(item.get("quote"), str)
                    or not item["quote"].strip()
                ):
                    raise ValueError(f"{name}: invalid extracted obligation in {path.name}")
            sections.setdefault(header[1], []).append(data)
    return sections


def audit(name, req, sections, inventory):
    where = f"{name}:{req.line}: {req.title}"
    # Keep offsets in the unmasked text so a code sample can't cover a real sentence.
    body = " ".join(x for x, _ in req.lines)
    masked = " ".join(x for _, x in req.lines)
    words = list(WORD.finditer(masked))
    expected = [m for m in words if m[0] in LEVEL]
    if any(m[0] not in LEVEL for m in words) or re.search(
        r"\b(?:MUST|SHALL|SHOULD)\s+(?!NOT\b)(?i:not)\b", masked
    ):
        log(f"warning: {where}: review mixed/lowercase wording and intended strength")
    if len(expected) > 1:
        log(f"warning: {where}: multiple keywords, check each obligation and assertion")
    failed = not any(m[0] in ("MUST", "SHALL") for m in expected)
    if failed:
        log(f"finding: {where}: body needs uppercase MUST or SHALL, review intent")
    if sections is None:
        return failed

    matches = sections.get(req.title, [])
    if len(matches) != 1:
        log(f"finding: {where}: expected one extracted section, got {len(matches)}")
        return True
    section = matches[0]
    # Duvet can combine keywords in one quote and keeps the strongest level.
    covered = set()
    for spec in section["spec"]:
        quote = normalized(spec["quote"])
        pattern = r"\s+".join(map(re.escape, quote.split()))
        for match in re.finditer(pattern, body):
            contained = [
                m for m in expected if match.start() <= m.start() and m.end() <= match.end()
            ]
            # A repeated phrase can also be a suffix of an earlier, longer quote.
            if not contained or not covered.isdisjoint(contained):
                continue
            level = min((LEVEL[m[0]] for m in contained), key=("MUST", "SHOULD", "MAY").index)
            if spec["level"] == level:
                covered.update(contained)
                inventory.add((section["target"], req.title, level, quote))
                break
    for word in expected:
        if word not in covered:
            context = normalized(body[word.start() : word.end() + 60])
            log(f"finding: {where}: missing extracted obligation near {context!r}")
            failed = True
    return failed


def baseline(text):
    records = set()
    for line in text.splitlines():
        item = json.loads(line)
        if (
            not isinstance(item, list)
            or len(item) != 4
            or not all(isinstance(s, str) and s.strip() for s in item)
            or "#" not in item[0]
            or item[2] not in ("MUST", "SHOULD", "MAY")
            or tuple(item) in records
        ):
            raise ValueError("invalid or duplicate baseline record")
        records.add(tuple(item))
    if not records:
        raise ValueError("empty baseline")
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--config", help="root-relative TOML (default .duvet/config.toml)")
    scope.add_argument("--spec", action="append", help="explicit root-relative path, repeatable")
    parser.add_argument("--duvet", default="duvet", help="trusted Duvet 0.4.2 executable")
    parser.add_argument("--lint-only", action="store_true", help="skip extraction")
    parser.add_argument("--advisory", action="store_true", help="exit zero for findings")
    parser.add_argument("--baseline", help="root-relative reviewed JSON Lines inventory")
    parser.add_argument(
        "--print-inventory", action="store_true", help="emit observations on stdout"
    )
    args = parser.parse_args()
    if args.baseline == "" or args.config == "":
        parser.error("empty baseline or config path")
    if args.lint_only and (args.baseline or args.print_inventory):
        parser.error("inventory requires extraction")
    root = args.root.resolve(strict=True)
    previous = baseline(read(root, args.baseline)) if args.baseline else None
    binary = None
    if not args.lint_only:
        binary = shutil.which(args.duvet)
        if not binary:
            raise ValueError(f"Duvet executable unavailable: {args.duvet}")
        binary = str(Path(binary).absolute())

    inventory = set()
    count = 0
    failed = False
    for name in selection(root, args):
        text = read(root, name)
        found = requirements(name, text)
        if not found:
            log(f"skipping removal/rename only: {name}")
            continue
        sections = extract(binary, name, text) if binary else None
        count += len(found)
        for req in found.values():
            failed |= audit(name, req, sections, inventory)
    if not count:
        raise ValueError("empty scope: confirm config generation and intended specs")
    if previous is not None:
        for record in sorted(previous ^ inventory):
            action = "lost or changed" if record in previous else "new or changed"
            log(f"finding: {action}: " + json.dumps(record, ensure_ascii=False))
            failed = True
    if args.print_inventory:
        for record in sorted(inventory):
            print(json.dumps(record, ensure_ascii=False))
    status = f"matched Duvet quotes: {len(inventory)}" if binary else "extraction SKIPPED"
    log(f"requirements checked: {count}, {status}, " + ("findings" if failed else "OK"))
    return int(failed and not args.advisory)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        log(f"error: {error}")
        sys.exit(2)
