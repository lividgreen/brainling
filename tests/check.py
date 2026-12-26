#!/usr/bin/env python3
"""Checks the pages against the convention of www.livid.work: the card's keys, no level-1 heading
in the card, every relative link and picture in place, and, with a tag as the argument, the tag's
section in CHANGELOG.md."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
faults = []


def check_links(page: Path) -> None:
    for target in LINK.findall(page.read_text(encoding="utf-8")):
        if re.match(r"[a-z]+:", target) or target.startswith("#"):
            continue
        path = (page.parent / target.split("#")[0].split("?")[0]).resolve()
        if not path.is_relative_to(ROOT) or not path.exists():
            faults.append(f"{page.relative_to(ROOT)}: no such file: {target}")


def check_card(card: Path) -> None:
    match = re.match(r"---\n(.*?)\n---\n(.*)", card.read_text(encoding="utf-8"), re.S)
    if not match:
        faults.append("the card has no front matter")
        return
    keys = dict(line.split(": ", 1) for line in match[1].splitlines())
    if not 0 < len(keys.get("title", "")) <= 120:
        faults.append("the card's title is missing or longer than 120 characters")
    summary = keys.get("summary", "")
    if not (summary.startswith('"') and summary.endswith('"') and 2 < len(summary) <= 502):
        faults.append("the card's summary is missing, unquoted or longer than 500 characters")
    if keys.get("status", "active") not in ("active", "shipped", "archived"):
        faults.append("the card's status is not active, shipped or archived")
    if re.search(r"^# ", match[2], re.M):
        faults.append("the card has a level-1 heading")


pages = [ROOT / "README.md", ROOT / "CHANGELOG.md", *sorted((ROOT / "docs").glob("*.md"))]
for page in pages:
    check_links(page)
check_card(ROOT / "docs/project-card.md")
if len(sys.argv) > 1:
    heading = rf"^## {re.escape(sys.argv[1])} — \d{{4}}-\d\d-\d\d$"
    if not re.search(heading, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M):
        faults.append(f"CHANGELOG.md has no section for {sys.argv[1]} with its date")
print("\n".join(faults) or f"{len(pages)} pages are right")
sys.exit(1 if faults else 0)
