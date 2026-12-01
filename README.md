# YouTube Comment Sentiment Analysis

An end-to-end, beginner-friendly project for collecting YouTube comments, cleaning and scoring sentiment, storing results in SQLite, and exploring them in a Streamlit dashboard. The original exploratory notebook and datasets are retained.

## Project workflow

```text
YouTube Data API v3 (optional)
        |
        v
Comment collection -> CSV -> Text cleaning -> VADER + TextBlob
                                           |
                                           v
                                  SQLite database
                                           |
                                           v
                              Streamlit dashboard
```

## Features

- Collect top-level comments from one or more public YouTube videos with pagination.
- Read an existing CSV instead; no API key is needed for this path.
- Keep API credentials in environment variables (never commit real keys).
- Clean text and calculate VADER compound scores, TextBlob polarity, and positive/neutral/negative labels.
- Export analyzed comments to CSV and persist them in SQLite.
- Explore sentiment distribution, daily trends, most-liked comments, and searchable comment records in Streamlit.
- Includes an Airflow DAG example, Dockerfile, and basic automated tests.
- Original `comments_full_analysis.ipynb` and existing data files remain available for reference.

## 1. Setup (Windows / macOS / Linux)

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

Copy `.env.example` to `.env` if you plan to collect comments from YouTube. Add your own YouTube Data API v3 key:

```dotenv
YOUTUBE_API_KEY=your_api_key_here
```

The API key is optional when using an existing CSV. Do not commit `.env` or expose your key in screenshots or public code.

## 2. Run the pipeline

### Analyze a CSV you already have (no API key required)

```bash
python -m youtube_sentiment.cli --input path/to/comments.csv
```

The input CSV should contain a text column named `comment`, `text`, or `comment_text`. Other metadata columns are preserved where possible.

### Collect comments and analyze them

```bash
python -m youtube_sentiment.cli --video-ids VIDEO_ID_1 VIDEO_ID_2 --max-results 100
```

Replace the example IDs with real YouTube video IDs. The collector fetches up to the available public top-level comments and respects the API's page size. YouTube API quota and video comment settings apply.

### Choose output locations

```bash
python -m youtube_sentiment.cli --input comments.csv --output data/processed/analyzed_comments.csv --database data/youtube_comments.db
```

By default, analyzed CSV output is written to `data/processed/analyzed_comments.csv` and SQLite data to `data/youtube_comments.db`.

## 3. Launch the dashboard

Run the pipeline first, then:

```bash
streamlit run app.py
```

The dashboard reads `data/processed/analyzed_comments.csv`. If you use a different output path, set `SENTIMENT_CSV_PATH` before launching.

**Windows PowerShell**
```powershell
$env:SENTIMENT_CSV_PATH="path/to/analyzed_comments.csv"
streamlit run app.py
```

**macOS / Linux**
```bash
SENTIMENT_CSV_PATH=path/to/analyzed_comments.csv streamlit run app.py
```

## 4. SQLite

The pipeline creates a `comments` table and stores comment IDs, video IDs, author metadata, timestamps, engagement counts, original text, cleaned text, and sentiment scores. SQLite is local and requires no database server. The database file is generated at runtime and is ignored by Git.

## 5. Apache Airflow (optional)

The example DAG is in `dags/youtube_sentiment_dag.py`. It runs the CLI on a schedule and expects the project dependencies and environment variables to be installed in the Airflow worker. Set `YOUTUBE_VIDEO_IDS` as a comma-separated environment variable and `YOUTUBE_API_KEY` in the Airflow environment. Copy the DAG into your Airflow `dags/` directory and make the project package available to the worker (for example, install it with `pip install -e .`).

Airflow is optional; run the CLI directly if you are new to orchestration. For local learning, use a separate Airflow environment rather than installing Airflow into this project's general-purpose virtual environment.

## 6. Tests

```bash
pytest -q
```

## Repository layout

```text
.
├── app.py                         # Streamlit dashboard
├── cleaned_get_youtube_comments.py # Backward-compatible collector entry point
├── comments_full_analysis.ipynb   # Original notebook, retained
├── dags/
│   └── youtube_sentiment_dag.py   # Optional Airflow DAG
├── src/youtube_sentiment/
│   ├── __init__.py
│   ├── cli.py
│   ├── collector.py
│   ├── pipeline.py
│   ├── sentiment.py
│   └── storage.py
├── tests/
│   └── test_sentiment.py
├── data/                          # Runtime data; generated files are git-ignored
├── .env.example
├── .gitignore
├── Dockerfile
├── pyproject.toml
└── requirements.txt
```

## Troubleshooting

- **API key error:** confirm `YOUTUBE_API_KEY` is set in `.env` and that YouTube Data API v3 is enabled in Google Cloud.
- **No comments returned:** comments may be disabled, restricted, or unavailable for that video.
- **Quota exceeded:** YouTube Data API has daily quota limits. Try fewer videos and rerun later.
- **CSV column error:** provide a text column called `comment`, `text`, or `comment_text`.
- **Dashboard says no file:** run the pipeline first or set `SENTIMENT_CSV_PATH` to the generated CSV.

## Notes and limitations

VADER and TextBlob are lexicon/rule-based baselines, not a guarantee of human-level interpretation. Sarcasm, slang, multilingual comments, and context can reduce accuracy. Sentiment labels are useful for exploration, not for making high-stakes decisions. The collector currently collects top-level comments, not every reply.

## Credits

The original collector and exploratory analysis were inspired by the sources credited in the original project. The original notebook is retained as historical learning material; the new `src/youtube_sentiment` package is the recommended entry point for new runs.
