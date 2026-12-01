"""Streamlit dashboard for the processed sentiment CSV."""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(page_title="YouTube Sentiment Dashboard", page_icon="📊", layout="wide")
st.title("YouTube Comment Sentiment Analysis")
st.caption("Explore VADER sentiment scores from your processed YouTube comments.")

csv_path = Path(os.getenv("SENTIMENT_CSV_PATH", "data/processed/analyzed_comments.csv"))
if not csv_path.exists():
    st.warning(f"Processed CSV not found: {csv_path}")
    st.info("Run the pipeline first: python -m youtube_sentiment.cli --input path/to/comments.csv")
    st.stop()

df = pd.read_csv(csv_path)
if df.empty:
    st.info("The processed file contains no comments yet.")
    st.stop()

if "sentiment" not in df.columns:
    st.error("The file has no 'sentiment' column. Run the analysis pipeline again.")
    st.stop()

if "published_at" in df.columns:
    df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce", utc=True)

search = st.text_input("Search comments")
sentiment_options = sorted(df["sentiment"].dropna().unique().tolist())
selected = st.multiselect("Filter sentiment", sentiment_options, default=sentiment_options)
filtered = df[df["sentiment"].isin(selected)]
if search:
    text_col = "cleaned_comment" if "cleaned_comment" in filtered else "comment"
    filtered = filtered[filtered[text_col].fillna("").str.contains(search, case=False, regex=False)]

c1, c2, c3 = st.columns(3)
c1.metric("Comments", f"{len(filtered):,}")
c2.metric("Positive", int((filtered["sentiment"] == "positive").sum()))
c3.metric("Negative", int((filtered["sentiment"] == "negative").sum()))

left, right = st.columns(2)
with left:
    st.subheader("Sentiment distribution")
    st.bar_chart(filtered["sentiment"].value_counts().reindex(["positive", "neutral", "negative"]).fillna(0))
with right:
    st.subheader("Average VADER compound score")
    if "vader_compound" in filtered:
        st.metric("Average score", f"{filtered['vader_compound'].mean():.3f}")

if "published_at" in filtered and filtered["published_at"].notna().any():
    st.subheader("Comments over time")
    daily = filtered.dropna(subset=["published_at"]).set_index("published_at").resample("D").size()
    st.line_chart(daily)

st.subheader("Most liked comments")
if "like_count" in filtered:
    st.dataframe(filtered.sort_values("like_count", ascending=False).head(10), use_container_width=True)
st.subheader("Comment explorer")
st.dataframe(filtered, use_container_width=True, hide_index=True)
st.download_button(
    "Download filtered comments as CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_youtube_sentiment.csv",
    mime="text/csv",
)
