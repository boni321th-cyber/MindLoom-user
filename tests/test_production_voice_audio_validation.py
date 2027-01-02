import base64
import unittest

from scripts.production_voice_owner_isolation_smoke import validate_completed_audio_result


def mp3_result(**overrides):
    audio = b"\xff\xf3\x64\xc4" + (b"\x00" * 256)
    result = {
        "ok": True,
        "audio_base64": base64.b64encode(audio).decode("ascii"),
        "audio_mime": "audio/mpeg",
        "voice_provider": "edge-tts",
        "voice_model": "en-US-AriaNeural",
        "voice_locale": "en-US",
        "alignment_complete": True,
        "word_boundaries": [{"text": "hello", "start": 0.0, "end": 0.2}],
    }
    result.update(overrides)
    return result


class CompletedVoiceAudioValidationTests(unittest.TestCase):
    def test_valid_mp3_result_returns_only_safe_metadata(self):
        metadata = validate_completed_audio_result(mp3_result())
        self.assertEqual(metadata["audio_mime"], "audio/mpeg")
        self.assertEqual(metadata["voice_provider"], "edge-tts")
        self.assertEqual(metadata["word_boundary_count"], 1)
        self.assertNotIn("audio_base64", metadata)

    def test_valid_wav_container_is_accepted(self):
        audio = b"RIFF" + (128).to_bytes(4, "little") + b"WAVE" + (b"\x00" * 128)
        result = mp3_result(
            audio_base64=base64.b64encode(audio).decode("ascii"),
            audio_mime="audio/wav",
            voice_provider="google-gemini-tts",
            voice_model="gemini-tts",
            voice_locale="bn-BD",
            alignment_complete=False,
            word_boundaries=[],
        )
        metadata = validate_completed_audio_result(result, expected_locale="bn-BD")
        self.assertEqual(metadata["audio_mime"], "audio/wav")
        self.assertFalse(metadata["alignment_complete"])
        self.assertEqual(metadata["word_boundary_count"], 0)

    def test_failed_generation_is_not_accepted(self):
        with self.assertRaisesRegex(ValueError, "ok=true"):
            validate_completed_audio_result(mp3_result(ok=False))

    def test_missing_or_invalid_audio_payload_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "no audio payload"):
            validate_completed_audio_result(mp3_result(audio_base64=""))
        with self.assertRaisesRegex(ValueError, "invalid base64"):
            validate_completed_audio_result(mp3_result(audio_base64="not-base64!"))

    def test_mime_and_container_signature_must_match(self):
        with self.assertRaisesRegex(ValueError, "signature"):
            validate_completed_audio_result(mp3_result(audio_mime="audio/wav"))
        with self.assertRaisesRegex(ValueError, "signature"):
            validate_completed_audio_result(mp3_result(audio_mime="audio/ogg"))

    def test_expected_locale_is_enforced(self):
        with self.assertRaisesRegex(ValueError, "locale mismatch"):
            validate_completed_audio_result(mp3_result(), expected_locale="bn-BD")
        bengali = mp3_result(voice_locale="bn-BD")
        self.assertEqual(
            validate_completed_audio_result(bengali, expected_locale="bn-BD")["voice_locale"],
            "bn-BD",
        )

    def test_provider_metadata_is_required(self):
        with self.assertRaisesRegex(ValueError, "provider/model/locale"):
            validate_completed_audio_result(mp3_result(voice_provider="unknown"))

    def test_alignment_metadata_is_validated_without_faking_completeness(self):
        partial = mp3_result(alignment_complete=False, word_boundaries=[])
        self.assertFalse(validate_completed_audio_result(partial)["alignment_complete"])
        with self.assertRaisesRegex(ValueError, "marked complete"):
            validate_completed_audio_result(mp3_result(word_boundaries=[]))
        with self.assertRaisesRegex(ValueError, "invalid timing"):
            validate_completed_audio_result(
                mp3_result(word_boundaries=[{"text": "bad", "start": 0.4, "end": 0.2}])
            )


if __name__ == "__main__":
    unittest.main()
