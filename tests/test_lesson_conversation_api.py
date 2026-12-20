import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi import HTTPException
from fastapi.testclient import TestClient

from api.index import (
    LessonConversationMessageRequest, _claim_lesson_conversation_generation,
    _complete_lesson_conversation_generation, _release_lesson_conversation_generation,
    _renew_lesson_conversation_generation, _prepare_lesson_voice,
    _owned_conversation, _owned_lesson_session, _submit_lesson_conversation_message, app,
)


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
                self.conversation_id, "verified-jwt", payload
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
                    self.conversation_id, "verified-jwt", payload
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
                    self.conversation_id, "verified-jwt", payload
                )
        self.assertEqual(raised.exception.status_code, 409)


    def test_follow_up_lesson_gets_transient_voice_audio_without_mutating_saved_lesson(self):
        saved = {"title": "A lesson", "steps": [{"say": "সহজ ব্যাখ্যা", "draw": {"content": "x = 2"}}]}
        voiced = {**saved["steps"][0], "audio": "bXAz", "audio_mime": "audio/mpeg"}
        with patch("api.index._prepare_stream_step_voice", return_value=voiced) as prepare:
            result = _prepare_lesson_voice(saved, "Bengali")
        self.assertEqual(result["steps"][0]["audio_mime"], "audio/mpeg")
        self.assertEqual(prepare.call_args.args[1], "Bengali")
        self.assertNotIn("audio", saved["steps"][0])

    def test_generation_claim_returns_fencing_token_and_uses_bounded_lease(self):
        token = str(uuid4())
        with patch("api.index._sb_request", return_value=({
            "status": "acquired", "claim_token": token, "lease_seconds": 180, "attempt": 1
        }, None)) as request:
            result = _claim_lesson_conversation_generation("user-message-1", "verified-jwt")
        self.assertEqual(result["status"], "acquired")
        self.assertEqual(result["claim_token"], token)
        self.assertEqual(request.call_args.args[0], "/rest/v1/rpc/claim_lesson_conversation_generation")
        self.assertEqual(request.call_args.kwargs["body"]["p_lease_seconds"], 180)

    def test_generation_claim_reports_busy_without_starting_another_worker(self):
        with patch("api.index._sb_request", return_value=({
            "status": "busy", "retry_after_seconds": 3
        }, None)):
            result = _claim_lesson_conversation_generation("user-message-1", "verified-jwt")
        self.assertEqual(result["status"], "busy")
        self.assertEqual(result["retry_after_seconds"], 3)

    def test_generation_completion_uses_claim_token_and_persists_board_in_rpc(self):
        assistant = {"id": "assistant-1", "role": "assistant", "lesson_content": {"steps": [{"say": "Explanation"}]}}
        lesson = {"title": "A lesson", "steps": [{"say": "Explanation"}]}
        with patch("api.index._sb_request", return_value=({
            "status": "completed", "assistant_message": assistant
        }, None)) as request:
            result = _complete_lesson_conversation_generation(
                "user-message-1", "claim-token-1", "verified-jwt", "Explanation", lesson
            )
        self.assertEqual(result["assistant_message"]["id"], "assistant-1")
        self.assertEqual(request.call_args.args[0], "/rest/v1/rpc/complete_lesson_conversation_generation")
        self.assertEqual(request.call_args.kwargs["body"]["p_claim_token"], "claim-token-1")
        self.assertEqual(request.call_args.kwargs["body"]["p_lesson_content"], lesson)

    def test_stale_generation_worker_cannot_persist_its_result(self):
        with patch("api.index._sb_request", return_value=({"status": "stale_claim"}, None)):
            result = _complete_lesson_conversation_generation(
                "user-message-1", "old-claim-token", "verified-jwt",
                "Stale answer", {"steps": [{"say": "Stale answer"}]},
            )
        self.assertEqual(result["status"], "stale_claim")

    def test_generation_release_is_scoped_to_its_fencing_token(self):
        with patch("api.index._sb_request", return_value=({"released": True}, None)) as request:
            _release_lesson_conversation_generation("user-message-1", "claim-token-1", "verified-jwt")
        self.assertEqual(request.call_args.args[0], "/rest/v1/rpc/release_lesson_conversation_generation")
        self.assertEqual(request.call_args.kwargs["body"], {
            "p_user_message_id": "user-message-1", "p_claim_token": "claim-token-1"
        })


    def test_generation_lease_renewal_requires_current_claim_token(self):
        with patch("api.index._sb_request", return_value=({"renewed": True}, None)) as request:
            renewed = _renew_lesson_conversation_generation(
                "user-message-1", "claim-token-1", "verified-jwt"
            )
        self.assertTrue(renewed)
        self.assertEqual(request.call_args.args[0], "/rest/v1/rpc/renew_lesson_conversation_generation")
        self.assertEqual(request.call_args.kwargs["body"], {
            "p_user_message_id": "user-message-1",
            "p_claim_token": "claim-token-1",
            "p_lease_seconds": 180,
        })


    def test_busy_generation_claim_returns_processing_without_calling_ai(self):
        user_message = {
            "id": str(uuid4()), "role": "user", "content": "Explain once more",
            "context": None,
        }
        headers = {"Authorization": "Bearer verified-jwt"}
        body = {"message": "Explain once more", "client_message_id": str(uuid4())}
        with patch("api.index._authenticated_user", return_value=({"id": "student-a"}, "verified-jwt")), \
             patch("api.index._owned_conversation", return_value={"lesson_session_id": self.session_id}), \
             patch("api.index._owned_lesson_session", return_value={"lesson_content": {}, "subject": "general", "level": "beginner"}), \
             patch("api.index._submit_lesson_conversation_message", return_value=(user_message, True)), \
             patch("api.index._rest_rows", return_value=[]), \
             patch("api.index._claim_lesson_conversation_generation", return_value={
                 "status": "busy", "retry_after_seconds": 2
             }), \
             patch("api.index._create_lesson") as generate:
            response = self.client.post(
                f"/api/conversations/{self.conversation_id}/messages",
                headers=headers,
                json=body,
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "processing")
        self.assertEqual(response.json()["retry_after_seconds"], 2)
        generate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
