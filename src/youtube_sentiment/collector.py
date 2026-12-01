"""YouTube Data API comment collection utilities."""
from __future__ import annotations

import os
from typing import Iterable

import pandas as pd
from dotenv import load_dotenv
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


COLUMNS = [
    "comment_id", "video_id", "video_title", "comment", "author_name",
    "author_channel_url", "published_at", "like_count", "reply_count",
]


def build_youtube_service():
    """Build an authenticated YouTube Data API v3 client."""
    load_dotenv()
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "YOUTUBE_API_KEY is missing. Add it to your environment or local .env file."
        )
    return build("youtube", "v3", developerKey=api_key, cache_discovery=False)


def collect_comments(
    video_ids: Iterable[str],
    max_results: int = 100,
    order: str = "time",
    service=None,
) -> pd.DataFrame:
    """Collect top-level comments for the supplied video IDs.

    max_results is the per-request page size (YouTube accepts 1..100).
    Pagination continues until exhausted. API errors are raised with context
    instead of being silently swallowed.
    """
    ids = list(dict.fromkeys(str(value).strip() for value in video_ids if str(value).strip()))
    if not ids:
        raise ValueError("At least one non-empty YouTube video ID is required.")
    if not 1 <= max_results <= 100:
        raise ValueError("max_results must be between 1 and 100.")
    if order not in {"time", "relevance"}:
        raise ValueError("order must be 'time' or 'relevance'.")

    client = service or build_youtube_service()
    rows = []
    for video_id in ids:
        page_token = None
        while True:
            request_args = {
                "part": "snippet",
                "videoId": video_id,
                "maxResults": max_results,
                "textFormat": "plainText",
                "order": order,
            }
            if page_token:
                request_args["pageToken"] = page_token
            try:
                response = client.commentThreads().list(**request_args).execute()
            except HttpError as exc:
                raise RuntimeError(f"YouTube API request failed for video {video_id}: {exc}") from exc

            for item in response.get("items", []):
                top = item.get("snippet", {}).get("topLevelComment", {})
                snippet = top.get("snippet", {})
                rows.append({
                    "comment_id": top.get("id"),
                    "video_id": snippet.get("videoId", video_id),
                    "video_title": None,
                    "comment": snippet.get("textDisplay", ""),
                    "author_name": snippet.get("authorDisplayName"),
                    "author_channel_url": snippet.get("authorChannelUrl"),
                    "published_at": snippet.get("publishedAt"),
                    "like_count": snippet.get("likeCount", 0),
                    "reply_count": item.get("snippet", {}).get("totalReplyCount", 0),
                })

            page_token = response.get("nextPageToken")
            if not page_token:
                break

    frame = pd.DataFrame(rows, columns=COLUMNS)
    if frame.empty:
        return frame

    # Fetch titles once per unique video rather than making one network call per comment.
    unique_ids = frame["video_id"].dropna().unique().tolist()
    title_map = {}
    for start in range(0, len(unique_ids), 50):
        batch = unique_ids[start:start + 50]
        try:
            details = client.videos().list(part="snippet", id=",".join(batch)).execute()
            for video in details.get("items", []):
                title_map[video["id"]] = video.get("snippet", {}).get("title")
        except HttpError:
            # Titles are optional metadata; comments remain usable if this lookup fails.
            continue
    frame["video_title"] = frame["video_id"].map(title_map)
    return frame
