import unittest
from urllib.parse import parse_qs, urlparse

import app


class HealthSearchTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()

    def ask(self, message):
        return self.client.post("/chat", json={"message": message})

    def test_womens_health_question_returns_google_search_and_sources(self):
        response = self.ask("What are common symptoms of PCOS?")
        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        search_url = urlparse(data["search_url"])
        query = parse_qs(search_url.query)["q"][0]

        self.assertEqual(search_url.scheme, "https")
        self.assertEqual(search_url.netloc, "www.google.com")
        self.assertEqual(search_url.path, "/search")
        self.assertIn("PCOS", query)
        self.assertIn("site:womenshealth.gov", query)
        self.assertIn("site:nhs.uk", query)
        self.assertIn("not diagnosis or treatment", data["reply"])

    def test_non_health_question_is_out_of_scope(self):
        data = self.ask("How do I fix a Python import?").get_json()
        self.assertNotIn("search_url", data)
        self.assertIn("women's and girls' health", data["reply"])

    def test_emergency_symptoms_get_urgent_guidance_without_search_link(self):
        data = self.ask("I have severe chest pain").get_json()
        self.assertNotIn("search_url", data)
        self.assertIn("emergency", data["reply"])

    def test_page_explains_search_scope_and_privacy(self):
        response = self.client.get("/")
        page = response.get_data(as_text=True)
        response.close()
        self.assertIn("Google Search results only", page)
        self.assertIn("Hello, darling 😘 I am Victoria AI!", page)
        self.assertIn("Avoid sharing names or identifying details", page)

    def test_chat_endpoint_validates_message(self):
        self.assertEqual(self.client.post("/chat", json={}).status_code, 400)
        self.assertEqual(
            self.client.post("/chat", json={"message": "x" * 501}).status_code,
            400,
        )


if __name__ == "__main__":
    unittest.main()
