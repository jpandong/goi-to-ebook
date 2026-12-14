"""
Step 4: Build the web page from articles/epNN.md -> docs/index.html.

docs/index.html is a single self-contained page: a cover, a contents list with
reading times and framework badges, a framework filter, and one chapter per
episode. It can be opened directly or served with GitHub Pages (folder: /docs).
"""

import html
import json
import os
import re
from datetime import date

import markdown

from frameworks import ALL, BFR_STEPS, SIX_SECRETS
from get_videos import load_episodes

HERE = os.path.dirname(os.path.abspath(__file__))
ARTICLE_DIR = os.path.join(HERE, "articles")
META_DIR = os.path.join(HERE, "data", "metadata")
OUT = os.path.join(HERE, "docs", "index.html")
WPM = 230  # reading speed used for "x min read"


def parse_article(path):
    text = open(path).read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path}: missing front matter")
    front, body = m.groups()
    meta = {}
    for line in front.splitlines():
        line = line.split("#", 1)[0].strip() if not line.strip().startswith(("headline", "standfirst")) else line.strip()
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = v.strip()
        if k.strip() == "frameworks":
            v = [x.strip() for x in v.strip("[]").split(",") if x.strip()]
            unknown = [x for x in v if x not in ALL]
            if unknown:
                raise ValueError(f"{path}: unknown framework codes {unknown}")
        meta[k.strip()] = v
    meta["episode"] = int(meta["episode"])
    meta["minutes"] = max(1, round(len(body.split()) / WPM))
    meta["body_html"] = markdown.markdown(body, extensions=["extra", "smarty"])
    return meta


def badge(code):
    name, desc = ALL[code]
    kind = "secret" if code.startswith("S") else "bfr"
    return (f'<span class="badge {kind}" title="{html.escape(desc)}">'
            f'{code} · {html.escape(name)}</span>')


def build():
    episodes = {e["episode"]: e for e in load_episodes()}
    chapters = []
    for fn in sorted(os.listdir(ARTICLE_DIR)):
        if not fn.endswith(".md"):
            continue
        a = parse_article(os.path.join(ARTICLE_DIR, fn))
        ep = episodes.get(a["episode"], {})
        a["url"] = ep.get("url", "")
        meta_path = os.path.join(META_DIR, f"ep{a['episode']:02d}.json")
        a["yt_title"] = json.load(open(meta_path)).get("title", "") if os.path.exists(meta_path) else ""
        chapters.append(a)
    chapters.sort(key=lambda c: c["episode"])

    toc, body = [], []
    for c in chapters:
        n = c["episode"]
        badges = "".join(badge(x) for x in c.get("frameworks", []))
        kind = "Long read" if c.get("read_type") == "long" else "Digest"
        codes = " ".join(c.get("frameworks", []))
        toc.append(
            f'<li data-fw="{codes}"><a href="#ep{n}"><span class="num">{n:02d}</span>'
            f'<span class="t">{html.escape(c["headline"])}</span>'
            f'<span class="m">{kind} · {c["minutes"]} min</span></a>'
            f'<div class="badges">{badges}</div></li>')
        yt = f' · <a href="{c["url"]}" target="_blank" rel="noopener">Watch on YouTube</a>' if c["url"] else ""
        orig = f'<p class="orig">Episode {n}: “{html.escape(c["yt_title"])}”{yt}</p>' if c["yt_title"] else f'<p class="orig">Episode {n}{yt}</p>'
        body.append(f'''
<article id="ep{n}" data-fw="{codes}">
  <p class="kicker">Episode {n} · {kind} · {c["minutes"]} min read</p>
  <h2 class="headline">{html.escape(c["headline"])}</h2>
  <p class="standfirst">{html.escape(c.get("standfirst", ""))}</p>
  {orig}
  <div class="badges">{badges}</div>
  <div class="prose">{c["body_html"]}</div>
  <p class="top"><a href="#contents">↑ Contents</a></p>
</article>''')

    filters = "".join(
        f'<button data-code="{code}" title="{html.escape(desc)}">{code} · {html.escape(name)}</button>'
        for code, name, desc in SIX_SECRETS + BFR_STEPS)
    total = sum(c["minutes"] for c in chapters)

    page = TEMPLATE.format(
        count=len(chapters), total_hours=f"{total/60:.1f}", toc="\n".join(toc),
        chapters="\n".join(body), filters=filters, built=date.today().strftime("%d %B %Y"))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(page)
    print(f"Wrote {OUT} ({len(chapters)} chapters, ~{total} min of reading)")


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Game of Impossible: Episodes 1–20, a reader's digest</title>
<meta name="claude:search" content="A long-form reading digest of the first twenty episodes of The Game of Impossible podcast with Idris Jala and Leon Jala, one magazine-style chapter per episode. Readers browse a contents list with reading times and filter chapters by the 6 Secrets of Transformation and the 8-Step Big Fast Results methodology. Set like a serif magazine on a warm paper background.">
<style>
:root {{ --ink:#1d1d1f; --muted:#6b6b70; --line:#e4e1da; --paper:#fbfaf7; --accent:#b4441c; --bfr:#1f5f8b; }}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme=light]) {{ --ink:#ecebe8; --muted:#a3a29e; --line:#34332f; --paper:#171715; --accent:#e8794f; --bfr:#6aa8d6; }}
}}
:root[data-theme=dark] {{ --ink:#ecebe8; --muted:#a3a29e; --line:#34332f; --paper:#171715; --accent:#e8794f; --bfr:#6aa8d6; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--paper); color:var(--ink);
  font:18px/1.65 Georgia, "Iowan Old Style", "Times New Roman", serif; }}
.wrap {{ max-width:720px; margin:0 auto; padding:0 22px; }}
header.cover {{ padding:72px 0 40px; border-bottom:1px solid var(--line); }}
.eyebrow, .kicker, .m, .badge, button, .orig, .meta, .top {{ font-family: -apple-system, "Segoe UI", Roboto, sans-serif; }}
.eyebrow {{ text-transform:uppercase; letter-spacing:.12em; font-size:12px; color:var(--accent); margin:0 0 12px; }}
h1 {{ font-size:44px; line-height:1.1; margin:0 0 14px; font-weight:600; }}
.lede {{ font-size:20px; color:var(--muted); margin:0 0 18px; }}
.meta {{ font-size:14px; color:var(--muted); }}
nav#contents {{ padding:36px 0; border-bottom:1px solid var(--line); }}
nav h2, .fw h2 {{ font:600 13px/1 -apple-system, "Segoe UI", sans-serif; text-transform:uppercase; letter-spacing:.1em; color:var(--muted); margin:0 0 14px; }}
nav ol {{ list-style:none; padding:0; margin:0; }}
nav li {{ padding:12px 0; border-top:1px solid var(--line); }}
nav li a {{ display:grid; grid-template-columns:36px 1fr auto; gap:10px; align-items:baseline; color:inherit; text-decoration:none; }}
nav li a:hover .t {{ color:var(--accent); }}
.num {{ font:600 14px -apple-system, sans-serif; color:var(--accent); }}
.m {{ font-size:13px; color:var(--muted); white-space:nowrap; }}
nav .badges {{ margin:6px 0 0 46px; }}
.badges {{ display:flex; flex-wrap:wrap; gap:6px; }}
.badge {{ font-size:12px; padding:2px 8px; border-radius:999px; border:1px solid currentColor; }}
.badge.secret {{ color:var(--accent); }} .badge.bfr {{ color:var(--bfr); }}
.fw {{ padding:28px 0; border-bottom:1px solid var(--line); }}
.fw p {{ font-size:15px; color:var(--muted); margin:0 0 12px; }}
.fw button {{ font-size:12px; margin:0 6px 6px 0; padding:4px 10px; border-radius:999px; cursor:pointer;
  background:transparent; color:var(--ink); border:1px solid var(--line); }}
.fw button[data-code^="S"].on {{ background:var(--accent); color:#fff; border-color:var(--accent); }}
.fw button[data-code^="B"].on {{ background:var(--bfr); color:#fff; border-color:var(--bfr); }}
.hidden {{ display:none !important; }}
article {{ padding:64px 0 32px; border-bottom:1px solid var(--line); }}
.kicker {{ font-size:13px; text-transform:uppercase; letter-spacing:.08em; color:var(--accent); margin:0 0 10px; }}
.headline {{ font-size:34px; line-height:1.15; margin:0 0 12px; font-weight:600; }}
.standfirst {{ font-size:21px; font-style:italic; color:var(--muted); margin:0 0 12px; }}
.orig {{ font-size:13px; color:var(--muted); margin:0 0 12px; }}
.orig a, .top a {{ color:var(--accent); }}
.prose h2 {{ font-size:24px; margin:40px 0 8px; }}
.prose h3 {{ font-size:20px; margin:28px 0 6px; }}
.prose blockquote {{ margin:24px 0; padding:2px 0 2px 20px; border-left:3px solid var(--accent); font-size:20px; }}
.prose ul {{ padding-left:22px; }}
.top {{ font-size:13px; margin-top:32px; }}
footer a {{ color:var(--accent); }}
footer {{ padding:40px 0 80px; font:13px/1.6 -apple-system, sans-serif; color:var(--muted); }}
@media (max-width:560px) {{ h1 {{ font-size:34px; }} .headline {{ font-size:28px; }} body {{ font-size:17px; }} }}
@media print {{ nav#contents, .fw, .top {{ display:none; }} article {{ break-before:page; }} }}
</style>
</head>
<body>
<div class="wrap">
<header class="cover">
  <p class="eyebrow">A reader's digest · Episodes 1–{count}</p>
  <h1>The Game of Impossible</h1>
  <p class="lede">Conversations between Idris Jala and his son Leon on achieving what looks impossible, for individuals and for leaders of countries, companies, NGOs, schools and families.</p>
  <p class="meta">{count} chapters · about {total_hours} hours of reading · Built {built}</p>
</header>

<section class="fw">
  <h2>Filter by framework</h2>
  <p>Chapters where Idris and Leon discuss one of the 6 Secrets of Transformation (orange) or the 8-Step Big Fast Results methodology (blue) are full long reads. Pick one to see where it comes up.</p>
  {filters}
</section>

<nav id="contents">
  <h2>Contents</h2>
  <ol>
{toc}
  </ol>
</nav>

{chapters}

<footer>
  Chapters were written with Claude from the episode transcripts and condensed for reading. Quotes are cleaned of filler words. Figures and results are as stated by the speakers, not independently checked. Watch the original episodes for the full conversations.<br>
  Framework definitions: PEMANDU Associates, “6 Secrets of Transformation” and “8-Step BFR Methodology”.<br>
  Built with a GOI adaptation of <a href="https://github.com/zarazhangrui/youtube-to-ebook">youtube-to-ebook</a>.
</footer>
</div>
<script>
const on = new Set();
document.querySelectorAll('.fw button').forEach(b => b.addEventListener('click', () => {{
  const c = b.dataset.code;
  on.has(c) ? on.delete(c) : on.add(c);
  b.classList.toggle('on');
  document.querySelectorAll('[data-fw]').forEach(el => {{
    const codes = el.dataset.fw.split(' ').filter(Boolean);
    el.classList.toggle('hidden', on.size > 0 && ![...on].some(x => codes.includes(x)));
  }});
}}));
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
