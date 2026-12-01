"""SQLite persistence for analyzed YouTube comments."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


def save_to_sqlite(frame: pd.DataFrame, database_path: str | Path) -> int:
    """Create the comments table and insert/replace analyzed records."""
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = frame.copy()
    if "comment_id" not in data.columns:
        data["comment_id"] = None
    # Use a generated stable key for CSV-only records without YouTube IDs.
    missing = data["comment_id"].isna() | data["comment_id"].astype(str).eq("")
    data.loc[missing, "comment_id"] = [
        f"csv-row-{index}" for index in data.index[missing]
    ]
    data = data.where(pd.notna(data), None)

    with sqlite3.connect(path) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                comment_id TEXT PRIMARY KEY,
                video_id TEXT,
                video_title TEXT,
                comment TEXT,
                cleaned_comment TEXT,
                author_name TEXT,
                author_channel_url TEXT,
                published_at TEXT,
                like_count INTEGER,
                reply_count INTEGER,
                vader_compound REAL,
                vader_positive REAL,
                vader_neutral REAL,
                vader_negative REAL,
                textblob_polarity REAL,
                sentiment TEXT
            )
        """)
        columns = [
            "comment_id", "video_id", "video_title", "comment", "cleaned_comment",
            "author_name", "author_channel_url", "published_at", "like_count",
            "reply_count", "vader_compound", "vader_positive", "vader_neutral",
            "vader_negative", "textblob_polarity", "sentiment",
        ]
        for column in columns:
            if column not in data:
                data[column] = None
        placeholders = ",".join("?" for _ in columns)
        sql = f"INSERT OR REPLACE INTO comments ({','.join(columns)}) VALUES ({placeholders})"
        records = [tuple(row) for row in data[columns].itertuples(index=False, name=None)]
        if records:
            connection.executemany(sql, records)
    return len(records)


def load_from_sqlite(database_path: str | Path) -> pd.DataFrame:
    with sqlite3.connect(database_path) as connection:
        return pd.read_sql_query("SELECT * FROM comments", connection)
