# danielyue.github.io

Personal academic website for Daniel Yue. Live at <https://danielyue.github.io/>.

Content-driven static site. Source of truth is YAML under `data/`; a Python
build step renders it into the `index.html` template as static HTML and
assembles a self-contained `_site/` directory (plus `content.json` with the
same data).

## Layout

```
.
├── data/                    Source of truth — edit these
│   ├── site.yml             Name, title, portrait, bio, contact, outlets
│   ├── papers.yml           Papers (working + published)
│   └── courses.yml          Courses taught
├── scripts/
│   └── build.py             YAML + static assets → _site/
├── index.html               Page template (layout, styles, slots)
├── uploads/                 Images (headshot-gt.jpg is the sidebar photo)
├── design/                  Redesign mockups + generator (not deployed)
├── _site/                   Build output (gitignored)
└── .github/workflows/
    └── deploy.yml           GitHub Actions → Pages
```

## Update workflow

1. Edit the relevant YAML under `data/`
2. Commit and push to `main`
3. GitHub Actions builds and deploys to Pages (~1 min)

## Local preview

```bash
uv run scripts/build.py                           # builds _site/
python3 -m http.server --directory _site 8000
# open http://localhost:8000
```

## Schemas

Inline comments at the top of each YAML file document field shapes. See also
`index.html`'s own `HOW TO UPDATE THIS SITE` block and `scripts/build.py`.

## Deployment

- **Hosting:** GitHub Pages (public repo, free tier)
- **URL:** `https://danielyue.github.io/` (personal Pages convention — repo
  name matches username)
- **Build:** Python via `uv` in `.github/workflows/deploy.yml`, then
  `actions/deploy-pages@v4` uploads `_site/`

## Credits

Front-end design: static HTML, no framework; GoatCounter analytics only.
Typography: Source Serif 4 + Inter via Google Fonts.
