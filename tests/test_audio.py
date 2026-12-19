import tempfile
import unittest
from pathlib import Path

from src.audio import AudioBackendUnavailable, make_audio


class AudioSafetyTests(unittest.TestCase):
    def test_legacy_spoken_tts_backend_is_disabled(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "audio.wav"
            with self.assertRaisesRegex(AudioBackendUnavailable, "legacy eSpeak/tone generator has been retired"):
                make_audio("hello children", output, "en-us", 10)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
