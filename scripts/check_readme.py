#!/usr/bin/env python3
"""Check the profile README for required links and live URLs.

The profile is a map. This script fails when a listed project, paper or
demo disappears, and when badge walls or visitor counters show up.
"""

from __future__ import annotations

import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"

REQUIRED_IN_ORDER = [
    "The mission is the boss.",
    "https://github.com/abhieq31/exp",
    "https://github.com/abhieq31/Pragati",
    "https://pragatialm.vercel.app",
    "https://github.com/abhieq31/Churn",
    "0.911 ± 0.016 ROC-AUC",
    "https://churnlens-one.vercel.app",
    "https://github.com/abhieq31/Stroke",
    "0.842 ROC-AUC",
    "Not a medical device.",
    "https://stroke-nine.vercel.app",
    "https://github.com/abhieq31/roomtobreathe",
    "https://abhieq31.github.io/roomtobreathe/",
    "https://github.com/abhieq31/deskGP",
    "https://abhieq31.com/deskgp/",
    "https://github.com/abhieq31/Deskmate",
    "https://abhieq31.com/deskmate/",
    "https://ieeexplore.ieee.org/document/10461822",
    "First author.",
    "https://ieeexplore.ieee.org/document/10080722",
    "Second author.",
    "https://abhieq31.com",
    "https://www.linkedin.com/in/abhieq31",
]

FORBIDDEN = [
    "shields.io",
    "github-readme-stats",
    "skillicons",
    "komarev.com",
    "streak-stats",
    "visitor-badge",
    "buymeacoffee",
]

LINK_RE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")

# Hosts that answer bots with a block page instead of the profile.
BOT_WALL = {
    "www.linkedin.com": {401, 403, 429, 999},
    "linkedin.com": {401, 403, 429, 999},
    "ieeexplore.ieee.org": {202, 401, 403, 429},
}

USER_AGENT = "abhieq31-profile-readme-check/1.0"


def structure(text: str) -> list[str]:
    errors: list[str] = []
    cursor = 0
    for needle in REQUIRED_IN_ORDER:
        found = text.find(needle, cursor)
        if found == -1:
            errors.append(f"missing, or out of order: {needle}")
            continue
        cursor = found + len(needle)
    lowered = text.lower()
    for token in FORBIDDEN:
        if token.lower() in lowered:
            errors.append(f"forbidden marker: {token}")
    links = LINK_RE.findall(text)
    if len(links) != len(set(links)):
        errors.append("duplicate link")
    if not links:
        errors.append("no links")
    return errors


def fetch(url: str) -> int:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            response.read(64)
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


def links_ok(urls: list[str]) -> list[str]:
    errors: list[str] = []
    for url in urls:
        host = urllib.request.urlparse(url).hostname or ""
        allowed = BOT_WALL.get(host, set())
        status = 0
        last_error = ""
        for _ in range(2):
            try:
                status = fetch(url)
                last_error = ""
                break
            except Exception as error:  # noqa: BLE001 — report the network failure
                last_error = f"{type(error).__name__}: {error}"
                status = 0
        if last_error:
            errors.append(f"{url} failed: {last_error}")
            continue
        if 200 <= status < 400 or status in allowed:
            print(f"  {status} {url}")
            continue
        errors.append(f"{url} returned {status}")
    return errors


def main() -> int:
    text = README.read_text(encoding="utf-8")
    errors = structure(text)
    check_live = "--offline" not in sys.argv
    if check_live and not errors:
        print("checking links")
        errors.extend(links_ok(LINK_RE.findall(text)))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("profile readme ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
