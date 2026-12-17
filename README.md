<div align="center">

# 💬 Customer Feedback Analyzer

### Turn customer reviews into clear, actionable insights.

Analyze sentiment, score reviews, surface recurring themes, and keep a local history — all from one lightweight dashboard.

<br>

![Python](https://img.shields.io/badge/Python-3.15%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web_App-000000?style=for-the-badge&logo=flask&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google_Gemini-AI-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Storage-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

</div>

---

## 📌 Project at a glance

Customer Feedback Analyzer is a small AI-powered food review analysis app. Paste food or drink reviews — one per line — and the app sends each one to a FastAPI service, which asks Google Gemini to return a sentiment label, a **1–5 score**, and a concise food theme. Unrelated or non-food input is rejected with a clear message. Successful results are saved automatically to a local SQLite database.

| 🧭 Input | ✨ Analysis | 📊 Insights | 🗄️ History |
| :---: | :---: | :---: | :---: |
| Food and drink reviews, one per line | Sentiment, score, and food theme | Average score, positive share, top theme | Automatically saved in SQLite |

## 🖥️ What the dashboard shows

| View | What you get |
| :--- | :--- |
| **Review results** | Each review with its sentiment label, score, and theme |
| **Summary** | Review count, average score, positive percentage, and most-mentioned theme |
| **Saved history** | Previously analyzed reviews loaded from `feedback.db` |

> Only successfully analyzed reviews are written to the database. If an analysis fails, the dashboard reports the error and skips saving that result.
>
> The analyzer is intended for food and drink feedback. Non-food input is rejected with **“Please enter a correct review.”**

## 🔄 How it works

```mermaid
flowchart LR
    U["🍽️ Food and drink reviews"] --> UI["🖥️ Flask dashboard"]
    UI -->|"POST /analyze"| API["⚡ FastAPI service"]
    API -->|"Food relevance + analysis schema"| AI["✨ Google Gemini"]
    AI -->|"Label · score · theme"| API
    API -->|"Structured result"| UI
    UI -->|"Auto-save successful results"| DB[("🗄️ SQLite · feedback.db")]
    DB -->|"Saved review history"| UI
```

### 🧩 Core components

| Component | Responsibility |
| :--- | :--- |
| **Flask** · `app.py` | Review entry, results, summary metrics, and saved history |
| **FastAPI** · `api.py` | `POST /analyze` endpoint and Gemini request |
| **Pydantic** | Validates the request and structures the analysis response |
| **Google Gemini** | Classifies sentiment and generates the score and theme |
| **SQLite** · `database.py` | Stores successful analyses in `feedback.db` |

## 🚀 Run it locally

### Prerequisites

- Python **3.15+**
- [uv](https://docs.astral.sh/uv/)
- A Google Gemini API key

### 1. Install dependencies

```powershell
uv sync
```

### 2. Configure your API key

Copy `.env.example` to `.env`, then replace the placeholder with your key:

```dotenv
GEMINI_API_KEY=your_api_key_here
```

Keep `.env` private. It is ignored by Git.

### 3. Start the backend

In the first terminal, from the project directory:

```powershell
uv run fastapi dev api.py
```

FastAPI docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 4. Start the Flask dashboard

In a second terminal:

```powershell
uv run flask --app app run --debug
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

## 🔌 API example

Send a review to the backend:

```http
POST /analyze
Content-Type: application/json
```

```json
{
  "text": "The soup was rich and flavorful."
}
```

The endpoint returns a structured analysis:

```json
{
  "label": "positive",
  "score": 5,
  "theme": "food"
}
```

The generated result depends on the review; the example is illustrative.

## 📂 Project structure

```text
Customer-Feedback-Analyzer/
├── api.py                 # FastAPI endpoint and Gemini analysis
├── app.py                 # Flask web application
├── database.py            # SQLite initialization and queries
├── templates/
│   └── index.html         # Dashboard page
├── static/
│   └── style.css          # Dashboard styling
├── feedback.db            # Created locally; excluded from Git
├── .env.example           # Safe template for the Gemini API key
├── pyproject.toml         # Project metadata and dependencies
└── uv.lock                # Locked dependency versions
```

## 🔐 Local data and credentials

The review database is stored on the machine running the app; it is not uploaded by this project. The local `feedback.db` and `.env` files are excluded from Git. Share `.env.example`, never your real API key.
