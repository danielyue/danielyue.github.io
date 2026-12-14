# danielyue.github.io — Claude Context

Personal academic website for Daniel Yue. Live at <https://danielyue.github.io/>.

## What this repo is

A content-driven static site. `index.html` is a template with inline CSS and
double-brace slots (`{{BIO}}`, `{{WORKING_PAPERS}}`, ...). YAML files under
`data/` are the source of truth; `scripts/build.py` renders them into the slots
as static HTML (no client-side rendering, so papers are crawlable), writes
`_site/index.html` plus `_site/content.json`, and copies static assets.

Design (since Dec 2026): a traditional faculty page modeled on close peers'
sites (Mert Demirer's layout, Nagaraj-style "featured in" line), Spectral and
Inter, Georgia Tech navy links, one Tech Gold hairline (type and colors chosen
not to clone Demirer, who uses Source Serif 4, Inter and #1f3a68), real headshot. The
options considered and the peer sites behind them are in `design/` (mockups
built by `uv run design/make_mockups.py`) and in
`~/Code/admin/docs/2026-12-14-academic-website-redesign.html`. Avoid drifting
back to the generic "AI site" look: no animated hero, no mono eyebrows, no
warm-paper texture, no tweak panels.

No Quarto, no framework — just Python + HTML. If blog posts or other
`.qmd`-driven pages become useful later, adding Quarto on top is
straightforward (the current build script already isolates the content
pipeline).

## Update workflow

1. Edit YAML under `data/`
2. `git commit && git push` to main
3. GitHub Actions (`.github/workflows/deploy.yml`) builds and deploys

## Local preview

```bash
uv run scripts/build.py
python3 -m http.server --directory _site 8000
# open http://localhost:8000
```

## Key files

| File | Purpose |
|------|---------|
| `data/site.yml` | Name, title line, portrait, address, "featured in" outlets, bio, contact, updated date |
| `data/papers.yml` | Papers (working + published), sorted newest-first |
| `data/courses.yml` | Courses taught |
| `scripts/build.py` | YAML + static → `_site/` |
| `data/news.yml` | News list, newest first |
| `index.html` | Page template: layout and CSS (edit for design changes only) |
| `design/` | Redesign mockups and their generator (not deployed) |
| `.github/workflows/deploy.yml` | GitHub Actions pipeline |

## Conventions

- Paper authors: `"Daniel Yue"` is auto-highlighted; keep that exact spelling.
- Text on the site is in Daniel's voice: new bio/summary prose goes through the
  writer model (`/writer`, option `essay`, `--from draft`); abstracts are the
  papers' own abstracts, verbatim.
- Paper `status`: `"Working Paper"` or `"Published"`. A `review` field on
  working papers surfaces R&R / revision states.
- Link `label` should be the source name (`"SSRN"`, `"arXiv"`, `"ACM"`), not
  a generic word like `"PDF"` or `"Paper"`.
- `_site/` and `content.json` are gitignored — regenerated on every build.

## Python tooling

Uses `uv` per the user's global convention. `build.py` has a PEP 723 inline
script header so it runs via `uv run scripts/build.py` without a dedicated
venv.

## Worklog

See `worklog.md` — update after any substantive change.
