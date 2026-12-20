import unittest
from importlib.util import find_spec

from src.engines.english_engine import _arpabet_to_ipa, _word_pronunciation as english_pronunciation
from src.engines.bangla_engine import _word_pronunciation as bangla_pronunciation
from src.engines.global_core import GlobalCore
from src.engines.output_validator import EngineOutputValidator


class EnglishPronunciationTests(unittest.TestCase):
    @unittest.skipUnless(find_spec("pronouncing"), "optional pronouncing package not installed")
    def test_hello_matches_the_cmu_pronouncing_dictionary_reference(self):
        result = english_pronunciation({"words": ["hello"]})
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["dictionary"], "CMU Pronouncing Dictionary")
        self.assertEqual(result["accent"], "General American (CMU Pronouncing Dictionary)")
        self.assertEqual(result["words"][0]["pronunciations"][0]["arpabet"], "HH AH0 L OW1")
        self.assertEqual(result["words"][0]["pronunciations"][0]["ipa"], "/həˈloʊ/")

    @unittest.skipUnless(find_spec("pronouncing"), "optional pronouncing package not installed")
    def test_english_batch_preserves_the_requested_word_order(self):
        result = english_pronunciation({"words": ["hello", "world"]})
        self.assertTrue(result["ok"], result)
        self.assertEqual([item["word"] for item in result["words"]], ["hello", "world"])


    def test_arpabet_stress_is_preserved_in_ipa_output(self):
        self.assertEqual(
            _arpabet_to_ipa(["HH", "AH0", "L", "OW1"]),
            "həˈloʊ",
        )
        self.assertEqual(
            _arpabet_to_ipa(["P", "ER1", "M", "IH0", "T"]),
            "ˈpɝmɪt",
        )

    @unittest.skipUnless(find_spec("pronouncing"), "optional pronouncing package not installed")
    def test_global_core_executes_the_registered_english_pronunciation_capability(self):
        result = GlobalCore().route("english", "word_pronunciation", {"words": ["hello"]})
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["result"]["words"][0]["pronunciations"][0]["ipa"], "/həˈloʊ/")
        validation = EngineOutputValidator().validate(
            "word_pronunciation", result["result"], {"words": ["hello"]}
        )
        self.assertTrue(validation["display_allowed"], validation)
        self.assertEqual(validation["release_decision"], "needs_review")


    def test_dictionary_lookup_rejects_phrases_and_unknown_words_without_guessing(self):
        self.assertEqual(
            english_pronunciation({"words": ["hello world"]})["error"],
            "each_entry_must_be_one_english_word",
        )
        if find_spec("pronouncing"):
            result = english_pronunciation({"words": ["zzqvwordnotindictionary"]})
            self.assertEqual(result["error"], "word_not_found_in_cmudict")


class BanglaPronunciationTests(unittest.TestCase):
    @unittest.skipUnless(find_spec("epitran"), "optional epitran package not installed")
    def test_bangla_word_uses_the_eastern_bengali_ipa_mapping(self):
        result = bangla_pronunciation({"words": ["বাংলা"]})
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["dialect_code"], "ben-Beng-east")
        self.assertEqual(result["transcriber"], "Epitran")
        self.assertTrue(result["words"][0]["ipa"].startswith("/") and result["words"][0]["ipa"].endswith("/"))
        self.assertNotEqual(result["words"][0]["ipa"].strip("/"), "বাংলা")
        self.assertIn("Not an audio-verified pronunciation", result["limitation"])

    @unittest.skipUnless(find_spec("epitran"), "optional epitran package not installed")
    def test_global_core_executes_the_registered_bangla_pronunciation_capability(self):
        result = GlobalCore().route("bangla", "word_pronunciation", {"words": ["বাংলা"]})
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["result"]["dialect_code"], "ben-Beng-east")
        validation = EngineOutputValidator().validate(
            "word_pronunciation", result["result"], {"words": ["বাংলা"]}
        )
        self.assertTrue(validation["display_allowed"], validation)
        self.assertEqual(validation["release_decision"], "needs_review")


    @unittest.skipUnless(find_spec("epitran"), "optional epitran package not installed")
    def test_bangla_batch_preserves_the_requested_word_order(self):
        result = bangla_pronunciation({"words": ["বাংলা", "ভালো"]})
        self.assertTrue(result["ok"], result)
        self.assertEqual([item["word"] for item in result["words"]], ["বাংলা", "ভালো"])


    def test_bangla_pronunciation_rejects_phrases_and_non_bangla_input(self):
        self.assertEqual(
            bangla_pronunciation({"words": ["বাংলা ভাষা"]})["error"],
            "each_entry_must_be_one_bangla_word",
        )
        self.assertEqual(
            bangla_pronunciation({"words": ["Bangla"]})["error"],
            "each_entry_must_be_one_bangla_word",
        )

    @unittest.skipUnless(find_spec("epitran"), "optional epitran package not installed")
    def test_supported_general_bengali_dialect_can_be_requested_explicitly(self):
        result = bangla_pronunciation({"words": ["বাংলা"], "dialect": "ben-Beng"})
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["dialect_code"], "ben-Beng")


if __name__ == "__main__":
    unittest.main()
