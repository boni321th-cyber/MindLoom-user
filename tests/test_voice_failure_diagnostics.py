import unittest

from api.index import _voice_failure_reason


class VoiceFailureDiagnosticTests(unittest.TestCase):
    def test_missing_dependency_is_distinguished(self):
        self.assertEqual(
            _voice_failure_reason("ModuleNotFoundError: No module named edge_tts"),
            "voice_dependency_missing",
        )

    def test_timeout_is_distinguished(self):
        self.assertEqual(_voice_failure_reason("RuntimeError: voice_generation_timeout"), "voice_generation_timeout")

    def test_missing_word_boundaries_is_distinguished(self):
        self.assertEqual(_voice_failure_reason("RuntimeError: voice_provider_returned_no_word_boundaries"), "voice_alignment_unavailable")

    def test_unknown_voice_id_is_distinguished(self):
        self.assertEqual(_voice_failure_reason("RuntimeError: voice not found"), "voice_id_unavailable")

    def test_network_failure_is_distinguished(self):
        self.assertEqual(_voice_failure_reason("RuntimeError: websocket handshake failed"), "voice_provider_unreachable")

    def test_unknown_provider_failure_is_safe(self):
        self.assertEqual(_voice_failure_reason("RuntimeError: private provider detail"), "voice_provider_error")


if __name__ == "__main__":
    unittest.main()
