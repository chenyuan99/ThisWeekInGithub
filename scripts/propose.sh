#!/usr/bin/env bash
# Accept only fixed paths supplied by our workflow. Never evaluate source text.
set -euo pipefail
topic=$1
title=$2
shift 2
git add -- "$@"
git diff --cached --check
if git diff --cached --quiet; then
  echo "No changes for $topic." >> "$GITHUB_STEP_SUMMARY"
  exit 0
fi
branch="automation/$topic-$(git diff --cached --binary -- "$@" | git hash-object --stdin)"
gh auth setup-git
if ! git ls-remote --exit-code origin "refs/heads/$branch" >/dev/null; then
  git config user.name 'github-actions[bot]'
  git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
  git switch -c "$branch"
  git commit -m "$title"
  git push origin "HEAD:refs/heads/$branch"
fi
url="$GITHUB_SERVER_URL/$GITHUB_REPOSITORY/compare/main...$branch?expand=1"
echo "[Review $topic]($url)" >> "$GITHUB_STEP_SUMMARY"
pending=$(gh pr list --base main --head "$branch" --json url --jq '.[0].url')
if [[ -z $pending ]]; then
  body='Automated proposal. Review source attribution, missing records and data changes before merging.'
  if [[ $topic == itcoffee ]]; then
    body+=' Check the new images at 48px in the preview against the pinned sources in data/icons.json. Confirm branding and usage guidance. Remove unsuitable entries and their unused files before merging.'
  fi
  gh pr create --head "$branch" --base main --title "$title" \
    --body "$body" ||
    echo '::warning::Open the comparison link in the run summary to submit this PR.'
fi
