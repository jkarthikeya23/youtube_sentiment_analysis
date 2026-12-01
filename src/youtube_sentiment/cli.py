"""Command-line interface for the sentiment pipeline."""
from __future__ import annotations

import argparse

from youtube_sentiment.pipeline import run_pipeline


def main():
    parser = argparse.ArgumentParser(description="Collect and analyze YouTube comment sentiment.")
    parser.add_argument("--input", help="Existing comments CSV (does not require an API key)")
    parser.add_argument("--video-ids", nargs="+", help="YouTube video IDs to collect")
    parser.add_argument("--output", default="data/processed/analyzed_comments.csv")
    parser.add_argument("--database", default="data/youtube_comments.db")
    parser.add_argument("--max-results", type=int, default=100)
    args = parser.parse_args()
    run_pipeline(
        input_csv=args.input,
        video_ids=args.video_ids,
        output_csv=args.output,
        database_path=args.database,
        max_results=args.max_results,
    )


if __name__ == "__main__":
    main()
