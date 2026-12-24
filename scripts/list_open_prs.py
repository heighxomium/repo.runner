#!/usr/bin/env python3
"""Write .github/open-PR.md: a markdown table of all open PRs of heighxomium/repo.001.

Runs inside the `open-prs` job of R1_release.yml in repo.runner, with the
repository root (repo.runner's own checkout) as the working directory. The GitHub
token comes from GH_TOKEN and needs read access to heighxomium/repo.001. Only the
Python standard library is used.

The table lists every open PR, newest (highest number) first. The description
column is the PR body with whitespace collapsed, pipes escaped, and truncated, so
one PR can never break the table layout. The docs-only column applies repo.001's
own CI path classification to the PR's changed files: "yes" means the Kotlin tests
and lint can be skipped for this PR. Detection fails open — an unreadable or very
large diff is reported as "no". An empty PR list produces an explicit "No open
PRs" row instead of an empty table.
"""

import json
import os
import sys
import urllib.request

REPO = "heighxomium/repo.001"
OUT = ".github/open-PR.md"
TITLE_LIMIT = 120
DESCRIPTION_LIMIT = 200

# Path rules kept in sync with repo.001's support/scripts/ci/android_build_changes.py
# (affects_android) and support/scripts/ci/pr_changes.py (affects_ci): the docs-only
# verdict must match the paths the Kotlin tests and lint can be affected by.
ROOT_FILES = frozenset({
    'build.gradle', 'build.gradle.kts', 'settings.gradle', 'settings.gradle.kts',
    'gradle.properties', 'gradlew', 'gradlew.bat', '.github/workflows/release.yml',
    'support/scripts/ci/android_build_changes.py', 'support/scripts/security/asset_digests.py',
})
BUILD_PREFIXES = ('gradle/', 'buildSrc/', 'build-logic/')
DATASET_PREFIX = 'app/src/main/assets/'
EXTRA_CI_PREFIXES = ('.github/actions/android-setup/', 'app/src/main/assets/')
EXTRA_CI_FILES = frozenset({
    'support/scripts/ci/ci_summary.py', 'support/scripts/ci/pr_changes.py',
})


def affects_android(path: str) -> bool:
    if path.startswith(DATASET_PREFIX):
        return False
    return (
        path in ROOT_FILES or path.startswith(BUILD_PREFIXES)
        or path.startswith('app/') or path.endswith(('.kt', '.kts'))
    )


def affects_ci(path: str) -> bool:
    return (
        affects_android(path) or path in EXTRA_CI_FILES
        or path.startswith(EXTRA_CI_PREFIXES)
    )


def api_get(url: str, token: str) -> list[dict]:
    request = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "repo.runner-open-pr-list",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch_open_prs(token: str) -> list[dict]:
    prs = []
    page = 1
    while True:
        batch = api_get(f"https://api.github.com/repos/{REPO}/pulls?state=open&per_page=100&page={page}", token)
        prs.extend(batch)
        if len(batch) < 100:
            return prs
        page += 1


def is_docs_only(token: str, number: int) -> bool:
    files = []
    complete = False
    for page in (1, 2, 3):
        batch = api_get(f"https://api.github.com/repos/{REPO}/pulls/{number}/files?per_page=100&page={page}", token)
        files.extend(batch)
        if len(batch) < 100:
            complete = True
            break
    if not complete or not files:
        # A very large or empty diff cannot be classified safely: fail open.
        return False
    return not any(affects_ci(f["filename"]) for f in files)


def cell(text: str | None, limit: int) -> str:
    text = " ".join((text or "").split()).replace("|", "\\|")
    if len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def main() -> int:
    token = os.environ.get("GH_TOKEN", "").strip()
    if not token:
        print("::error::GH_TOKEN is required to read repo.001's open PRs.")
        return 1
    prs = sorted(fetch_open_prs(token), key=lambda pr: pr["number"], reverse=True)
    lines = [
        "# Open PRs of heighxomium/repo.001",
        "",
        "| PR Number | title | description | docs only |",
        "| --- | --- | --- | --- |",
    ]
    if prs:
        for pr in prs:
            try:
                docs_only = is_docs_only(token, pr["number"])
            except Exception as error:
                print(f"WARNING: could not classify PR #{pr['number']} ({error}); marking docs only: no")
                docs_only = False
            lines.append(
                f"| {pr['number']} | {cell(pr['title'], TITLE_LIMIT)}"
                f" | {cell(pr.get('body'), DESCRIPTION_LIMIT)} | {'yes' if docs_only else 'no'} |"
            )
    else:
        lines.append("| — | No open PRs | — | — |")
    with open(OUT, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print(f"Wrote {OUT} with {len(prs)} open PR(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
