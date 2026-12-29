# This Week in GitHub

[This Week in GitHub](https://thisweekingithub.com/) is an independent bilingual index of [IT咖啡馆’s weekly videos](https://www.youtube.com/playlist?list=PLqkIviEoQbqO7K7lbC7u5-lBOVysGyirv) and [written issues](https://github.com/itcoffee66/githubweekly). Search by issue number, topic or repository. Project bookmarks stay in the browser.

## Build and serve

Use Node 20+ and Python 3.11+. No packages or network access are needed to build.

```sh
node build.mjs
python3 -m http.server 8080 -d public
```

Visit http://localhost:8080. Source assets live in dist. The generated public directory includes the catalog and is the only deployment output. Vercel reads vercel.json at the repository root. Connect the existing RiseWorks project this-week-in-github to this repository with production branch main for automatic production and branch previews.

## Update the archive

- data/issues.json records issue number, Shanghai publication date, editorial topic, GitHub paths and original source. When the article is late, use the creator's [YouTube channel feed](https://www.youtube.com/feeds/videos.xml?channel_id=UCXLV-KfDQAFUJ_as9H1Lfbw) or Bilibili upload to verify the episode and cite the video matching data/videos.json. The next article sync replaces that citation when the article appears.
- data/videos.json records actual YouTube and Bilibili IDs by issue number. Use the creator's official uploads and check issue numbers before adding an ID. When available, copy the first part's numeric `cid` from the same Bilibili upload into `bilibiliCid` as a string. This lets the [embedded player](https://player.bilibili.com/) load that part directly. Omit it if unknown. A missing platform falls back to the other. Annual recaps are identified by 2024 and 2025. English defaults to YouTube, Chinese to Bilibili when available.
- data/projects.json provides optional bilingual editorial descriptions and artwork keyed by owner/repo. The build derives the full repository index from issue references, ignoring case. Articles without videos remain readable. The newest issue with project references becomes the homepage.

The **Import IT Coffee issues** workflow checks the [Atom feed](https://itcoffee66.github.io/githubweekly/feed.xml) each Saturday at 06:23 UTC or on manual dispatch from main. For unseen issues it fetches the publisher's Markdown because the feed lacks project URLs. To run locally use `python3 -B scripts/sync_weekly.py`, then rebuild. Existing selections are preserved. If the feed is stale, enter source-verified issues manually. Video IDs require separate verification.

A changed catalog is proposed on an automation branch for review. If the GitHub Actions token cannot create PRs, follow the compare link in the run summary. Review project links, publication date and bilingual details before merging. The workflow does not merge content automatically.

Saturday imports also propose local PNG icons for new and latest issue projects. See [the review guide](AGENTS.md#weekly-discovery) for sources, fallbacks and manual overrides.

## Test

```sh
python3 -m pip install --only-binary=Pillow 'Pillow>=12.2,<14'
python3 -B -m unittest discover -s tests
node build.mjs
npm install --no-save --package-lock=false jsdom@24
node test.cjs
```

The DOM tests mock the canvas and modal APIs and check player URLs. Embedded playback depends on the provider and visitor's network.

## Weekly pipeline

All schedules use UTC. Each collector also supports manual dispatch on main.

| Schedule | Local command | Output |
| --- | --- | --- |
| Saturday 06:23 | `python3 -B scripts/sync_weekly.py` | IT Coffee articles |
| Saturday 06:53 | `python3 -B -m scripts.videos` | Missing video IDs by issue |
| Saturday 07:13 | `python3 -B -m scripts.sources` | HelloGitHub citations from recent editions |
| Sunday 07:41 | `python3 -B -m scripts.snapshot` | Dated health metrics for both catalogs |

The video job uses the public YouTube playlist feed or an optional YOUTUBE_API_KEY. Bilibili may block the runner. Check the warnings, verify conflicts against original videos and retain existing IDs. The snapshot needs GH_TOKEN. It preserves existing dates, reuses monthly contributor estimates and fails below 90% availability. Unavailable projects are distinct from projects with zero stars.

Review the proposed diff before merging. Each creator counts once per repository even across multiple issues. Source counts describe coverage, not quality. GitHub combines PR creation and approval in one repository setting. Collectors only propose changes.

Run `python3 -B -m scripts.quality` before submitting. Project entries default to discovered. Set status to verified only with reviewer, reviewedOn (YYYY-MM-DD) and an HTTPS evidence link. A tested entry also needs a testRecord describing the version, environment, procedure and outcome. Reviewers must check the evidence themselves.

### Check weekly requirements

Validate site checks every PR and push to main. Its traceability job covers the [weekly specification](openspec/specs/weekly-pipeline/spec.md) registered in [.duvet/config.toml](.duvet/config.toml). For [OpenSpec #2200](https://github.com/Fission-AI/OpenSpec/issues/2200), keep one testable obligation per stable heading and put uppercase MUST or SHALL in the mandatory body. Preserve RFC 2119/8174 intent. The lowercase “optional” in Icons describes missing artwork and can stay as written.

Use Python 3.11+, Node 24 and stable Rust in a clean checkout. Install the tools once, then run the checks offline from the repository root.

```sh
npm install --no-save --package-lock=false --ignore-scripts @fission-ai/openspec@2.4.2 jsdom@24.1.3
cargo install duvet --locked --debug --version '=0.4.3'
cargo install --list | grep '^duvet v0.4.3:'
```

```sh
python3 -B -m unittest discover -s tests/traceability
python3 -I scripts/vendor/check_requirements.py --baseline .duvet/requirements.jsonl
OPENSPEC_TELEMETRY=0 node_modules/.bin/openspec validate --all --strict
duvet report --ci --require-citations --require-tests
python3 -B -m scripts.check_coverage
```

Start each report without generated `.duvet/requirements/` or `.duvet/reports/` directories. Keep the tracked JSONL file. The [shared checker](scripts/vendor/README.md) extracts fresh quotes in temporary directories. Warnings invite review. Findings and tool errors fail CI. Review the separate HTML and JSON reports in the **pipeline-coverage** artifact for both implementation and test references. Check the cited code and assertions and run the [behavioral tests](#test) separately.

For intentional spec changes, run `python3 -I scripts/vendor/check_requirements.py --print-inventory` and inspect the exit status and each target, heading, strength and normalized quote against [.duvet/requirements.jsonl](.duvet/requirements.jsonl). Output can be partial on failure. Review each addition, removal or change, edit only approved rows by hand and update both citations. Never redirect output into the baseline. Review changes to registration, source roles, checker and workflow together with the inventory.
