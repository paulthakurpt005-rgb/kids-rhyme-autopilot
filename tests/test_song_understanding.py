import unittest

from src.song_understanding import summarize_segment_scores


class SongUnderstandingTests(unittest.TestCase):
    def test_full_song_wins_only_with_margin(self):
        row = {
            "full_sung_song": 0.72,
            "spoken_lyrics": 0.08,
            "spoken_voiceover_music": 0.10,
            "instrumental_only": 0.06,
            "unaccompanied_singing": 0.04,
        }
        result = summarize_segment_scores([row, row])
        self.assertTrue(result["passed"])
        self.assertEqual(result["classification"], "likely_full_song_candidate")

    def test_spoken_lyrics_are_not_misclassified_as_song(self):
        row = {
            "full_sung_song": 0.12,
            "spoken_lyrics": 0.61,
            "spoken_voiceover_music": 0.18,
            "instrumental_only": 0.05,
            "unaccompanied_singing": 0.04,
        }
        result = summarize_segment_scores([row])
        self.assertFalse(result["passed"])
        self.assertEqual(result["classification"], "likely_speech_or_voiceover")

    def test_close_scores_are_ambiguous_and_need_human_review(self):
        row = {
            "full_sung_song": 0.32,
            "spoken_lyrics": 0.30,
            "spoken_voiceover_music": 0.18,
            "instrumental_only": 0.10,
            "unaccompanied_singing": 0.10,
        }
        result = summarize_segment_scores([row])
        self.assertFalse(result["passed"])
        self.assertEqual(result["classification"], "ambiguous_or_not_proven_song")
        self.assertTrue(result["human_listening_required"])

    def test_empty_segments_rejected(self):
        with self.assertRaises(ValueError):
            summarize_segment_scores([])


if __name__ == "__main__":
    unittest.main()
