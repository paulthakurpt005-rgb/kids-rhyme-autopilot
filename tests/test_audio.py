import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.audio import AudioBackendUnavailable, audio_backend_configured, make_audio


class AudioSafetyTests(unittest.TestCase):
    def test_backend_is_not_configured_by_default(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(audio_backend_configured())
            with tempfile.TemporaryDirectory() as folder:
                output = Path(folder) / "audio.wav"
                with self.assertRaisesRegex(AudioBackendUnavailable, "ACE-Step backend is not configured"):
                    make_audio("hello children", output, "en-us", 10)
                self.assertFalse(output.exists())

    def test_backend_requires_explicit_local_api_url(self):
        with patch.dict(os.environ, {"ACESTEP_API_URL": "http://127.0.0.1:8001"}):
            self.assertTrue(audio_backend_configured())


if __name__ == "__main__":
    unittest.main()
