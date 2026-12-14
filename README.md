# GOI to Ebook: *The Game of Impossible*, Episodes 1–20 as a readable digest

Turns the first 20 episodes of **The Game of Impossible**, the podcast by Idris Jala
and his son Leon Jala, into a web page you can read: one chapter per episode, with a
contents list, reading times and a framework filter.

Adapted from Zara Zhang's [youtube-to-ebook](https://github.com/zarazhangrui/youtube-to-ebook) (MIT).

## How chapters are written
- **Digest (10–15 min read)** for general episodes.
- **Full long read** when Idris and Leon substantively discuss any of PEMANDU's
  **6 Secrets of Transformation** or the **8-Step Big Fast Results (BFR) methodology**.
  Each long read gets a badge for every secret or step it covers (see `frameworks.py`).
- The full writing brief is in [`STYLE_GUIDE.md`](STYLE_GUIDE.md).

## Pipeline
| Step | File | What it does |
|---|---|---|
| 1 | `episodes.txt`, `get_videos.py` | The fixed list of 20 episodes, plus titles and descriptions from Supadata |
| 2 | `get_transcripts.py` | Fetches transcripts through Supadata and caches them in `data/transcripts/` (not committed) |
| 3 | `write_articles.py` | Claude writes `articles/epNN.md` following the style guide. Optional: chapters can also be written in a Claude session |
| 4 | `build_site.py` | `articles/*.md` → `docs/index.html` |
| 5 | `build_pdf.py` + `render_pdf.js` | `articles/*.md` → `docs/GOI-Episodes-1-20.pdf`, with bookmarks for every chapter and section, a clickable contents page and framework index, and YouTube links (needs Node.js + Playwright) |

## Run it
```bash
pip install -r requirements.txt
cp .env.example .env     # add your SUPADATA_API_KEY (and ANTHROPIC_API_KEY if you want step 3 automated)
python main.py           # everything
python main.py --site    # just rebuild the web page after editing a chapter
python build_pdf.py      # rebuild the PDF edition
```

## Publish the page
In the repository's GitHub settings, go to **Pages**, then **Deploy from branch**, and choose `main` and `/docs`.

## Changes from the original
- A fixed episode list replaces "latest video per channel", so no YouTube Data API key is needed.
- A GOI-specific writing brief, with the two-tier length rule and framework tagging.
- Output is a web page instead of a weekly email or EPUB. The email, dashboard and macOS/GitHub
  scheduling files were removed.
- Transcripts, metadata and chapters are cached, and chapters are never overwritten without `--force`.
