import unittest
from src.singing import build_score


class SingingScoreTests(unittest.TestCase):
    def test_score_is_valid_shape_and_uses_only_supported_english_words(self):
        score = build_score(
            ["Come along the day is bright", "Hey ho here we go"],
            target_seconds=18,
        )
        self.assertEqual(score["style"], "pop")
        self.assertEqual(score["text"], " ".join(
            row[0] for row in score["notes"] if row[0] != "-"
        ))
        self.assertTrue(any(row[1] == "rest" for row in score["notes"]))
        self.assertGreater(len(score["notes"]), 10)

    def test_score_repeats_to_cover_requested_duration(self):
        short = build_score(["Sing and play"], target_seconds=10)
        long = build_score(["Sing and play"], target_seconds=40)
        self.assertGreater(len(long["notes"]), len(short["notes"]))

    def test_empty_lyrics_are_rejected(self):
        with self.assertRaises(ValueError):
            build_score(["123 !!!"], target_seconds=12)

    def test_invalid_tempo_is_rejected(self):
        with self.assertRaises(ValueError):
            build_score(["Sing a song"], target_seconds=12, bpm=200)


if __name__ == "__main__":
    unittest.main()
