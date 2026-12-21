import unittest

from src.ai_engine import AIEngine


class TeachingSequenceContractTests(unittest.TestCase):
    @staticmethod
    def lesson(content="x + 2 = 5", sequence=None, draw_type="math"):
        units = sequence if sequence is not None else [
            {"write": "x", "pronounce": "এক্স", "explain": "এটি অজানা মান।"},
            {"write": "+ 2", "pronounce": "যোগ দুই", "explain": "এটি দুই যোগ বোঝায়।"},
            {"write": "= 5", "pronounce": "সমান পাঁচ", "explain": "দুই পাশের মান সমান।"},
        ]
        return {
            "title": "Equation",
            "steps": [{
                "say": "We isolate the unknown by undoing addition.",
                "draw": {"type": draw_type, "content": content},
                "sequence": units,
            } for _ in range(3)],
        }

    def test_preserves_ordered_write_pronounce_explain_units(self):
        result = AIEngine._normalize(self.lesson())
        self.assertIsNotNone(result)
        self.assertEqual([item["write"] for item in result["steps"][0]["sequence"]], ["x", "+ 2", "= 5"])
        self.assertEqual(result["steps"][0]["draw"]["type"], "math")

    def test_rejects_sequence_that_does_not_reproduce_board_content(self):
        sequence = [{"write": "x + 2 = 6", "pronounce": "এক্স যোগ দুই সমান ছয়", "explain": "এটি একটি সমীকরণ।"}]
        self.assertIsNone(AIEngine._normalize(self.lesson(sequence=sequence)))

    def test_rejects_missing_pronunciation_or_explanation(self):
        sequence = [{"write": "x + 2 = 5", "pronounce": "", "explain": "সমীকরণটি দেখি।"}]
        self.assertIsNone(AIEngine._normalize(self.lesson(sequence=sequence)))

    def test_rejects_unknown_draw_types_instead_of_silently_converting_them(self):
        self.assertIsNone(AIEngine._normalize(self.lesson(draw_type="unknown")))

    def test_rejects_missing_sequence_instead_of_fabricating_one(self):
        lesson = self.lesson()
        for step in lesson["steps"]:
            step.pop("sequence")
        self.assertIsNone(AIEngine._normalize(lesson))


if __name__ == "__main__":
    unittest.main()
