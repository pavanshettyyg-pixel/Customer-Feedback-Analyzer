import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import requests
from google import genai

with patch.object(genai, "Client"):
    import api

import app
import database


class FoodReviewFilterTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_file = database.DB_FILE
        database.DB_FILE = os.path.join(self.temp_dir.name, "feedback.db")
        database.init_db()
        self.client = app.app.test_client()

    def tearDown(self):
        database.DB_FILE = self.original_db_file
        self.temp_dir.cleanup()

    def test_food_review_returns_analysis_without_internal_flag(self):
        api.client.models.generate_content.return_value.parsed = api.Analysis(
            is_food_review=True,
            label="positive",
            score=5,
            theme="taste",
        )

        result = api.analyze(api.Review(text="The soup tastes great."))

        self.assertEqual(
            result,
            {"label": "positive", "score": 5, "theme": "taste"},
        )

    def test_non_food_review_is_rejected(self):
        api.client.models.generate_content.return_value.parsed = api.Analysis(
            is_food_review=False,
            label="neutral",
            score=1,
            theme="other",
        )

        with self.assertRaises(api.HTTPException) as error:
            api.analyze(api.Review(text="The movie was great."))

        self.assertEqual(error.exception.status_code, 422)
        self.assertEqual(error.exception.detail, "Please enter a correct review.")

    def test_flask_displays_rejection_without_saving_or_analyzing_invalid_input(self):
        rejected_response = requests.Response()
        rejected_response.status_code = 422
        api_response = Mock()
        api_response.raise_for_status.side_effect = requests.HTTPError(
            "422 Unprocessable Entity",
            response=rejected_response,
        )

        with patch("app.requests.post", return_value=api_response):
            response = self.client.post(
                "/",
                data={"reviews": "The movie was great."},
            )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Please enter a correct review.", response.data)
        self.assertNotIn(b"<h2>Results</h2>", response.data)
        self.assertEqual(database.load_history(), [])

    def test_valid_food_review_is_saved(self):
        api_response = Mock()
        api_response.json.return_value = {
            "label": "positive",
            "score": 5,
            "theme": "taste",
        }

        with patch("app.requests.post", return_value=api_response):
            response = self.client.post(
                "/",
                data={"reviews": "The soup tastes great."},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            database.load_history(),
            [("The soup tastes great.", "positive", 5, "taste")],
        )


if __name__ == "__main__":
    unittest.main()
