"""
Step 5 (optional): Build the PDF edition, docs/GOI-Episodes-1-20.pdf.

Uses the same chapters as the web page (articles/epNN.md). The PDF has:
  - bookmarks: Contents, Framework index, each chapter, and each chapter's sections
  - a clickable contents page and framework index (links jump to the chapter)
  - "Watch on YouTube" links on every chapter
  - page numbers

Needs Node.js with Playwright and Chromium (render_pdf.js does the rendering).
"""

import html
import os
import re
import subprocess

from build_site import ARTICLE_DIR, META_DIR, parse_article
from frameworks import ALL, BFR_STEPS, SIX_SECRETS
from get_videos import load_episodes

import json

HERE = os.path.dirname(os.path.abspath(__file__))
PRINT_HTML = os.path.join(HERE, "data", "print.html")
OUT_PDF = os.path.join(HERE, "docs", "GOI-Episodes-1-20.pdf")
TITLE = "The Game of Impossible"


def load_chapters():
    episodes = {e["episode"]: e for e in load_episodes()}
    chapters = []
    for fn in sorted(os.listdir(ARTICLE_DIR)):
        if fn.endswith(".md"):
            c = parse_article(os.path.join(ARTICLE_DIR, fn))
            c["url"] = episodes.get(c["episode"], {}).get("url", "")
            mp = os.path.join(META_DIR, f"ep{c['episode']:02d}.json")
            c["yt_title"] = json.load(open(mp)).get("title", "") if os.path.exists(mp) else ""
            chapters.append(c)
    return sorted(chapters, key=lambda c: c["episode"])


def tag(code):
    kind = "s" if code.startswith("S") else "b"
    return f'<span class="tag {kind}">{code} · {html.escape(ALL[code][0])}</span>'


def build_html(chapters):
    total = sum(c["minutes"] for c in chapters)
    n_long = sum(c.get("read_type") == "long" for c in chapters)

    toc = "".join(
        f'<li><a href="#ep{c["episode"]}"><span class="n">{c["episode"]}</span>'
        f'<span class="t">{html.escape(c["headline"])}</span>'
        f'<span class="m">{"Long read" if c.get("read_type") == "long" else "Digest"} · {c["minutes"]} min</span></a>'
        f'<div class="tags">{"".join(tag(x) for x in c.get("frameworks", []))}</div></li>'
        for c in chapters)

    def fw_rows(items):
        rows = []
        for code, name, desc in items:
            eps = [c for c in chapters if code in c.get("frameworks", [])]
            links = ", ".join(f'<a href="#ep{c["episode"]}">Ep {c["episode"]}</a>' for c in eps) or "—"
            rows.append(f'<tr><td class="code">{code}</td><td><b>{html.escape(name)}</b><br>'
                        f'<span class="d">{html.escape(desc)}</span></td><td class="eps">{links}</td></tr>')
        return "".join(rows)

    body = []
    for c in chapters:
        n = c["episode"]
        kind = "Long read" if c.get("read_type") == "long" else "Digest"
        yt = (f'<a href="{c["url"]}">Watch on YouTube</a>' if c["url"] else "")
        orig = html.escape(c["yt_title"]) if c["yt_title"] else f"Episode {n}"
        body.append(f'''
<section class="chapter" id="ep{n}">
  <p class="kicker">Episode {n} · {kind} · {c["minutes"]} min read</p>
  <h1>{n}. {html.escape(c["headline"])}</h1>
  <p class="standfirst">{html.escape(c.get("standfirst", ""))}</p>
  <p class="orig">“{orig}” · {yt}</p>
  <div class="tags">{"".join(tag(x) for x in c.get("frameworks", []))}</div>
  <div class="prose">{c["body_html"]}</div>
</section>''')

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{TITLE}: Episodes 1–20, a reader's digest</title>
<style>
@page {{ size: A4; }}
@page :first {{ margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; color: #1d1d1f; font: 10.8pt/1.55 Georgia, "Bitstream Charter", Charter, "DejaVu Serif", serif; }}
.sans, .kicker, .orig, .tag, .m, .n, .cover .eyebrow, .cover .meta, th, .code, .eps, .note {{ font-family: Inter, "Helvetica Neue", Arial, sans-serif; }}
a {{ color: #b4441c; text-decoration: none; }}
.cover {{ height: 297mm; padding: 60mm 24mm 24mm; background: #1f2a2e; color: #f3efe6; break-after: page; position: relative; }}
.cover .eyebrow {{ text-transform: uppercase; letter-spacing: .14em; font-size: 9pt; color: #e8794f; margin: 0 0 8mm; }}
.cover .title {{ font-size: 44pt; line-height: 1.05; font-weight: 700; margin: 0 0 8mm; }}
.cover .sub {{ font-size: 15pt; line-height: 1.45; color: #d7d1c4; max-width: 140mm; margin: 0 0 14mm; }}
.cover .meta {{ font-size: 9.5pt; color: #b8b2a5; line-height: 1.7; }}
.cover .foot {{ position: absolute; bottom: 24mm; left: 24mm; right: 24mm; font: 8.5pt/1.6 Inter, sans-serif; color: #9e988b; }}
h1 {{ font-size: 24pt; line-height: 1.12; margin: 0 0 4mm; font-weight: 700; }}
.front {{ break-before: page; }}
.front h1 {{ font-size: 20pt; margin-bottom: 6mm; }}
.toc {{ list-style: none; padding: 0; margin: 0; }}
.toc li {{ padding: 2.4mm 0; border-top: 0.4pt solid #ddd8cc; break-inside: avoid; }}
.toc a {{ display: flex; gap: 4mm; color: inherit; align-items: baseline; }}
.toc .n {{ width: 7mm; color: #b4441c; font-weight: 600; font-size: 10pt; }}
.toc .t {{ flex: 1; font-size: 11.5pt; }}
.toc .m {{ font-size: 8.5pt; color: #6b6b70; white-space: nowrap; }}
.toc .tags {{ margin: 1.2mm 0 0 11mm; }}
.tags {{ display: flex; flex-wrap: wrap; gap: 1.5mm; }}
.tag {{ font-size: 7.5pt; padding: 0.4mm 2mm; border-radius: 3mm; border: 0.6pt solid currentColor; }}
.tag.s {{ color: #b4441c; }} .tag.b {{ color: #1f5f8b; }}
.note {{ font-size: 9pt; color: #6b6b70; margin: 0 0 5mm; }}
table {{ width: 100%; border-collapse: collapse; font-size: 9.8pt; margin-bottom: 8mm; }}
th {{ text-align: left; font-size: 8pt; text-transform: uppercase; letter-spacing: .08em; color: #6b6b70; padding: 0 2mm 2mm; border-bottom: 0.8pt solid #1d1d1f; }}
td {{ padding: 2.2mm 2mm; border-bottom: 0.4pt solid #ddd8cc; vertical-align: top; }}
tr {{ break-inside: avoid; }}
td.code {{ font-weight: 600; width: 10mm; }} td.eps {{ width: 42mm; font-size: 9pt; }}
.d {{ color: #55555a; font-size: 9pt; }}
h2.fwh {{ font-size: 13pt; margin: 6mm 0 2mm; }}
.chapter {{ break-before: page; }}
.kicker {{ font-size: 8.5pt; text-transform: uppercase; letter-spacing: .1em; color: #b4441c; margin: 0 0 3mm; }}
.standfirst {{ font-size: 13pt; font-style: italic; color: #55555a; margin: 0 0 3mm; line-height: 1.4; }}
.orig {{ font-size: 8.5pt; color: #6b6b70; margin: 0 0 3mm; }}
.chapter > .tags {{ margin-bottom: 6mm; }}
.prose h2 {{ font-size: 14pt; margin: 7mm 0 2mm; break-after: avoid; }}
.prose h3 {{ font-size: 12pt; margin: 5mm 0 1.5mm; break-after: avoid; }}
.prose p {{ margin: 0 0 3mm; orphans: 3; widows: 3; }}
.prose blockquote {{ margin: 4mm 0; padding-left: 5mm; border-left: 1.5pt solid #b4441c; font-size: 12pt; break-inside: avoid; }}
.prose ul, .prose ol {{ padding-left: 6mm; margin: 0 0 3mm; }}
.prose li {{ margin-bottom: 1.2mm; }}
</style></head><body>

<div class="cover">
  <p class="eyebrow">A reader's digest · Episodes 1–{len(chapters)}</p>
  <div class="title">{TITLE}</div>
  <p class="sub">Conversations between Idris Jala and his son Leon on achieving what looks impossible, for individuals and for leaders of countries, companies, NGOs, schools and families.</p>
  <p class="meta">{len(chapters)} chapters · {n_long} long reads · about {total/60:.1f} hours of reading</p>
  <div class="foot">Chapters were written with Claude from the episode transcripts and condensed for reading. Quotes are cleaned of filler words. Figures and results are as stated by the speakers, not independently checked. Watch the original episodes for the full conversations.</div>
</div>

<section class="front" id="contents">
  <h1>Contents</h1>
  <p class="note">Click a chapter to jump to it. Long reads cover one or more of the 6 Secrets of Transformation (orange) or the 8-Step Big Fast Results methodology (blue).</p>
  <ol class="toc">{toc}</ol>
</section>

<section class="front" id="frameworks">
  <h1>Framework index</h1>
  <p class="note">Where each secret and step is discussed. Framework definitions: PEMANDU Associates, “6 Secrets of Transformation” and “8-Step BFR Methodology”.</p>
  <h2 class="fwh">The 6 Secrets of Transformation</h2>
  <table><tr><th></th><th>Secret</th><th>Chapters</th></tr>{fw_rows(SIX_SECRETS)}</table>
  <h2 class="fwh">The 8-Step Big Fast Results (BFR) methodology</h2>
  <table><tr><th></th><th>Step</th><th>Chapters</th></tr>{fw_rows(BFR_STEPS)}</table>
</section>

{"".join(body)}
</body></html>"""


def build():
    chapters = load_chapters()
    os.makedirs(os.path.dirname(PRINT_HTML), exist_ok=True)
    os.makedirs(os.path.dirname(OUT_PDF), exist_ok=True)
    open(PRINT_HTML, "w").write(build_html(chapters))
    subprocess.run(["node", os.path.join(HERE, "render_pdf.js"), PRINT_HTML, OUT_PDF,
                    f"{TITLE} · Episodes 1–20"], check=True)
    fix_bookmarks(PRINT_HTML, OUT_PDF)
    print(f"Wrote {OUT_PDF}")


def fix_bookmarks(html_path, pdf_path):
    """Chromium builds bookmark titles from rendered lines, so wrapped headings lose
    a space ("CannotHit") or repeat. Replace every title with the heading text from
    the HTML (same order), and set the PDF's title metadata."""
    from pypdf import PdfWriter
    from pypdf.generic import NameObject, TextStringObject

    src = open(html_path).read()
    titles = [html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
              for m in re.finditer(r"<h([1-6])[^>]*>(.*?)</h\1>", src, re.S)]
    writer = PdfWriter(clone_from=pdf_path)
    items = []

    def walk(node):
        while node is not None:
            node = node.get_object()
            items.append(node)
            if "/First" in node:
                walk(node["/First"])
            node = node.get("/Next")

    outlines = writer._root_object.get("/Outlines")
    if outlines is not None and "/First" in outlines.get_object():
        walk(outlines.get_object()["/First"])
    if len(items) != len(titles):
        print(f"  ⚠ {len(items)} bookmarks vs {len(titles)} headings; titles left as rendered")
    else:
        for item, title in zip(items, titles):
            item[NameObject("/Title")] = TextStringObject(title)
    writer.add_metadata({"/Title": f"{TITLE}: Episodes 1–20, a reader's digest",
                         "/Author": "Idris Jala and Leon Jala (podcast); digest written with Claude"})
    writer._root_object[NameObject("/PageMode")] = NameObject("/UseOutlines")
    writer.write(pdf_path)


if __name__ == "__main__":
    build()
