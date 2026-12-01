import pandas as pd
import pytest

from youtube_sentiment.sentiment import analyze_comments, clean_text, label_sentiment


def test_clean_text_normalizes_whitespace():
    assert clean_text("  Hello\n   world  ") == "Hello world"


def test_sentiment_labels_use_vader_thresholds():
    assert label_sentiment(0.7) == "positive"
    assert label_sentiment(0.0) == "neutral"
    assert label_sentiment(-0.7) == "negative"


def test_analyze_comments_adds_expected_columns():
    result = analyze_comments(pd.DataFrame({"comment": ["I love this!", "This is awful."]}))
    assert {"cleaned_comment", "vader_compound", "textblob_polarity", "sentiment"} <= set(result.columns)
    assert result.loc[0, "sentiment"] == "positive"
    assert result.loc[1, "sentiment"] == "negative"


def test_missing_text_column_raises():
    with pytest.raises(ValueError):
        analyze_comments(pd.DataFrame({"author": ["someone"]}))
