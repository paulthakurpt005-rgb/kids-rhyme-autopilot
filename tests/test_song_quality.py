import tempfile, unittest, wave
from pathlib import Path
import numpy as np
from src.song_quality import assess_song_audio

def write_wav(path,x,rate=24000):
    pcm=(np.clip(x,-.99,.99)*32767).astype("<i2")
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm.tobytes())

class SongQualityTests(unittest.TestCase):
    def test_monotone_spoken_like_audio_fails_melody(self):
        rate=24000; t=np.arange(rate*8)/rate
        env=.35+.25*(np.sin(2*np.pi*3.2*t)>0)
        x=.12*env*np.sin(2*np.pi*180*t)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"speech.wav"; write_wav(p,x); r=assess_song_audio(p)
            self.assertFalse(r["checks"]["melodic_pitch_movement"])
            self.assertEqual(r["classification"],"rejected_or_not_proven_song")
    def test_melodic_track_is_candidate_not_approved(self):
        rate=24000; t=np.arange(rate*12)/rate
        idx=np.floor(t/.5).astype(int)%8; freq=np.array([262,294,330,392,330,294,262,220])[idx]
        phase=2*np.pi*np.cumsum(freq)/rate; beatpos=np.mod(t,.5)
        x=.16*np.sin(phase)+.10*np.sin(2*np.pi*70*t)*np.exp(-beatpos*28)+.06*np.sin(2*np.pi*392*t)+.04*np.sin(2*np.pi*494*t)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"song.wav"; v=Path(d)/"vocal.wav"; i=Path(d)/"instrumental.wav"
            write_wav(p,x); write_wav(v,.16*np.sin(phase)); write_wav(i,.10*np.sin(2*np.pi*70*t)*np.exp(-beatpos*28)+.06*np.sin(2*np.pi*392*t)+.04*np.sin(2*np.pi*494*t))
            r=assess_song_audio(p,vocal_path=v,instrumental_path=i)
            self.assertTrue(r["objective_checks_passed"],r["failed_checks"])
            self.assertEqual(r["classification"],"song_candidate_needs_human_review")
            self.assertFalse(r["production_approved"])
    def test_missing_backing_stems_cannot_be_approved(self):
        rate=24000; t=np.arange(rate*8)/rate; f=np.array([262,294,330,392])[np.floor(t/.5).astype(int)%4]
        x=.14*np.sin(2*np.pi*np.cumsum(f)/rate)+.06*np.sin(2*np.pi*90*t)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.wav"; write_wav(p,x); r=assess_song_audio(p,human_listening_approved=True)
            self.assertFalse(r["production_approved"])
            self.assertFalse(r["checks"]["instrumental_backing_verifiable"])

if __name__=="__main__": unittest.main()
