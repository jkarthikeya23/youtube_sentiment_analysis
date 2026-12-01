"""Text normalization and lexicon-based sentiment scoring."""
from __future__ import annotations

import re
import unicodedata

import pandas as pd
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


_ANALYZER = SentimentIntensityAnalyzer()


def clean_text(value) -> str:
    """Normalize whitespace and remove control characters without deleting emoji."""
    if pd.isna(value):
        return ""
    text = unicodedata.normalize("NFKC", str(value))
    text = "".join(char for char in text if unicodedata.category(char) != "Cc" or char in "\n\t")
    return re.sub(r"\s+", " ", text).strip()


def label_sentiment(compound: float, positive_threshold: float = 0.05,
                    negative_threshold: float = -0.05) -> str:
    if compound >= positive_threshold:
        return "positive"
    if compound <= negative_threshold:
        return "negative"
    return "neutral"


def analyze_comments(frame: pd.DataFrame, text_column: str | None = None) -> pd.DataFrame:
    """Return a copy with cleaned text and VADER/TextBlob sentiment columns."""
    if frame.empty:
        result = frame.copy()
        for col in ("cleaned_comment", "vader_compound", "vader_positive",
                    "vader_neutral", "vader_negative", "textblob_polarity", "sentiment"):
            result[col] = pd.Series(dtype="object")
        return result

    result = frame.copy()
    candidates = [text_column] if text_column else ["comment", "text", "comment_text"]
    selected = next((name for name in candidates if name and name in result.columns), None)
    if selected is None:
        raise ValueError("CSV must contain a text column named comment, text, or comment_text.")

    result["cleaned_comment"] = result[selected].map(clean_text)
    scores = result["cleaned_comment"].map(_ANALYZER.polarity_scores)
    result["vader_compound"] = scores.map(lambda score: score["compound"])
    result["vader_positive"] = scores.map(lambda score: score["pos"])
    result["vader_neutral"] = scores.map(lambda score: score["neu"])
    result["vader_negative"] = scores.map(lambda score: score["neg"])
    result["textblob_polarity"] = result["cleaned_comment"].map(
        lambda text: float(TextBlob(text).sentiment.polarity)
    )
    result["sentiment"] = result["vader_compound"].map(label_sentiment)
    return result
