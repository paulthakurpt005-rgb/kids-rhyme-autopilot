import unittest
from src.creative import make_song, THEMES

class PipelineTests(unittest.TestCase):
    def test_all_themes_have_bilingual_original_text(self):
        for theme in THEMES:
            en=make_song(theme,"en","test-seed")
            hi=make_song(theme,"hi","test-seed")
            self.assertTrue(en["title"] and hi["title"])
            self.assertGreaterEqual(len(en["lines"]),8)
            self.assertGreaterEqual(len(hi["lines"]),8)
            self.assertNotEqual(en["lyrics"],hi["lyrics"])
    def test_unknown_theme_fails(self):
        with self.assertRaises(KeyError): make_song("unknown","en","seed")
    def test_creative_brief_has_story_and_editing_direction(self):
        song=make_song("animals","en","unique-test-seed")
        self.assertEqual(len(song["characters"]),3)
        self.assertGreaterEqual(len(song["story_beats"]),5)
        self.assertIn("music_direction",song["editing_direction"])
        self.assertIn("transitions",song["editing_direction"])
    def test_recent_characters_are_rotated(self):
        first=make_song("animals","en","first-character-seed")
        history=[{"signature":first["signature"],"characters":first["characters"]}]
        second=make_song("animals","en","second-character-seed",history)
        self.assertTrue(set(first["characters"]).isdisjoint(second["characters"]))
        self.assertNotEqual(first["signature"],second["signature"])

if __name__=="__main__": unittest.main()
