#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pyyaml>=6.0",
# ]
# ///
"""Build the static site into _site/.

Reads source YAML from data/, fills the slots ({{NAME}}, {{BIO}}, {{WORKING_PAPERS}},
...) in the index.html template with static HTML, writes content.json (the same
data as JSON, for anything that wants it), and copies favicon.svg and uploads/
into _site/. The resulting _site/ is a self-contained directory that can be served locally
with `python3 -m http.server --directory _site 8000` or uploaded to GitHub
Pages by the deploy workflow.

Run directly:

    uv run scripts/build.py
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
SITE_DIR = REPO_ROOT / "_site"

ANALYTICS_PLACEHOLDER = "<!-- analytics -->"

# Static files + directories copied verbatim into _site/.
# index.html is handled separately so analytics can be injected.
STATIC_ASSETS = [
    "favicon.svg",
    "uploads",
]


def load_yaml(path: Path) -> object:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_content() -> dict:
    site = load_yaml(DATA_DIR / "site.yml") or {}
    papers = load_yaml(DATA_DIR / "papers.yml") or []
    courses = load_yaml(DATA_DIR / "courses.yml") or []
    news_path = DATA_DIR / "news.yml"
    news = (load_yaml(news_path) or []) if news_path.exists() else []

    return {
        "_comment": (
            "GENERATED FILE — do not edit. Source of truth lives in data/*.yml. "
            "Regenerate via `uv run scripts/build.py`."
        ),
        "affiliation": site["affiliation"],
        "cv": site["cv"],
        "contact": site["contact"],
        "bio": site["bio"],
        "papers": papers,
        "courses": courses,
        "news": news,
        "updated": site.get("updated") or dt.date.today().strftime("%B %Y"),
    }


def copy_static(src: Path, dst: Path) -> None:
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        shutil.copy2(src, dst)


def analytics_snippet(site: dict) -> str:
    code = (site.get("analytics") or {}).get("goatcounter_code") or ""
    code = code.strip()
    if not code:
        return ""
    return (
        f'<script data-goatcounter="https://{code}.goatcounter.com/count" '
        f'async src="//gc.zgo.at/count.js"></script>'
    )


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
ME = "Daniel Yue"


def _join_names(names: list[str]) -> str:
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + ", and " + names[-1]


def _links(items: list[dict], sep: str = " · ") -> str:
    return sep.join(f'<a href="{i['href']}">{i['label']}</a>' for i in items or [])


def render_paper(p: dict) -> str:
    others = [a for a in p["authors"] if a != ME]
    with_line = f'<div class="with">with {_join_names(others)}</div>' if others else ""
    if p.get("venue"):
        status = p["venue"]
    elif p.get("review"):
        state, _, journal = p["review"].partition(" · ")
        status = f"{state}, {journal}" if journal else state
    else:
        status = "Working paper" if p.get("status", "Working Paper") != "Published" else "Published"
    href = p["links"][0]["href"] if p.get("links") else None
    title = f'<a href="{href}">{p['title']}</a>' if href else p["title"]
    link_line = _links(p.get("links", []))
    if p.get("media"):
        link_line += (" · " if link_line else "") + "Coverage: " + _links(p["media"], ", ")
    abstract = ""
    if p.get("abstract"):
        abstract = f'<details><summary>Abstract</summary><p>{html.escape(p["abstract"])}</p></details>'
    return f"""<div class="paper">
      <div class="ti">{title}</div>{with_line}
      <div class="status">{status}</div>
      <p class="sum">{p.get('tldr', '')}</p>
      <div class="links">{link_line}</div>{abstract}
    </div>"""


def render_course(c: dict) -> str:
    meta = f"{c['code']} · {c['level']} · {', '.join(c.get('semesters', []))}"
    if c.get("semesterNote"):
        meta += f" · {c['semesterNote']}"
    links = f'<div class="links">{_links(c.get("links", []))}</div>' if c.get("links") else ""
    return f"""<div class="course"><div class="ti">{c['title']}</div><div class="meta">{meta}</div>
      <p>{c['desc']}</p>{links}</div>"""


def render_news(n: dict) -> str:
    y, m = str(n["date"]).split("-")[:2]
    more = f' <a class="more" href="{n["link"]}">{n.get("label", "Read")}&nbsp;→</a>' if n.get("link") else ""
    return f'<li><span class="d">{MONTHS[int(m) - 1]} {y}</span><span>{n["text"]}{more}</span></li>'


def render_sidebar(site: dict) -> str:
    contact, links = [], []
    for item in site.get("contact", []):
        v = str(item["v"])
        if "<a " in v:
            links.append(v)
        elif item["k"].lower() == "office":
            contact.append(f"Office {v}")
        elif "@" in v:
            contact.append(f'<span class="email">{v}</span>')
        else:
            contact.append(v)
    if site.get("address"):
        contact.append(site["address"])
    return (f'<h2>Contact</h2><p>{"<br>".join(contact)}</p>'
            f'<h2>Links</h2><p>{"<br>".join(links)}</p>')


def render_index(site: dict, content: dict) -> str:
    page = (REPO_ROOT / "index.html").read_text(encoding="utf-8")
    papers = content["papers"]
    working = [p for p in papers if p.get("status", "Working Paper") != "Published"]
    published = [p for p in papers if p.get("status") == "Published"]
    featured = ""
    if site.get("featured_in"):
        featured = ('<div class="featured"><span class="label">Research featured in</span>'
                    + "".join(f'<span class="outlet">{o}</span>' for o in site["featured_in"]) + "</div>")
    slots = {
        "NAME": site.get("name", ME),
        "TITLE": site.get("title", ""),
        "PORTRAIT": site.get("portrait", "uploads/headshot-gt.jpg"),
        "CV": site["cv"],
        "SIDEBAR": render_sidebar(site),
        "BIO": "\n      ".join(f"<p>{b}</p>" for b in site["bio"]),
        "FEATURED": featured,
        "WORKING_PAPERS": "\n    ".join(render_paper(p) for p in working),
        "PUBLICATIONS": "\n    ".join(render_paper(p) for p in published),
        "COURSES": "\n    ".join(render_course(c) for c in content["courses"]),
        "NEWS": "\n      ".join(render_news(n) for n in content["news"]),
        "UPDATED": content["updated"],
    }
    for key, val in slots.items():
        page = page.replace("{{" + key + "}}", val)
    left = re.findall(r"\{\{[A-Z_]+\}\}", page)
    if left:
        raise SystemExit(f"index.html has unfilled slots: {sorted(set(left))}")
    return page.replace(ANALYTICS_PLACEHOLDER, analytics_snippet(site))


def main() -> int:
    if SITE_DIR.exists():
        shutil.rmtree(SITE_DIR)
    SITE_DIR.mkdir()

    site = load_yaml(DATA_DIR / "site.yml") or {}
    content = build_content()
    (SITE_DIR / "content.json").write_text(
        json.dumps(content, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    (SITE_DIR / "index.html").write_text(render_index(site, content), encoding="utf-8")

    for name in STATIC_ASSETS:
        src = REPO_ROOT / name
        if not src.exists():
            print(f"warning: static asset missing — {name}", file=sys.stderr)
            continue
        copy_static(src, SITE_DIR / name)

    n_papers = len(content["papers"])
    n_courses = len(content["courses"])
    gc = (site.get("analytics") or {}).get("goatcounter_code") or ""
    gc_note = f", analytics=goatcounter[{gc}]" if gc else ", analytics=off"
    print(f"built _site/ — {n_papers} papers, {n_courses} courses{gc_note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
