import os
import unittest
from unittest.mock import patch

from fastapi import HTTPException
from fastapi.testclient import TestClient

from api.index import app


class LocalGuestModeTests(unittest.TestCase):
    def setUp(self):
        self.body = {"question": "Explain a concept"}

    def test_loopback_development_guest_is_rate_limited_and_not_persisted(self):
        with patch.dict(os.environ, {
            "ENVIRONMENT": "development",
            "MINDLOOM_LOCAL_GUEST_MODE": "1",
        }):
            client = TestClient(app, client=("127.0.0.1", 12345))
            with patch("api.index._enforce_rate_limits") as limits, \
                 patch("api.index._create_lesson", return_value={"ok": True}) as create:
                response = client.post("/api/lesson", json=self.body)

        self.assertEqual(response.status_code, 200)
        limits.assert_called_once()
        self.assertEqual(create.call_args.args[1:], (None, None))
        self.assertNotIn("session", response.json())
        self.assertNotIn("saved", response.json())

    def test_guest_mode_is_disabled_in_production(self):
        with patch.dict(os.environ, {
            "ENVIRONMENT": "production",
            "MINDLOOM_LOCAL_GUEST_MODE": "1",
        }), patch("api.index._authenticated_user",
                  side_effect=HTTPException(status_code=401, detail="Sign in to continue.")):
            client = TestClient(app, client=("127.0.0.1", 12345))
            with patch("api.index._create_lesson") as create:
                response = client.post("/api/lesson", json=self.body)

        self.assertEqual(response.status_code, 401)
        create.assert_not_called()

    def test_guest_mode_is_disabled_for_non_loopback_clients(self):
        with patch.dict(os.environ, {
            "ENVIRONMENT": "development",
            "MINDLOOM_LOCAL_GUEST_MODE": "1",
        }), patch("api.index._authenticated_user",
                  side_effect=HTTPException(status_code=401, detail="Sign in to continue.")):
            client = TestClient(app, client=("192.0.2.10", 12345))
            with patch("api.index._create_lesson") as create:
                response = client.post("/api/lesson", json=self.body)

        self.assertEqual(response.status_code, 401)
        create.assert_not_called()

    def test_invalid_authorization_never_falls_back_to_guest(self):
        with patch.dict(os.environ, {
            "ENVIRONMENT": "development",
            "MINDLOOM_LOCAL_GUEST_MODE": "1",
        }), patch("api.index._authenticated_user",
                  side_effect=HTTPException(status_code=401, detail="Invalid token.")):
            client = TestClient(app, client=("127.0.0.1", 12345))
            with patch("api.index._create_lesson") as create:
                response = client.post(
                    "/api/lesson",
                    json=self.body,
                    headers={"Authorization": "Bearer invalid-token"},
                )

        self.assertEqual(response.status_code, 401)
        create.assert_not_called()


if __name__ == "__main__":
    unittest.main()
