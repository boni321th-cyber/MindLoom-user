import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs

from fastapi import HTTPException
from fastapi.testclient import TestClient
from starlette.background import BackgroundTasks

from api import index

USER_A = "11111111-1111-4111-8111-111111111111"
USER_B = "22222222-2222-4222-8222-222222222222"
TOKEN = "verified-test-token"


def fake_voice_job_store():
    rows = {}
    def request(path, token, *, method="GET", body=None, service=False, prefer=None):
        if method == "DELETE": return None, None
        if method == "POST":
            row = dict(body or {}); rows[row["id"]] = row
            return None, None
        params = parse_qs(path.partition("?")[2])
        job_id = params.get("id", [""])[0].removeprefix("eq.")
        if method == "PATCH":
            rows.setdefault(job_id, {}).update(body or {})
            return None, None
        if method == "GET":
            owner = params.get("user_id", [""])[0].removeprefix("eq.")
            row = rows.get(job_id)
            return ([dict(row)] if row and row.get("user_id") == owner else []), None
        raise AssertionError(f"Unexpected voice job store method: {method}")
    return request, rows


class VoiceJobApiTests(unittest.TestCase):
    def auth(self, user_id=USER_A):
        return patch.object(index, "_authenticated_user",
            return_value=({"id": user_id, "email": "student@example.test"}, TOKEN))

    def deny_auth(self):
        return patch.object(index, "_authenticated_user",
            side_effect=HTTPException(status_code=401, detail="Sign in to continue."))

    def test_anonymous_async_creation_is_denied_before_storage_or_worker(self):
        client = TestClient(index.app)
        with self.deny_auth(), patch.object(index, "_sb_request") as store, \
             patch.object(index, "_enforce_rate_limits") as limits, patch.object(index, "_voice_engine") as engine:
            response = client.post("/api/lesson/voice/jobs", json={"text": "বাংলা পাঠ"})
        self.assertEqual(response.status_code, 401)
        store.assert_not_called(); limits.assert_not_called(); engine.assert_not_called()

    def test_anonymous_poll_and_synchronous_voice_are_denied(self):
        client = TestClient(index.app)
        with self.deny_auth(), patch.object(index, "_get_voice_job") as lookup:
            poll = client.get("/api/lesson/voice/jobs/00000000-0000-0000-0000-000000000001")
        self.assertEqual(poll.status_code, 401); lookup.assert_not_called()
        with self.deny_auth(), patch.object(index, "_voice_engine") as engine:
            sync = client.post("/api/lesson/voice", json={"text": "বাংলা পাঠ"})
        self.assertEqual(sync.status_code, 401); engine.assert_not_called()

    def test_malformed_and_invalid_authorization_are_rejected(self):
        client = TestClient(index.app)
        with patch.object(index, "_enforce_rate_limits") as limits:
            malformed = client.post("/api/lesson/voice/jobs", json={"text": "বাংলা"},
                                    headers={"Authorization": "Basic not-bearer"})
        self.assertEqual(malformed.status_code, 401); limits.assert_not_called()
        with patch.object(index, "_sb_request", side_effect=HTTPException(status_code=401)) as auth_call, \
             patch.object(index, "_enforce_rate_limits") as limits:
            invalid = client.post("/api/lesson/voice/jobs", json={"text": "বাংলা"},
                                  headers={"Authorization": "Bearer invalid"})
        self.assertEqual(invalid.status_code, 401); auth_call.assert_called_once(); limits.assert_not_called()

    def test_owner_can_create_and_poll_audio_but_another_user_gets_uniform_404(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "voice.mp3"; audio.write_bytes(b"ID3-test-audio")
            class Engine:
                last_provider="piper"; last_model="bn_BD-google-medium"; last_error=None
                def generate_voice_with_alignment(self, text, language):
                    return audio, [{"text":"হ্যালো","offset":0,"duration":100,"source_start":0,"source_end":5}], True
            store, rows = fake_voice_job_store(); client = TestClient(index.app)
            with self.auth(USER_A), patch.object(index, "_enforce_rate_limits"), \
                 patch.object(index, "_voice_engine", return_value=Engine()), patch.object(index, "_sb_request", side_effect=store):
                queued=client.post("/api/lesson/voice/jobs",
                    json={"text":"বাংলা পাঠ। "*80,"language":"bengali","user_id":USER_B},
                    headers={"Authorization":f"Bearer {TOKEN}"})
                self.assertEqual(queued.status_code,202); job_id=queued.json()["job_id"]
                self.assertEqual(rows[job_id]["user_id"],USER_A)
                owner=client.get(f"/api/lesson/voice/jobs/{job_id}",headers={"Authorization":f"Bearer {TOKEN}"})
            self.assertEqual(owner.status_code,200); self.assertTrue(owner.json()["ok"])
            self.assertEqual(owner.json()["voice_provider"],"piper")
            with self.auth(USER_B), patch.object(index, "_enforce_rate_limits"), patch.object(index, "_sb_request", side_effect=store):
                other=client.get(f"/api/lesson/voice/jobs/{job_id}",headers={"Authorization":f"Bearer {TOKEN}"})
            self.assertEqual(other.status_code,404)
            self.assertNotIn("audio_base64",other.text); self.assertNotIn("voice_provider",other.text)

    def test_poll_requires_owner_and_expiry_filters(self):
        captured={}
        def read(path, token, *, method="GET", body=None, service=False, prefer=None):
            captured["path"]=path; return [{"status":"queued"}],None
        with patch.object(index,"_sb_request",side_effect=read):
            row=index._get_voice_job("00000000-0000-0000-0000-000000000001",USER_A)
        self.assertEqual(row["status"],"queued")
        self.assertIn(f"user_id=eq.{USER_A}",captured["path"])
        self.assertIn("expires_at=gt.",captured["path"])

    def test_poll_processing_returns_accepted_and_unknown_legacy_or_expired_is_404(self):
        client=TestClient(index.app); job_id="00000000-0000-0000-0000-000000000001"
        with self.auth(),patch.object(index,"_enforce_rate_limits"),patch.object(index,"_get_voice_job",return_value={"status":"processing"}) as lookup:
            response=client.get(f"/api/lesson/voice/jobs/{job_id}",headers={"Authorization":f"Bearer {TOKEN}"})
        self.assertEqual(response.status_code,202); lookup.assert_called_once_with(job_id,USER_A)
        with self.auth(),patch.object(index,"_enforce_rate_limits"),patch.object(index,"_get_voice_job",return_value=None):
            hidden=client.get(f"/api/lesson/voice/jobs/{job_id}",headers={"Authorization":f"Bearer {TOKEN}"})
        self.assertEqual(hidden.status_code,404); self.assertNotIn("audio_base64",hidden.text)

    def test_rate_limit_precedes_insert_and_failed_insert_does_not_enqueue_worker(self):
        calls=[]; store,_=fake_voice_job_store()
        def record(path,token,*,method="GET",body=None,service=False,prefer=None):
            if method=="POST": calls.append(("insert",dict(body or {})))
            return store(path,token,method=method,body=body,service=service,prefer=prefer)
        client=TestClient(index.app)
        with self.auth(), \
             patch.object(index,"_enforce_rate_limits",side_effect=lambda *a:calls.append(("limit",None))), \
             patch.object(index,"_sb_request",side_effect=record), \
             patch.object(BackgroundTasks,"add_task") as worker:
            response=client.post("/api/lesson/voice/jobs",json={"text":"বাংলা"},headers={"Authorization":f"Bearer {TOKEN}"})
        self.assertEqual(response.status_code,202); self.assertEqual([x[0] for x in calls],["limit","insert"])
        self.assertEqual(calls[1][1]["user_id"],USER_A)
        worker.assert_called_once()
        def fail(path,token,*,method="GET",body=None,service=False,prefer=None):
            if method=="DELETE": return None,None
            if method=="POST": raise HTTPException(status_code=502,detail="store unavailable")
            raise AssertionError(method)
        with self.auth(),patch.object(index,"_enforce_rate_limits"),patch.object(index,"_sb_request",side_effect=fail),patch.object(BackgroundTasks,"add_task") as enqueue:
            failed=client.post("/api/lesson/voice/jobs",json={"text":"বাংলা"},headers={"Authorization":f"Bearer {TOKEN}"})
        self.assertEqual(failed.status_code,502); enqueue.assert_not_called()

    def test_worker_cannot_reassign_owner(self):
        with patch.object(index,"_sb_request") as store:
            with self.assertRaises(ValueError): index._update_voice_job("job",{"user_id":USER_B})
        store.assert_not_called()


if __name__ == "__main__":
    unittest.main()
