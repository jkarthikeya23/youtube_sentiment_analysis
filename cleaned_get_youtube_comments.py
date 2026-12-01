"""Backward-compatible entry point for collecting YouTube comments.

Configure YOUTUBE_API_KEY in the environment (or a local .env file).
For the full workflow, prefer: python -m youtube_sentiment.cli --video-ids ID
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import pandas as pd

# Support running this compatibility script directly from a source checkout.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from youtube_sentiment.collector import collect_comments


def get_comments(video_ids=None, max_results=100, order="time"):
    """Return collected comments as a dictionary of lists.

    video_ids must be a sequence of YouTube video IDs. The legacy implementation
    accidentally defaulted to an undefined channelId; explicit video IDs are safer.
    """
    if not video_ids:
        raise ValueError("Pass at least one YouTube video ID using video_ids.")
    return collect_comments(video_ids=video_ids, max_results=max_results, order=order).to_dict(orient="list")


def main():
    parser = argparse.ArgumentParser(description="Collect public YouTube video comments.")
    parser.add_argument("--video-ids", nargs="+", required=True, help="YouTube video IDs")
    parser.add_argument("--output", default="data/raw/youtube_comments.csv")
    parser.add_argument("--max-results", type=int, default=100)
    args = parser.parse_args()

    frame = collect_comments(args.video_ids, max_results=args.max_results)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    print(f"Saved {len(frame)} comments to {output}")


if __name__ == "__main__":
    main()
