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

if __name__=="__main__": unittest.main()
