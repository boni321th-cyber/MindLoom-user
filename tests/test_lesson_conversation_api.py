import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi import HTTPException
from fastapi.testclient import TestClient

from api.index import (\n    LessonConversationMessageRequest, _owned_conversation, _owned_lesson_session,\n    _submit_lesson_conversation_message, app,\n)


class LessonConversationApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.session_id = str(uuid4())
        self.conversation_id = str(uuid4())

    def test_create_conversation_requires_authenticated_owner(self):
        response = self.client.post(
            f"/api/sessions/{self.session_id}/conversations"
        )
        self.assertEqual(response.status_code, 401)

    def test_restore_lesson_requires_authenticated_owner(self):
        response = self.client.get(f"/api/sessions/{self.session_id}")
        self.assertEqual(response.status_code, 401)

    def test_read_conversation_requires_authenticated_owner(self):
        response = self.client.get(
            f"/api/conversations/{self.conversation_id}"
        )
        self.assertEqual(response.status_code, 401)

    def test_send_message_requires_authenticated_owner(self):
        response = self.client.post(
            f"/api/conversations/{self.conversation_id}/messages",
            json={"message": "Explain this again", "client_message_id": str(uuid4())},
        )
        self.assertEqual(response.status_code, 401)

    def test_blank_message_is_rejected(self):
        response = self.client.post(
            f"/api/conversations/{self.conversation_id}/messages",
            headers={"Authorization": "Bearer invalid"},
            json={"message": "   ", "client_message_id": str(uuid4())},
        )
        self.assertEqual(response.status_code, 422)

    def test_message_and_selected_context_lengths_are_bounded(self):
        headers = {"Authorization": "Bearer invalid"}
        too_long_message = self.client.post(
            f"/api/conversations/{self.conversation_id}/messages",
            headers=headers,
            json={"message": "x" * 3001, "client_message_id": str(uuid4())},
        )
        too_long_context = self.client.post(
            f"/api/conversations/{self.conversation_id}/messages",
            headers=headers,
            json={"message": "Explain", "client_message_id": str(uuid4()),
                  "context_say": "x" * 2201},
        )
        self.assertEqual(too_long_message.status_code, 422)
        self.assertEqual(too_long_context.status_code, 422)

    def test_owned_conversation_query_is_scoped_to_verified_student(self):
        student = {"id": "student-a"}
        with patch("api.index._rest_rows", return_value=[]) as rows:
            with self.assertRaises(HTTPException) as raised:
                _owned_conversation(self.conversation_id, student, "verified-jwt")
        self.assertEqual(raised.exception.status_code, 404)
        query = rows.call_args.args[1]
        self.assertIn(f"id=eq.{self.conversation_id}", query)
        self.assertIn("student_id=eq.student-a", query)

    def test_owned_lesson_session_query_is_scoped_to_verified_student(self):
        student = {"id": "student-a"}
        with patch("api.index._rest_rows", return_value=[]) as rows:
            with self.assertRaises(HTTPException) as raised:
                _owned_lesson_session(self.session_id, student, "verified-jwt")
        self.assertEqual(raised.exception.status_code, 404)
        query = rows.call_args.args[1]
        self.assertIn(f"id=eq.{self.session_id}", query)
        self.assertIn("student_id=eq.student-a", query)

    def test_message_submission_uses_atomic_database_rpc_and_replays_without_second_quota_debit(self):
        message_id = str(uuid4())
        payload = LessonConversationMessageRequest(
            message="Explain once more",
            client_message_id=uuid4(),
            context_say="The selected explanation",
        )
        rpc_result = {
            "status": "replayed",
            "message": {"id": message_id, "role": "user", "content": "Explain once more"},
        }
        with patch("api.index._sb_request", return_value=(rpc_result, None)) as request:
            message, replayed = _submit_lesson_conversation_message(
                self.conversation_id, {"id": "student-a"}, "verified-jwt", payload
            )
        self.assertEqual(message["id"], message_id)
        self.assertTrue(replayed)
        self.assertEqual(request.call_args.args[0], "/rest/v1/rpc/submit_lesson_conversation_message")
        self.assertEqual(request.call_args.kwargs["body"]["p_context"]["say"], "The selected explanation")
        self.assertEqual(request.call_args.kwargs["body"]["p_content"], "Explain once more")

    def test_atomic_message_submission_returns_quota_limit_without_inserting(self):
        payload = LessonConversationMessageRequest(
            message="One more explanation",
            client_message_id=uuid4(),
        )
        quota = {
            "allowed": False,
            "reason": "daily_limit_reached",
            "daily_resets_at": "2099-01-02T00:00:00Z",
        }
        with patch("api.index._sb_request", return_value=({"status": "quota_denied", "quota": quota}, None)) as request:
            with self.assertRaises(HTTPException) as raised:
                _submit_lesson_conversation_message(
                    self.conversation_id, {"id": "student-a"}, "verified-jwt", payload
                )
        self.assertEqual(raised.exception.status_code, 429)
        self.assertEqual(request.call_count, 1)
        self.assertEqual(request.call_args.args[0], "/rest/v1/rpc/submit_lesson_conversation_message")

    def test_atomic_message_submission_rejects_reused_id_with_different_content(self):
        payload = LessonConversationMessageRequest(
            message="Different content",
            client_message_id=uuid4(),
        )
        with patch("api.index._sb_request", return_value=({"status": "conflict"}, None)):
            with self.assertRaises(HTTPException) as raised:
                _submit_lesson_conversation_message(
                    self.conversation_id, {"id": "student-a"}, "verified-jwt", payload
                )
        self.assertEqual(raised.exception.status_code, 409)


if __name__ == "__main__":
    unittest.main()
