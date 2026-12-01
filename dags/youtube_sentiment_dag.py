"""Optional Airflow DAG: run the project CLI on a daily schedule.

Install the project and dependencies in the Airflow worker, then copy this file
into the Airflow dags folder. Configure YOUTUBE_API_KEY and YOUTUBE_VIDEO_IDS
in the worker environment.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


video_ids = os.getenv("YOUTUBE_VIDEO_IDS", "")
default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="youtube_comment_sentiment",
    description="Collect YouTube comments and generate sentiment outputs",
    default_args=default_args,
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["youtube", "nlp", "sentiment"],
) as dag:
    run_sentiment_pipeline = BashOperator(
        task_id="collect_analyze_and_store",
        bash_command=(
            'test -n "$YOUTUBE_VIDEO_IDS" && '
            'python -m youtube_sentiment.cli --video-ids $YOUTUBE_VIDEO_IDS '
            '--output data/processed/analyzed_comments.csv '
            '--database data/youtube_comments.db'
        ),
        env={"YOUTUBE_VIDEO_IDS": video_ids, "YOUTUBE_API_KEY": os.getenv("YOUTUBE_API_KEY", "")},
    )
