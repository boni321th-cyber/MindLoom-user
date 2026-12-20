"""Coverage tests for subject-specific teacher guidance in lesson generation."""
import unittest

from src.ai_engine import AIEngine, _SUBJECT_GUIDE
from src.engines.global_core import get_global_core


class SubjectTeachingGuideTests(unittest.TestCase):
    def test_every_registered_subject_has_domain_specific_teaching_guidance(self):
        registered = set(get_global_core().subjects)
        guide_subjects = {"mathematics" if item == "math" else item
                          for item in _SUBJECT_GUIDE if item != "science"}
        self.assertEqual(registered, guide_subjects)
        for subject, guide in _SUBJECT_GUIDE.items():
            with self.subTest(subject=subject):
                self.assertGreaterEqual(len(guide), 100)

    def test_subject_guidance_is_injected_into_bengali_and_english_prompts(self):
        engine = AIEngine()
        for subject in get_global_core().subjects:
            with self.subTest(subject=subject):
                guide_key = "math" if subject == "mathematics" else subject
                guide = _SUBJECT_GUIDE[guide_key]
                for language in ("Bengali", "English"):
                    _, prompt = engine._build_prompt(
                        guide_key, "temporary test concept", language, "beginner"
                    )
                    self.assertIn(f"SUBJECT GUIDANCE ({guide_key}): {guide}", prompt)
                    self.assertIn("LESSON ARC", prompt)
                    self.assertIn("PRACTICE QUESTION", prompt)
                    self.assertIn("ACTIVE RETRIEVAL", prompt)
                    self.assertIn("SELF-EXPLANATION", prompt)
                    self.assertIn("SPACED REVIEW", prompt)
                    self.assertIn("INTERLEAVING", prompt)
                    self.assertIn("MULTIMODAL ALIGNMENT", prompt)
                    if guide_key == "math":
                        self.assertIn("MATHEMATICS PRACTICE", prompt)
                        self.assertIn("productive struggle", prompt)
                    if guide_key in {"biology", "chemistry", "physics", "geography",
                                     "astronomy", "engineering", "electronics"}:
                        self.assertIn("SCIENCE AND ENGINEERING PRACTICE", prompt)
                        self.assertIn("crosscutting lenses", prompt)

    def test_teacher_delivery_is_patient_and_explains_why_before_how(self):
        engine = AIEngine()
        for language in ("Bengali", "English"):
            with self.subTest(language=language):
                system, prompt = engine._build_prompt(
                    "mathematics", "temporary test concept", language, "beginner"
                )
                self.assertIn("thoughtful human teacher", system)
                self.assertIn("explain WHY before HOW", prompt)
                self.assertIn("2-3 short, complete sentences", prompt)
                self.assertIn("The first sentence introduces the single idea or gives a natural bridge", prompt)
                self.assertIn("Reveal only the current step at a time in the player", prompt)
                self.assertIn("the teacher explains aloud why the transformation is valid", prompt)

    def test_teacher_voice_explains_instead_of_reading_the_board(self):
        engine = AIEngine()
        for language in ("Bengali", "English"):
            with self.subTest(language=language):
                system, prompt = engine._build_prompt(
                    "mathematics", "temporary test concept", language, "beginner"
                )
                self.assertIn("not as a narrator reading a textbook or a list", system)
                self.assertIn("spoken say is the teacher's explanation, not a verbatim reading", system)
                self.assertIn("TEACHER PRESENCE AND NATURAL HUMAN DELIVERY", prompt)
                self.assertIn("must not merely read or paraphrase the board text", prompt)
                self.assertIn("visual thinking surface, not a transcript", prompt)
                self.assertIn("Do not force a question or conversational filler into every step", prompt)
                self.assertIn("exaggerated praise", prompt)

    def test_bengali_teacher_voice_uses_natural_student_facing_language(self):
        engine = AIEngine()
        system, _ = engine._build_prompt(
            "mathematics", "temporary test concept", "Bengali", "beginner"
        )
        self.assertIn("তুমি", system)
        self.assertIn("Bangladeshi Bengali", system)
        self.assertIn("without forced excitement", system)


    def test_guides_include_domain_safety_or_method_constraints(self):
        expected_phrases = {
            "electronics": "component-rating",
            "computer_science": "complexity",
            "accounting_finance": "currency",
            "psychology": "diagnosing",
            "law": "jurisdiction",
            "engineering": "failure modes",
            "health_sports_science": "diagnosis",
        }
        for subject, phrase in expected_phrases.items():
            with self.subTest(subject=subject):
                self.assertIn(phrase, _SUBJECT_GUIDE[subject].lower())


if __name__ == "__main__":
    unittest.main()
