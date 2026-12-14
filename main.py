"""
The Game of Impossible -> readable digest.

  1. get_videos.py       episodes.txt + Supadata metadata (titles, descriptions)
  2. get_transcripts.py  Supadata transcripts, cached in data/transcripts/
  3. write_articles.py   Claude writes articles/epNN.md following STYLE_GUIDE.md
                         (skipped without ANTHROPIC_API_KEY; existing chapters are kept)
  4. build_site.py       articles/*.md -> docs/index.html

Usage:  python main.py            # run everything
        python main.py --site     # only rebuild the web page
"""

import os
import sys

from dotenv import load_dotenv

load_dotenv()


def run():
    if "--site" not in sys.argv:
        from get_videos import main as load_episodes
        from get_transcripts import get_transcripts_for_videos

        print("STEP 1: Episodes\n")
        episodes = load_episodes()
        print("\nSTEP 2: Transcripts\n")
        episodes = get_transcripts_for_videos(episodes)

        print("\nSTEP 3: Chapters\n")
        if os.getenv("ANTHROPIC_API_KEY"):
            from write_articles import write_articles_for_videos
            write_articles_for_videos(episodes, force="--force" in sys.argv)
        else:
            print("  No ANTHROPIC_API_KEY. Using the chapters already in articles/.")

    print("\nSTEP 4: Web page\n")
    from build_site import build
    build()


if __name__ == "__main__":
    run()
