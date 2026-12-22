from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
url = "/summarize-ticket"
ticket = {"ticket_id": "T-101", "text": "I paid twice. Please refund the extra charge."}


class TicketTests(TestCase):
    @patch("main.call_llm", return_value='{"summary":"Customer reports a duplicate charge."}')
    def test_success(self, llm):
        response = client.post(url, json=ticket)
        assert response.status_code == 200
        assert response.json() == {"ticket_id": "T-101", "fallback_used": False,
                                   "summary": "Customer reports a duplicate charge."}
        llm.assert_awaited_once_with(ticket["text"])

    @patch("main.call_llm")
    def test_blank_text(self, llm):
        response = client.post(url, json={**ticket, "text": "   "})
        assert response.status_code == 422
        llm.assert_not_awaited()

    @patch("main.call_llm")
    def test_missing_id(self, llm):
        response = client.post(url, json={"text": ticket["text"]})
        assert response.status_code == 422
        llm.assert_not_awaited()

    @patch("main.call_llm", return_value='{"summary":')
    def test_invalid_json(self, llm):
        response = client.post(url, json=ticket)
        assert response.status_code == 200
        assert response.json() == {"ticket_id": "T-101", "summary": ticket["text"],
                                   "fallback_used": True}
