"""
Step 2: Fetch each episode's transcript through the Supadata API.

YouTube blocks most cloud servers, so the transcripts come through Supadata.
They are cached in data/transcripts/epNN.txt, so re-running costs no credits.
Long videos may be processed asynchronously: Supadata then returns a jobId,
which this script polls until the transcript is ready.
"""

import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()
SUPADATA_API_KEY = os.getenv("SUPADATA_API_KEY", "")
HERE = os.path.dirname(os.path.abspath(__file__))
TRANSCRIPT_DIR = os.path.join(HERE, "data", "transcripts")
TRANSCRIPT_URL = "https://api.supadata.ai/v1/transcript"
HEADERS = {"x-api-key": SUPADATA_API_KEY}


def _text_from(data):
    content = data.get("content")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):  # segments
        return " ".join(seg.get("text", "") for seg in content).strip()
    return None


def get_transcript(video_url):
    params = {"url": video_url, "text": "true", "lang": "en", "mode": "auto"}
    resp = requests.get(TRANSCRIPT_URL, params=params, headers=HEADERS, timeout=120)

    if resp.status_code == 202:  # async job for long videos
        job_id = resp.json().get("jobId")
        for _ in range(60):
            time.sleep(5)
            job = requests.get(f"{TRANSCRIPT_URL}/{job_id}", headers=HEADERS, timeout=60)
            data = job.json()
            status = data.get("status")
            if status == "completed":
                return _text_from(data.get("result", data))
            if status == "failed":
                print(f"  ⚠ job failed: {data.get('error')}")
                return None
        print("  ⚠ job timed out")
        return None

    if resp.status_code == 200:
        return _text_from(resp.json())

    print(f"  ⚠ transcript error {resp.status_code}: {resp.text[:200]}")
    return None


def get_transcripts_for_videos(episodes):
    os.makedirs(TRANSCRIPT_DIR, exist_ok=True)
    for ep in episodes:
        path = os.path.join(TRANSCRIPT_DIR, f"ep{ep['episode']:02d}.txt")
        if os.path.exists(path):
            ep["transcript"] = open(path).read()
            print(f"  Ep {ep['episode']:>2}: cached ({len(ep['transcript'].split())} words)")
            continue
        text = get_transcript(ep["url"])
        if text:
            open(path, "w").write(text)
            print(f"  Ep {ep['episode']:>2}: ✓ {len(text.split())} words")
        else:
            print(f"  Ep {ep['episode']:>2}: ✗ no transcript")
        ep["transcript"] = text
        time.sleep(1)
    return [e for e in episodes if e.get("transcript")]


if __name__ == "__main__":
    from get_videos import main as load
    get_transcripts_for_videos(load())
