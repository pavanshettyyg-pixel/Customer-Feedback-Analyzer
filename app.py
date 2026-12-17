"""Flask dashboard for analyzing and saving customer feedback."""

from collections import Counter

import requests
from flask import Flask, render_template, request

import database

app = Flask(__name__)

API_URL = "http://127.0.0.1:8000/analyze"

database.init_db()


@app.route("/", methods=["GET", "POST"])
def index():
    """Render the dashboard and analyze submitted reviews."""
    reviews_text = ""
    results = []
    errors = []
    saved_count = 0

    if request.method == "POST":
        reviews_text = request.form.get("reviews", "")
        reviews = [line.strip() for line in reviews_text.splitlines() if line.strip()]

        if not reviews:
            errors.append("Please enter at least one review.")
        else:
            for review in reviews:
                try:
                    response = requests.post(
                        API_URL,
                        json={"text": review},
                        timeout=30,
                    )
                    response.raise_for_status()
                    data = response.json()
                    results.append({
                        "review": review,
                        "label": data["label"],
                        "score": data["score"],
                        "theme": data["theme"],
                    })
                except requests.HTTPError as error:
                    if error.response is not None and error.response.status_code == 422:
                        errors.append("Please enter a correct review.")
                        continue

                    results.append({
                        "review": review,
                        "label": "error",
                        "score": 0,
                        "theme": "error",
                    })
                    errors.append(f"Could not analyze '{review[:30]}': {error}")
                except (requests.RequestException, KeyError, ValueError) as error:
                    results.append({
                        "review": review,
                        "label": "error",
                        "score": 0,
                        "theme": "error",
                    })
                    errors.append(f"Could not analyze '{review[:30]}': {error}")

            saved_results = [
                result for result in results if result["label"] != "error"
            ]
            if saved_results:
                database.save_results(saved_results)
                saved_count = len(saved_results)

    successful_results = [result for result in results if result["label"] != "error"]
    scores = [result["score"] for result in successful_results]
    positive_count = sum(
        result["label"] == "positive" for result in successful_results
    )
    themes = [result["theme"] for result in successful_results]

    summary = None
    if results:
        summary = {
            "review_count": len(results),
            "average_score": round(sum(scores) / len(scores), 1) if scores else None,
            "positive_percent": round(positive_count / len(results) * 100),
            "top_theme": Counter(themes).most_common(1)[0][0] if themes else None,
        }

    history = [
        {"review": review, "label": label, "score": score, "theme": theme}
        for review, label, score, theme in database.load_history()
    ]

    return render_template(
        "index.html",
        reviews_text=reviews_text,
        results=results,
        errors=errors,
        saved_count=saved_count,
        db_file=database.DB_FILE,
        summary=summary,
        history=history,
    )


if __name__ == "__main__":
    app.run(debug=True)
