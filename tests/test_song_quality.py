import tempfile, unittest, wave
from pathlib import Path
import numpy as np
from src.song_quality import assess_song_audio

GOOD_MODEL = {
    "classification": "likely_full_song_candidate",
    "passed": True,
    "winning_label": "full_sung_song",
    "margin": 0.40,
}


def write_wav(path,x,rate=24000):
    pcm=(np.clip(x,-.99,.99)*32767).astype("<i2")
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm.tobytes())


class SongQualityTests(unittest.TestCase):
    def test_monotone_spoken_like_audio_fails_melody_and_model_gate(self):
        rate=24000; t=np.arange(rate*8)/rate
        env=.35+.25*(np.sin(2*np.pi*3.2*t)>0)
        x=.12*env*np.sin(2*np.pi*180*t)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"speech.wav"; write_wav(p,x); r=assess_song_audio(p)
            self.assertFalse(r["checks"]["melodic_pitch_movement"])
            self.assertFalse(r["checks"]["model_based_song_classification"])
            self.assertEqual(r["classification"],"rejected_or_not_proven_song")

    def test_melodic_track_with_stems_and_model_is_candidate_not_approved(self):
        rate=24000; t=np.arange(rate*12)/rate
        idx=np.floor(t/.5).astype(int)%8; freq=np.array([262,294,330,392,330,294,262,220])[idx]
        phase=2*np.pi*np.cumsum(freq)/rate; beatpos=np.mod(t,.5)
        vocal=.16*np.sin(phase)
        instrumental=.10*np.sin(2*np.pi*70*t)*np.exp(-beatpos*28)+.06*np.sin(2*np.pi*392*t)+.04*np.sin(2*np.pi*494*t)
        x=vocal+instrumental
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"song.wav"; v=Path(d)/"vocal.wav"; i=Path(d)/"instrumental.wav"
            write_wav(p,x); write_wav(v,vocal); write_wav(i,instrumental)
            r=assess_song_audio(p,vocal_path=v,instrumental_path=i,model_understanding=GOOD_MODEL)
            self.assertTrue(r["objective_checks_passed"],r["failed_checks"])
            self.assertEqual(r["classification"],"song_candidate_needs_human_review")
            self.assertFalse(r["production_approved"])

    def test_human_approval_without_model_or_stems_cannot_approve(self):
        rate=24000; t=np.arange(rate*8)/rate; f=np.array([262,294,330,392])[np.floor(t/.5).astype(int)%4]
        x=.14*np.sin(2*np.pi*np.cumsum(f)/rate)+.06*np.sin(2*np.pi*90*t)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.wav"; write_wav(p,x)
            r=assess_song_audio(p,human_listening_approved=True)
            self.assertFalse(r["production_approved"])
            self.assertFalse(r["checks"]["model_detected_prominent_backing"])
            self.assertFalse(r["checks"]["model_based_song_classification"])

    def test_mixed_full_song_can_use_model_for_backing_without_stems(self):
        rate=24000; t=np.arange(rate*12)/rate
        idx=np.floor(t/.5).astype(int)%8; freq=np.array([262,294,330,392,330,294,262,220])[idx]
        phase=2*np.pi*np.cumsum(freq)/rate; beatpos=np.mod(t,.5)
        x=.16*np.sin(phase)+.10*np.sin(2*np.pi*70*t)*np.exp(-beatpos*28)+.06*np.sin(2*np.pi*392*t)+.04*np.sin(2*np.pi*494*t)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"song.wav"; write_wav(p,x)
            r=assess_song_audio(p,model_understanding=GOOD_MODEL)
            self.assertTrue(r["objective_checks_passed"],r["failed_checks"])
            self.assertEqual(r["classification"],"song_candidate_needs_human_review")
            self.assertTrue(r["checks"]["model_detected_prominent_backing"])
            self.assertFalse(r["production_approved"])

    def test_model_speech_result_fails_even_with_musical_signal(self):
        rate=24000; t=np.arange(rate*8)/rate
        f=np.array([262,294,330,392])[np.floor(t/.5).astype(int)%4]
        x=.14*np.sin(2*np.pi*np.cumsum(f)/rate)+.06*np.sin(2*np.pi*90*t)
        speech_model={"classification":"likely_speech_or_voiceover","passed":False}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.wav"; write_wav(p,x)
            r=assess_song_audio(p,model_understanding=speech_model)
            self.assertFalse(r["checks"]["model_based_song_classification"])


if __name__=="__main__": unittest.main()
