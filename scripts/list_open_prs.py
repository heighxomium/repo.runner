#!/usr/bin/env python3
"""Write .github/open-PR.md: a markdown table of all open PRs of heighxomium/repo.001.

Runs inside the `open-prs` job of R1_release.yml in repo.runner, with the
repository root (repo.runner's own checkout) as the working directory. The GitHub
token comes from GH_TOKEN and needs read access to heighxomium/repo.001. Only the
Python standard library is used.

The table lists every open PR, newest (highest number) first. The description
column is the PR body with whitespace collapsed, pipes escaped, and truncated, so
one PR can never break the table layout. An empty PR list produces an explicit
"No open PRs" row instead of an empty table.
"""

import json
import os
import sys
import urllib.request

REPO = "heighxomium/repo.001"
OUT = ".github/open-PR.md"
TITLE_LIMIT = 120
DESCRIPTION_LIMIT = 200


def fetch_open_prs(token: str) -> list[dict]:
    prs = []
    page = 1
    while True:
        url = (
            f"https://api.github.com/repos/{REPO}/pulls"
            f"?state=open&per_page=100&page={page}"
        )
        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "repo.runner-open-pr-list",
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            batch = json.load(response)
        prs.extend(batch)
        if len(batch) < 100:
            return prs
        page += 1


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
        "| PR Number | title | description |",
        "| --- | --- | --- |",
    ]
    if prs:
        for pr in prs:
            lines.append(
                f"| {pr['number']} | {cell(pr['title'], TITLE_LIMIT)}"
                f" | {cell(pr.get('body'), DESCRIPTION_LIMIT)} |"
            )
    else:
        lines.append("| — | No open PRs | — |")
    with open(OUT, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print(f"Wrote {OUT} with {len(prs)} open PR(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
