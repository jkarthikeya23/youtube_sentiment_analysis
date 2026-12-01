"""Orchestrate input loading, sentiment scoring, CSV export, and SQLite storage."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from youtube_sentiment.collector import collect_comments
from youtube_sentiment.sentiment import analyze_comments
from youtube_sentiment.storage import save_to_sqlite


def run_pipeline(input_csv: str | None = None, video_ids: list[str] | None = None,
                 output_csv: str = "data/processed/analyzed_comments.csv",
                 database_path: str = "data/youtube_comments.db",
                 max_results: int = 100) -> pd.DataFrame:
    if input_csv:
        source = pd.read_csv(input_csv)
    elif video_ids:
        source = collect_comments(video_ids=video_ids, max_results=max_results)
    else:
        raise ValueError("Provide input_csv or at least one video_id.")

    analyzed = analyze_comments(source)
    output = Path(output_csv)
    output.parent.mkdir(parents=True, exist_ok=True)
    analyzed.to_csv(output, index=False)
    count = save_to_sqlite(analyzed, database_path)
    print(f"Analyzed {len(analyzed)} comments; saved {count} rows to {database_path}")
    print(f"CSV written to {output}")
    return analyzed
