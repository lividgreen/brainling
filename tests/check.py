#!/usr/bin/env python3
"""Checks the pages against the convention of www.livid.work: the card's keys, no level-1 heading
in the card, every relative link and picture in place, the files of site/ within what the site
allows, and, with a tag as the argument, the tag's section in CHANGELOG.md."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
# What the site's generator writes at the root itself, so site/ must not hold it.
RESERVED = re.compile(
    r"(index\..*|404\..*|(docs|changelog|plugins)(\..*)?|robots\.txt|llms.*\.txt|sitemap.*"
    r"|favicon\.svg|logo\.svg|og\..*|_.*)"
)
FROM_THE_SITE = {"favicon.svg", "logo.svg", "docs/privacy/"}  # what a page here may use of it
MAX_BYTES = 25 * 1024 * 1024
# The site's rules let a page load and call its own host alone, and run no script written into it.
INLINE = re.compile(r"<script(?![^>]*\ssrc=)|\son[a-z]+\s*=|javascript:", re.I)
OTHER_HOST = re.compile(r"""(?:https?:)?//[a-z0-9-]+\.[a-z0-9.-]+""", re.I)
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


def check_site(site: Path) -> None:
    for file in sorted(site.rglob("*")):
        parts = file.relative_to(site).parts
        name = "/".join(parts)
        if len(parts) == 1 and RESERVED.fullmatch(name):
            faults.append(f"site/{name}: the site's generator writes this name")
        if parts[-1].startswith(".") and parts[-1] != ".well-known":
            faults.append(f"site/{name}: a hidden file")
        if file.is_symlink():
            faults.append(f"site/{name}: a symbolic link")
            continue
        if not file.is_file():
            continue
        if file.stat().st_size > MAX_BYTES:
            faults.append(f"site/{name}: larger than 25 MiB")
        if file.suffix not in (".html", ".css", ".js", ".svg"):
            continue
        text = file.read_text(encoding="utf-8")
        if file.suffix in (".html", ".svg") and INLINE.search(text):
            faults.append(f"site/{name}: a script or an event handler written into the page")
        for host in OTHER_HOST.findall(text):
            faults.append(f"site/{name}: an address of another host: {host}")
        if file.suffix == ".html":
            for target in re.findall(r"""(?:href|src)="/([^"#?]*)""", text):
                if not (site / target).exists() and target not in FROM_THE_SITE:
                    faults.append(f"site/{name}: no such file: /{target}")


pages = [ROOT / "README.md", ROOT / "CHANGELOG.md", ROOT / "REPORT-API.md", *sorted((ROOT / "docs").glob("*.md"))]
for page in pages:
    check_links(page)
check_card(ROOT / "docs/project-card.md")
check_site(ROOT / "site")
if len(sys.argv) > 1:
    heading = rf"^## {re.escape(sys.argv[1])} — \d{{4}}-\d\d-\d\d$"
    if not re.search(heading, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M):
        faults.append(f"CHANGELOG.md has no section for {sys.argv[1]} with its date")
print("\n".join(faults) or f"{len(pages)} pages are right")
sys.exit(1 if faults else 0)
