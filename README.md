# Customer Feedback Analyzer

A Streamlit dashboard that analyzes customer reviews with Google Gemini. A
FastAPI backend returns each review's sentiment, a score from 1 to 5, and a
short theme. Successfully analyzed reviews are saved automatically to a local
SQLite database.

## Requirements

- Python 3.15 or later
- [uv](https://docs.astral.sh/uv/)
- A Google Gemini API key

## Setup

Install the project dependencies:

```powershell
uv sync
```

Copy `.env.example` to `.env` and add your Gemini API key:

```text
GEMINI_API_KEY=your_api_key_here
```

## Run

Start the backend in one terminal:

```powershell
uv run fastapi dev api.py
```

Start the dashboard in a second terminal:

```powershell
uv run streamlit run app.py
```

Open the Streamlit URL shown in the terminal. The `feedback.db` SQLite file
and its `feedback` table are created automatically when the app starts.
