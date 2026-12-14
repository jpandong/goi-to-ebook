"""
Step 3: Turn each transcript into a chapter with Claude, following STYLE_GUIDE.md.

Chapters are saved as articles/epNN.md. An existing chapter is never overwritten
unless you pass --force, so hand-edited chapters are safe.
Needs ANTHROPIC_API_KEY. Without one, chapters can be written by hand (or in a
Claude session) by following STYLE_GUIDE.md, and the site builder works the same.
"""

import os
import sys

from dotenv import load_dotenv

load_dotenv()
HERE = os.path.dirname(os.path.abspath(__file__))
ARTICLE_DIR = os.path.join(HERE, "articles")
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")


def build_prompt(ep):
    guide = open(os.path.join(HERE, "STYLE_GUIDE.md")).read()
    return f"""{guide}

---
EPISODE NUMBER: {ep['episode']}
YOUTUBE TITLE: {ep['title']}
URL: {ep['url']}

DESCRIPTION:
{ep.get('description', '')}

TRANSCRIPT:
{ep['transcript']}
---

Write the chapter for this episode now, following the style guide exactly.
Return only the markdown (front matter first)."""


def write_article(ep, client):
    msg = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": build_prompt(ep)}],
    )
    return "".join(b.text for b in msg.content if b.type == "text").strip()


def write_articles_for_videos(episodes, force=False):
    import anthropic
    client = anthropic.Anthropic()
    os.makedirs(ARTICLE_DIR, exist_ok=True)
    for ep in episodes:
        path = os.path.join(ARTICLE_DIR, f"ep{ep['episode']:02d}.md")
        if os.path.exists(path) and not force:
            print(f"  Ep {ep['episode']:>2}: chapter exists, skipping")
            continue
        print(f"  Ep {ep['episode']:>2}: writing…")
        text = write_article(ep, client)
        open(path, "w").write(text + "\n")


if __name__ == "__main__":
    from get_videos import main as load
    from get_transcripts import get_transcripts_for_videos
    write_articles_for_videos(get_transcripts_for_videos(load()), force="--force" in sys.argv)
