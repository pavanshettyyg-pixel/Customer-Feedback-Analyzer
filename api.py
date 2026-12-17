"""
The backend: a small FastAPI service that analyzes ONE customer review.

Run it with:
    uv run fastapi dev api.py

Then the Flask app (app.py) will call this service for every review.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

app = FastAPI()


class Review(BaseModel):
    """The customer review sent to the analysis endpoint."""

    text: str


class Analysis(BaseModel):
    """The result returned after analyzing a customer review."""

    is_food_review: bool
    label: str   # "positive", "negative", or "neutral"
    score: int   # 1 (very bad) to 5 (very good)
    theme: str   # one word describing the food topic


@app.post("/analyze")
def analyze(review: Review):
    """Analyze food reviews and reject unrelated input."""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=(
            "Decide whether this is a customer review with specific feedback about "
            "food or drinks. Food feedback includes taste, freshness, quality, "
            "ingredients, preparation, temperature, and portion size. Reject "
            "unrelated text and reviews only about service, staff, ambience, "
            "location, or other non-food topics. If the review mentions both food "
            "and non-food topics, analyze only the food-related comments.\n"
            "Set is_food_review to true only for food or drink feedback. If false, "
            "set label to 'neutral', score to 1, and theme to 'other'.\n"
            "label must be 'positive', 'negative', or 'neutral'.\n"
            "score must be a number from 1 (very bad) to 5 (very good).\n"
            "theme must be ONE lowercase word for the food topic "
            "(for example: taste, freshness, quality, ingredients, portion).\n"
            f"Review: {review.text}"
        ),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Analysis,
        ),
    )
    analysis = response.parsed
    if analysis is None:
        raise HTTPException(
            status_code=502,
            detail="The analysis service returned no result.",
        )
    if not analysis.is_food_review:
        raise HTTPException(
            status_code=422,
            detail="Please enter a correct review.",
        )

    return analysis.model_dump(exclude={"is_food_review"})
