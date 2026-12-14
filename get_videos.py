"""
Step 1: Load the GOI episode list and fetch each episode's title and description.

Episodes come from episodes.txt (a fixed list, not "latest per channel").
Titles and descriptions come from Supadata's YouTube metadata endpoint, so no
YouTube Data API key is needed. Results are cached in data/metadata/epNN.json.
"""

import json
import os
import re
import time

import requests
from dotenv import load_dotenv

load_dotenv()
SUPADATA_API_KEY = os.getenv("SUPADATA_API_KEY", "")
HERE = os.path.dirname(os.path.abspath(__file__))
EPISODES_FILE = os.path.join(HERE, "episodes.txt")
META_DIR = os.path.join(HERE, "data", "metadata")
VIDEO_URL = "https://api.supadata.ai/v1/youtube/video"


def video_id_from_url(url):
    m = re.search(r"(?:v=|youtu\.be/|/shorts/|/live/)([A-Za-z0-9_-]{11})", url)
    if not m:
        raise ValueError(f"Can't find a video ID in {url}")
    return m.group(1)


def load_episodes():
    """Read episodes.txt -> list of {episode, video_id, url}."""
    episodes = []
    with open(EPISODES_FILE) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            num, url = line.split(maxsplit=1)
            vid = video_id_from_url(url)
            episodes.append({
                "episode": int(num),
                "video_id": vid,
                "url": f"https://www.youtube.com/watch?v={vid}",
            })
    ids = [e["video_id"] for e in episodes]
    if len(ids) != len(set(ids)):
        raise ValueError("episodes.txt lists the same video twice")
    return episodes


def fetch_metadata(video_id):
    resp = requests.get(
        VIDEO_URL,
        params={"id": video_id},
        headers={"x-api-key": SUPADATA_API_KEY},
        timeout=60,
    )
    if resp.status_code != 200:
        print(f"  ⚠ metadata error {resp.status_code}: {resp.text[:200]}")
        return None
    return resp.json()


def main():
    os.makedirs(META_DIR, exist_ok=True)
    episodes = load_episodes()
    print(f"{len(episodes)} episodes in episodes.txt\n")
    for ep in episodes:
        cache = os.path.join(META_DIR, f"ep{ep['episode']:02d}.json")
        if os.path.exists(cache):
            meta = json.load(open(cache))
        else:
            meta = fetch_metadata(ep["video_id"])
            if meta:
                json.dump(meta, open(cache, "w"), indent=2, ensure_ascii=False)
            time.sleep(1)
        meta = meta or {}
        ep["title"] = meta.get("title", f"Episode {ep['episode']}")
        ep["description"] = meta.get("description", "")
        ep["channel"] = (meta.get("channel") or {}).get("name", "The Game Of Impossible")
        ep["duration"] = meta.get("duration")
        ep["upload_date"] = meta.get("uploadDate")
        print(f"  Ep {ep['episode']:>2}: {ep['title']}")
    return episodes


if __name__ == "__main__":
    main()
