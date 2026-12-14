#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Render the December 2026 redesign mockups from the real site data.

Each option is a static page in design/mockups/ built from data/*.yml, so the
mockups show the actual bio, papers, courses and news. Run:

    uv run design/make_mockups.py
"""
from __future__ import annotations

import html
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "design" / "mockups"
D = {k: yaml.safe_load((ROOT / "data" / f"{k}.yml").read_text()) for k in ("site", "papers", "courses", "news")}
S, P, C, N = D["site"], D["papers"], D["courses"], D["news"]

CV = S["cv"]
SCHOLAR = "https://scholar.google.com/citations?user=n1mL35QAAAAJ&hl=en"
SSRN = "https://papers.ssrn.com/sol3/cf_dev/AbsByAuth.cfm?per_id=3656563"
EMAIL = "[first].[last]@scheller.gatech.edu"
QUESTION = "When and why do firms share innovative knowledge without directly profiting from it?"
OUTLETS = ["Financial Times", "NPR", "CNN", "Fortune", "South China Morning Post"]
THEMES = [
    ("Openness in the AI industry", [1, 2, 5]),
    ("Corporate science", [3]),
    ("AI and the economy", [0, 4]),
]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def coauthors(p):
    others = [a for a in p["authors"] if a != "Daniel Yue"]
    return "with " + " and ".join(others) if others else "Sole-authored"


def all_authors(p, me="<b>Daniel Yue</b>"):
    names = [me if a == "Daniel Yue" else a for a in p["authors"]]
    return ", ".join(names[:-1]) + (" and " if len(names) > 1 else "") + names[-1]


def status(p):
    if p.get("venue"):
        return p["venue"]
    if p.get("review"):
        state, _, journal = p["review"].partition(" · ")
        return f"{state}, <i>{journal}</i>" if journal else state
    return "Working paper"


def first_link(p):
    return p["links"][0]["href"] if p.get("links") else "#"


def links(p, sep=" · ", cls=""):
    out = [f'<a class="{cls}" href="{l["href"]}">{l["label"]}</a>' for l in p.get("links", [])]
    return sep.join(out)


def press(p, sep=", "):
    return sep.join(f'<a href="{m["href"]}">{m["label"]}</a>' for m in p.get("media", []))


def abstract(p, label="Abstract"):
    return f'<details class="abs"><summary>{label}</summary><p>{html.escape(p["abstract"])}</p></details>'


def news_date(d):
    y, m = d.split("-")
    return f"{MONTHS[int(m) - 1]} {y}"


def page(title, fonts, css, body, extra_head=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{fonts}&display=swap" rel="stylesheet">{extra_head}
<style>*{{box-sizing:border-box}} img{{display:block;max-width:100%}} details.abs summary{{cursor:pointer}} {css}</style>
</head><body>{body}</body></html>"""


bio = "".join(f"<p>{b}</p>" for b in S["bio"])


# ---------------------------------------------------------------- A: Faculty classic
def opt_a():
    css = """
body{margin:0;background:#fff;color:#1d1d1f;font:17px/1.6 'Source Serif 4',Georgia,serif}
a{color:#1f3a68;text-decoration:none} a:hover{text-decoration:underline}
.wrap{max-width:1000px;margin:0 auto;padding:56px 32px 80px}
header h1{font-weight:500;font-size:44px;margin:0;letter-spacing:-.01em}
header .t{font:15px/1.4 Inter,system-ui,sans-serif;color:#555;margin-top:6px}
header{border-bottom:1px solid #d9d9d9;padding-bottom:22px;position:relative}
header:after{content:"";position:absolute;left:0;bottom:-1px;width:72px;height:3px;background:#B3A369}
.top{display:grid;grid-template-columns:200px 1fr;gap:44px;margin-top:36px}
.side img{width:200px;height:240px;object-fit:cover}
.side h4,.sec{font:600 11.5px/1 Inter,system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#6b6b6b;margin:26px 0 8px}
.side p{font:13px/1.6 Inter,system-ui,sans-serif;margin:0}
.bio p{margin:0 0 14px}
.tabs{display:flex;gap:8px;margin:40px 0 0 244px}
.tabs span{font:500 13px Inter,system-ui,sans-serif;border:1px solid #cfcfcf;border-radius:999px;padding:5px 14px;color:#333}
.tabs span.on{background:#1f3a68;border-color:#1f3a68;color:#fff}
.list{margin-left:244px}
.sec{border-bottom:1px solid #1d1d1f;padding-bottom:8px;margin-top:34px;color:#1d1d1f}
.pp{padding:16px 0;border-bottom:1px solid #ececec}
.pp .ti{font-weight:600;font-size:18px;line-height:1.35}
.pp .meta{font:14px/1.5 Inter,system-ui,sans-serif;color:#666;margin-top:4px}
.pp .st{font-style:italic;color:#444;font-size:15px;margin-top:2px}
.pp .sum{margin:6px 0 0;font-size:16px;color:#333}
.pp .ln{font:13.5px Inter,system-ui,sans-serif;margin-top:6px}
.pp details{font:13.5px Inter,system-ui,sans-serif;margin-top:4px;color:#1f3a68}
.pp details p{font:15px/1.55 'Source Serif 4',serif;color:#333}
.course{padding:14px 0;border-bottom:1px solid #ececec} .course b{font-size:17px}
.course .meta{font:14px Inter,system-ui,sans-serif;color:#666}
.news{list-style:none;padding:0;margin:0;font-size:15.5px} .news li{display:grid;grid-template-columns:90px 1fr;padding:6px 0}
.news .d{font:13px Inter,system-ui,sans-serif;color:#888;padding-top:3px}
footer{margin:60px 0 0 244px;font:12.5px Inter,system-ui,sans-serif;color:#999}
"""
    items = [f"""<div class="pp"><div class="ti"><a href="{first_link(p)}">{p['title']}</a></div>
<div class="meta">{coauthors(p)}</div><div class="st">{status(p)}</div>
<p class="sum">{p['tldr']}</p>
<div class="ln">{links(p)}{' · Coverage: ' + press(p) if p.get('media') else ''}</div>{abstract(p)}</div>""" for p in P]
    courses = "".join(f"""<div class="course"><b>{c['title']}</b> <span class="meta">({c['code']}, {c['level']}; {', '.join(c['semesters'])})</span><div>{c['desc']}</div></div>""" for c in C)
    news = "".join(f'<li><span class="d">{news_date(n["date"])}</span><span>{n["text"]}</span></li>' for n in N[:6])
    body = f"""<div class="wrap"><header><h1>Daniel Yue</h1><div class="t">Assistant Professor of Information Technology Management · Scheller College of Business, Georgia Tech</div></header>
<div class="top"><div class="side"><img src="../../uploads/headshot-gt.jpg" alt="Daniel Yue">
<h4>Contact</h4><p>{EMAIL}<br>Office 4266<br>800 West Peachtree St NW<br>Atlanta, GA 30308</p>
<h4>Links</h4><p><a href="{CV}">Curriculum Vitae</a><br><a href="{SCHOLAR}">Google Scholar</a><br><a href="{SSRN}">SSRN</a></p></div>
<div class="bio">{bio}</div></div>
<div class="tabs"><span class="on">Research</span><span>Teaching</span><span>News</span></div>
<div class="list"><div class="sec">Working papers</div>{''.join(items[:5])}
<div class="sec">Publications</div>{items[5]}
<div class="sec">Teaching</div>{courses}
<div class="sec">News</div><ul class="news">{news}</ul></div>
<footer>Last updated December 2026</footer></div>"""
    return page("Option A: Faculty classic", "family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,500;0,8..60,600;1,8..60,400&family=Inter:wght@400;500;600", css, body)


# ---------------------------------------------------------------- B: Working-paper typeset
def opt_b():
    css = """
body{margin:0;background:#fdfdfb;color:#111;font:18px/1.55 'Latin Modern Roman','CMU Serif','Computer Modern Serif',Georgia,serif}
a{color:#7a1f1f;text-decoration:none} a:hover{text-decoration:underline}
.doc{max-width:760px;margin:0 auto;padding:70px 30px 90px;position:relative}
.ttl{text-align:center} .ttl h1{font-weight:normal;font-size:34px;margin:0 0 10px;letter-spacing:.01em}
.ttl .aff{font-size:16px} .ttl .date{font-size:15px;margin-top:6px}
.ttl .links{font-size:15px;margin-top:12px}
.absbox{margin:34px 56px 8px;font-size:16px;text-align:justify;hyphens:auto}
.absbox h3{text-align:center;font-size:15px;font-weight:bold;margin:0 0 6px}
.absbox p{margin:0 0 8px;text-indent:1.5em} .absbox p:first-of-type{text-indent:0}
.kw{margin:6px 56px 0;font-size:15px} .kw b{font-weight:bold}
.photo{float:right;width:150px;margin:0 0 10px 22px;border:1px solid #ccc;padding:3px;background:#fff}
h2{font-size:21px;font-weight:bold;margin:44px 0 12px} h2 .n{margin-right:16px}
h3.sub{font-size:17px;font-weight:bold;margin:22px 0 8px} h3.sub .n{margin-right:12px}
ol.refs{padding-left:2.2em;margin:0} ol.refs li{margin:0 0 14px;font-size:17px}
ol.refs .t{font-style:italic} .note{font-size:14.5px;color:#333}
sup a{font-size:12px}
.fn{margin-top:40px;padding-top:6px} .fn:before{content:"";display:block;border-top:1px solid #111;width:180px;margin-bottom:6px}
.fn p{font-size:13.5px;margin:0 0 5px}
details.abs{font-size:15px} details.abs summary{color:#7a1f1f;list-style:none;display:inline} details.abs p{text-align:justify;margin:6px 0 0 0;font-size:15.5px}
.course{margin:0 0 10px;font-size:17px}
.news{font-size:16px} .news div{display:grid;grid-template-columns:95px 1fr}
"""
    refs = []
    fns = []
    for i, p in enumerate(P):
        fn = ""
        if p.get("media"):
            fns.append(f"Coverage of “{p['title']}”: {press(p)}.")
            fn = f'<sup><a href="#fn{len(fns)}">{len(fns)}</a></sup>'
        refs.append(f"""<li>{all_authors(p, me='Yue, D.')} “<a href="{first_link(p)}">{p['title']}</a>.”{fn} <span class="t">{status(p)}</span>.
<div class="note">{p['tldr']}</div><div class="note">[{links(p, sep='] [')}] {abstract(p, '[Abstract]')}</div></li>""")
    fnhtml = "".join(f'<p id="fn{i+1}"><sup>{i+1}</sup> {t}</p>' for i, t in enumerate(fns))
    courses = "".join(f'<div class="course">{c["code"]}: <i>{c["title"]}</i> ({c["level"]}), {", ".join(c["semesters"])}.</div>' for c in C)
    news = "".join(f'<div><span>{news_date(n["date"])}</span><span>{n["text"]}</span></div>' for n in N[:6])
    bio_paras = "".join(f"<p>{b}</p>" for b in S["bio"][:2])
    body = f"""<div class="doc"><div class="ttl"><h1>Daniel Yue</h1>
<div class="aff">Scheller College of Business, Georgia Institute of Technology</div>
<div class="date">This version: December 2026</div>
<div class="links"><a href="{CV}">CV</a> · <a href="{SCHOLAR}">Google Scholar</a> · <a href="{SSRN}">SSRN</a> · {EMAIL}</div></div>
<div class="absbox"><h3>Abstract</h3><img class="photo" src="../../uploads/headshot-gt.jpg" alt="Daniel Yue">{bio_paras}<p>{S['bio'][2]} {S['bio'][3]} {S['bio'][4]}</p></div>
<div class="kw"><b>Keywords:</b> open disclosure, open source software, open models, corporate science, economics of AI.</div>
<h2><span class="n">1</span>Research</h2>
<h3 class="sub"><span class="n">1.1</span>Working papers</h3><ol class="refs">{''.join(refs[:5])}</ol>
<h3 class="sub"><span class="n">1.2</span>Publications</h3><ol class="refs" start="6">{refs[5]}</ol>
<h2><span class="n">2</span>Teaching</h2>{courses}
<h2><span class="n">3</span>News</h2><div class="news">{news}</div>
<div class="fn">{fnhtml}</div></div>"""
    head = '\n<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/aaaakshat/cm-web-fonts@latest/fonts.css">'
    return page("Option B: Working paper", "family=Inter:wght@400", css, body, head)


# ---------------------------------------------------------------- C: Question masthead
def opt_c():
    css = """
body{margin:0;background:#fff;color:#1b1b1b;font:17px/1.6 'Libre Franklin',system-ui,sans-serif}
a{color:#00326e} .nav a{color:#fff;text-decoration:none}
.band{background:#0f2340;color:#fff}
.nav{max-width:1120px;margin:0 auto;padding:18px 32px;display:flex;justify-content:space-between;font:600 12px 'Libre Franklin';letter-spacing:.14em;text-transform:uppercase}
.nav .r{display:flex;gap:26px} .nav .nm{letter-spacing:.2em}
.hero{max-width:1120px;margin:0 auto;padding:46px 32px 60px;display:grid;grid-template-columns:1fr 260px;gap:56px;align-items:center}
.hero h1{font:600 42px/1.18 'Libre Caslon Text',Georgia,serif;margin:0 0 18px}
.hero p{font-size:19px;line-height:1.55;color:#d6deea;margin:0}
.hero img{width:260px;height:300px;object-fit:cover;border:6px solid #fff}
.press{border-bottom:1px solid #e3e3e3}
.press div{max-width:1120px;margin:0 auto;padding:18px 32px;display:flex;gap:34px;align-items:baseline;flex-wrap:wrap}
.press .l{font:600 11px 'Libre Franklin';letter-spacing:.16em;text-transform:uppercase;color:#888}
.press .o{font:italic 600 19px 'Libre Caslon Text',serif;color:#444}
.main{max-width:1120px;margin:0 auto;padding:30px 32px 80px;display:grid;grid-template-columns:1fr 300px;gap:60px}
h2{font:600 30px 'Libre Caslon Text',serif;color:#0f2340;margin:34px 0 16px}
.bio p{margin:0 0 12px}
.pp{margin:0 0 26px} .pp .ti{font:600 20px/1.3 'Libre Caslon Text',serif} .pp .ti a{text-decoration:none}
.pp .au{font-size:15px;color:#555;margin-top:3px} .pp .st{font-size:14px;font-weight:600;color:#8a6d1e;text-transform:uppercase;letter-spacing:.06em;margin-top:4px}
.pp .sum{margin:6px 0;color:#333} .pp .ln{font-size:14px} .pp details{font-size:14px;color:#00326e}
aside h3{font:600 12px 'Libre Franklin';letter-spacing:.14em;text-transform:uppercase;color:#888;margin:34px 0 10px;border-top:3px solid #0f2340;padding-top:10px}
aside p,aside li{font-size:15px} aside ul{padding:0;list-style:none;margin:0} aside li{margin:0 0 12px}
aside .d{display:block;font-size:12.5px;color:#888;font-weight:600}
"""
    papers = "".join(f"""<div class="pp"><div class="ti"><a href="{first_link(p)}">{p['title']}</a></div><div class="au">{all_authors(p)}</div>
<div class="st">{re.sub('<[^>]+>', '', status(p))}</div><p class="sum">{p['tldr']}</p><div class="ln">{links(p, ' · ')}{' · Press: ' + press(p, ' · ') if p.get('media') else ''}</div>{abstract(p)}</div>""" for p in P)
    courses = "".join(f'<li><b>{c["title"]}</b> <span class="d">{c["code"]} · {c["level"]} · {", ".join(c["semesters"])}</span></li>' for c in C)
    news = "".join(f'<li><span class="d">{news_date(n["date"])}</span>{n["text"]}</li>' for n in N[:5])
    body = f"""<div class="band"><div class="nav"><span class="nm">Daniel Yue</span><span class="r"><a>About</a><a>Research</a><a>Teaching</a><a>News</a><a href="{CV}">CV</a></span></div>
<div class="hero"><div><h1>{QUESTION}</h1><p>Daniel Yue is an assistant professor of Information Technology Management at Georgia Tech's Scheller College of Business. He studies the economics of open disclosure, mostly in the AI industry.</p></div><img src="../../uploads/headshot-gt.jpg" alt="Daniel Yue"></div></div>
<div class="press"><div><span class="l">Research featured in</span>{''.join(f'<span class="o">{o}</span>' for o in OUTLETS)}</div></div>
<div class="main"><div><h2>About</h2><div class="bio">{bio}</div><h2>Research</h2>{papers}</div>
<aside><h3>Contact</h3><p>{EMAIL}<br>Office 4266, Scheller College of Business<br><a href="{CV}">CV</a> · <a href="{SCHOLAR}">Scholar</a> · <a href="{SSRN}">SSRN</a></p>
<h3>Teaching</h3><ul>{courses}</ul><h3>News</h3><ul>{news}</ul></aside></div>"""
    return page("Option C: Question masthead", "family=Libre+Caslon+Text:ital,wght@0,400;0,600;1,600&family=Libre+Franklin:wght@400;600", css, body)


# ---------------------------------------------------------------- D: Garamond, papers by theme
def opt_d():
    css = """
body{margin:0;background:#fff;color:#222;font:18px/1.6 'EB Garamond',Garamond,serif}
a{color:#22406e} .wrap{max-width:980px;margin:0 auto;padding:30px 32px 80px}
.nav{display:flex;justify-content:space-between;font-size:15px;color:#555;border-bottom:1px solid #e5e5e5;padding-bottom:14px}
.nav span a{margin-left:22px;color:#555;text-decoration:none}
.id{display:grid;grid-template-columns:300px 1fr;gap:44px;margin-top:40px;align-items:start}
.id img{width:300px;height:360px;object-fit:cover}
.id h1{font-weight:400;font-size:64px;line-height:1;margin:6px 0 18px}
.id .aff{font-size:21px;line-height:1.45}
.btns{display:flex;gap:10px;margin-top:24px;flex-wrap:wrap} .btns a{font:15px 'EB Garamond';border:1px solid #999;padding:5px 18px;color:#222;text-decoration:none;letter-spacing:.04em}
.bio{margin-top:40px;columns:2;column-gap:44px} .bio p{margin:0 0 12px;break-inside:avoid}
h2{font-weight:400;font-size:15px;letter-spacing:.22em;text-transform:uppercase;margin:52px 0 6px;border-bottom:1px solid #ccc;padding-bottom:8px}
h3{font-style:italic;font-weight:400;font-size:23px;margin:26px 0 8px;color:#22406e}
.pp{margin:0 0 16px;padding-left:18px;border-left:1px solid #e3e3e3}
.pp .ti{font-size:20px} .pp .ti a{color:#222}
.pp .m{font-size:16px;color:#666} .pp .sum{margin:4px 0;font-size:17px}
.pp .ln{font-size:15.5px} .pp details{font-size:15.5px;color:#22406e}
.c{margin:0 0 14px}
"""
    blocks = []
    for name, idxs in THEMES:
        items = "".join(f"""<div class="pp"><div class="ti"><a href="{first_link(P[i])}">{P[i]['title']}</a></div>
<div class="m">{coauthors(P[i])} · {status(P[i])}</div><p class="sum">{P[i]['tldr']}</p><div class="ln">{links(P[i])}{' · Coverage: ' + press(P[i]) if P[i].get('media') else ''}</div>{abstract(P[i])}</div>""" for i in idxs)
        blocks.append(f"<h3>{name}</h3>{items}")
    courses = "".join(f'<div class="c"><b>{c["title"]}</b>, {c["code"]} ({c["level"]}). {", ".join(c["semesters"])}.<br>{c["desc"]}</div>' for c in C)
    body = f"""<div class="wrap"><div class="nav"><span>Daniel Yue</span><span><a>Home</a><a>Research</a><a>Teaching</a><a href="{CV}">CV</a></span></div>
<div class="id"><img src="../../uploads/headshot-gt.jpg" alt="Daniel Yue"><div><h1>Daniel Yue</h1>
<div class="aff">Assistant Professor,<br>Information Technology Management,<br>Scheller College of Business,<br>Georgia Institute of Technology<br><span style="color:#666">{EMAIL}</span></div>
<div class="btns"><a href="{CV}">CV</a><a href="{SCHOLAR}">Google Scholar</a><a href="{SSRN}">SSRN</a></div></div></div>
<div class="bio">{bio}</div>
<h2>Research</h2>{''.join(blocks)}<h2>Teaching</h2>{courses}</div>"""
    return page("Option D: Garamond, papers by theme", "family=EB+Garamond:ital,wght@0,400;0,500;1,400", css, body)


# ---------------------------------------------------------------- E: Sidebar notebook
def opt_e():
    css = """
:root{--bg:#fbfbf9;--ink:#1e2124;--mute:#6a6f75;--line:#e4e4df;--acc:#0b6e69;--chip:#eef4f3}
body.dark{--bg:#15181b;--ink:#e6e6e3;--mute:#9aa0a6;--line:#2b3035;--acc:#5cc2bb;--chip:#1e2a2a}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.6 'IBM Plex Sans',system-ui,sans-serif}
a{color:var(--acc);text-decoration:none} a:hover{text-decoration:underline}
.grid{display:grid;grid-template-columns:280px 1fr;max-width:1180px;margin:0 auto}
aside{position:sticky;top:0;height:100vh;padding:48px 28px;border-right:1px solid var(--line)}
aside img{width:150px;height:150px;border-radius:50%;object-fit:cover;background:#f4efe3}
aside h1{font:600 24px 'IBM Plex Serif',serif;margin:18px 0 4px} aside .t{font-size:14px;color:var(--mute)}
aside ul{list-style:none;padding:0;margin:22px 0;font-size:14.5px} aside li{padding:4px 0}
aside li span{display:inline-block;width:22px;color:var(--mute);font:12px 'IBM Plex Mono',monospace}
aside .tg{margin-top:26px;font:12px 'IBM Plex Mono',monospace;color:var(--mute);cursor:pointer}
main{padding:48px 56px 80px;max-width:820px}
main nav{display:flex;gap:24px;font:500 14px 'IBM Plex Sans';border-bottom:1px solid var(--line);padding-bottom:12px;margin-bottom:26px}
main nav a{color:var(--mute)} main nav a.on{color:var(--ink);border-bottom:2px solid var(--acc);padding-bottom:11px}
.bio p{margin:0 0 12px}
h2{font:600 13px 'IBM Plex Mono',monospace;letter-spacing:.06em;color:var(--acc);margin:38px 0 12px}
.news{list-style:none;padding:0;margin:0} .news li{display:grid;grid-template-columns:84px 1fr;gap:10px;padding:5px 0;font-size:15.5px}
.news .d{font:13px 'IBM Plex Mono',monospace;color:var(--mute);padding-top:2px}
.pp{padding:16px 0;border-bottom:1px solid var(--line)} .pp .ti{font:600 17.5px/1.35 'IBM Plex Serif',serif}
.pp .m{font-size:14px;color:var(--mute);margin-top:3px} .pp .sum{margin:6px 0;font-size:15.5px}
.chips{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.chips a,.chips summary{font:12px 'IBM Plex Mono',monospace;background:var(--chip);color:var(--acc);padding:2px 9px;border-radius:3px}
.chips details{display:contents} .chips details p{flex-basis:100%;font-size:15px;color:var(--ink);margin:6px 0}
.pr{font-size:13.5px;color:var(--mute);margin-top:6px}
"""
    papers = "".join(f"""<div class="pp"><div class="ti">{p['title']}</div><div class="m">{coauthors(p)} · {status(p)}</div><p class="sum">{p['tldr']}</p>
<div class="chips">{abstract(p, 'abstract')}{''.join(f'<a href="{l["href"]}">{l["label"].lower()}</a>' for l in p.get('links', []))}</div>
{'<div class="pr">Press: ' + press(p) + '</div>' if p.get('media') else ''}</div>""" for p in P)
    news = "".join(f'<li><span class="d">{n["date"].replace("-", ".")}</span><span>{n["text"]}</span></li>' for n in N[:7])
    body = f"""<div class="grid"><aside><img src="../../uploads/avatar-ifp-2.png" alt="Illustrated portrait of Daniel Yue"><h1>Daniel Yue</h1>
<div class="t">Assistant Professor<br>Information Technology Management<br>Scheller College of Business, Georgia Tech</div>
<ul><li><span>@</span>{EMAIL}</li><li><span>cv</span><a href="{CV}">Curriculum Vitae</a></li><li><span>gs</span><a href="{SCHOLAR}">Google Scholar</a></li><li><span>ss</span><a href="{SSRN}">SSRN</a></li><li><span>rm</span>Office 4266</li></ul>
<div class="tg" onclick="document.body.classList.toggle('dark')">◐ light / dark</div></aside>
<main><nav><a class="on">About</a><a>Research</a><a>Teaching</a><a>Press</a></nav><div class="bio">{bio}</div>
<h2>news</h2><ul class="news">{news}</ul><h2>research</h2>{papers}</main></div>"""
    return page("Option E: Sidebar notebook", "family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@600&family=IBM+Plex+Mono", css, body)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for key, fn in {"a": opt_a, "b": opt_b, "c": opt_c, "d": opt_d, "e": opt_e}.items():
        (OUT / f"option-{key}.html").write_text(fn())
        print("wrote", OUT / f"option-{key}.html")
