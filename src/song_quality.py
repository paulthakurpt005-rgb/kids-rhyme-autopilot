from __future__ import annotations
"""Objective plus model-based song-vs-speech screening; human review remains mandatory."""
import math, wave
from pathlib import Path
import numpy as np


def _read_wav(path: Path):
    with wave.open(str(path), "rb") as w:
        ch, width, rate, frames = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(frames)
    if width == 1: x=(np.frombuffer(raw,np.uint8).astype(np.float32)-128)/128
    elif width == 2: x=np.frombuffer(raw,"<i2").astype(np.float32)/32768
    elif width == 4: x=np.frombuffer(raw,"<i4").astype(np.float32)/2147483648
    else: raise ValueError("Only PCM WAV 8/16/32-bit audio is supported")
    if ch > 1: x=x.reshape(-1,ch).mean(axis=1)
    return x,rate


def _features(x, rate):
    x=np.asarray(x,dtype=np.float32)
    if x.size < rate*3: raise ValueError("Audio must be at least 3 seconds long")
    x=x-float(np.mean(x)); peak=float(np.max(np.abs(x))); rms=float(np.sqrt(np.mean(x*x))+1e-12)
    frame=int(rate*.04); hop=int(rate*.02); win=np.hanning(frame).astype(np.float32)
    pitches=[]; energy=[]
    for start in range(0,len(x)-frame,hop):
        chunk=x[start:start+frame]; e=float(np.sqrt(np.mean(chunk*chunk))+1e-12); energy.append(e)
        if e < max(.003,rms*.08): pitches.append(0.); continue
        y=chunk*win; nfft=1<<int(math.ceil(math.log2(2*len(y))))
        spec=np.fft.rfft(y,n=nfft); ac=np.fft.irfft(spec*np.conj(spec),n=nfft)[:len(y)]
        lo=max(1,int(rate/1000)); hi=min(len(ac)-1,int(rate/75))
        if hi<=lo or ac[0]<=1e-10: pitches.append(0.); continue
        lag=lo+int(np.argmax(ac[lo:hi])); conf=float(ac[lag]/(ac[0]+1e-12)); hz=rate/lag
        pitches.append(float(hz) if conf>.30 and 75<=hz<=1000 else 0.)
    p=np.asarray(pitches); voiced=p[p>0]; vf=float(len(voiced)/max(1,len(p)))
    if len(voiced):
        midi=69+12*np.log2(voiced/440); span=float(np.percentile(midi,90)-np.percentile(midi,10))
        q=np.round(midi).astype(int); changes=int(np.count_nonzero(np.diff(q)))
        runs=[]; run=1
        for l,r in zip(q[:-1],q[1:]):
            if l==r: run+=1
            else: runs.append(run*hop/rate); run=1
        runs.append(run*hop/rate); hold=float(np.median(runs))
    else: span=0.; changes=0; hold=0.
    env=np.asarray(energy,dtype=np.float32); env-=float(np.mean(env))
    if len(env)>10 and float(np.std(env))>1e-7:
        ac=np.correlate(env,env,mode="full")[len(env)-1:]; ac/=ac[0]+1e-12
        lo=max(1,int(.33*rate/hop)); hi=min(len(ac)-1,int(1.*rate/hop))
        beat=float(np.max(ac[lo:hi+1])) if hi>lo else 0.
    else: beat=0.
    return {"duration_seconds":round(len(x)/rate,2),"sample_rate":rate,"rms":round(rms,5),
      "peak":round(peak,5),"clipped_fraction":round(float(np.mean(np.abs(x)>=.999)),5),
      "voiced_fraction":round(vf,3),"melodic_pitch_span_semitones":round(span,2),
      "distinct_note_transitions":changes,"median_note_hold_seconds":round(hold,3),
      "beat_periodicity":round(beat,3)}


def assess_song_audio(mix_path: Path, *, vocal_path: Path|None=None,
                      instrumental_path: Path|None=None,
                      model_understanding: dict|None=None,
                      human_listening_approved: bool=False) -> dict:
    """Require signal checks, local model song classification, backing evidence and human review."""
    mix,rate=_read_wav(mix_path); f=_features(mix,rate)
    model_passed=bool(
        model_understanding
        and model_understanding.get("passed") is True
        and model_understanding.get("classification")=="likely_full_song_candidate"
    )
    checks={
      "enough_voiced_content":f["voiced_fraction"]>=.18,
      "melodic_pitch_movement":f["melodic_pitch_span_semitones"]>=4.0 and f["distinct_note_transitions"]>=5,
      "sustained_musical_phrasing":f["median_note_hold_seconds"]>=.02,
      "regular_musical_pulse":f["beat_periodicity"]>=.08,
      "not_clipped":f["clipped_fraction"]<=.005,
      "audible_dynamic_range":f["rms"]>=.008 and f["peak"]>=.04,
      "model_based_song_classification":model_passed,
    }
    stems=None
    if vocal_path is not None or instrumental_path is not None:
        if vocal_path is None or instrumental_path is None:
            checks["both_vocal_and_instrumental_stems"]=False
        else:
            v,vr=_read_wav(vocal_path); i,ir=_read_wav(instrumental_path)
            if vr!=ir or not len(v) or not len(i):
                checks["valid_separate_stems"]=False
            else:
                vrms=float(np.sqrt(np.mean(v*v))+1e-12); irms=float(np.sqrt(np.mean(i*i))+1e-12)
                db=20*math.log10(irms/(vrms+1e-12))
                stems={"vocal_rms":round(vrms,5),"instrumental_rms":round(irms,5),"instrumental_to_vocal_db":round(db,2)}
                checks["prominent_instrumental_backing"]=db>=-8
                checks["vocal_not_buried"]=db<=3
    else:
        # Mixed full-song outputs may not expose stems. In that case, accept
        # the local model's explicit full-song-with-backing classification as
        # supporting evidence, but never as a replacement for human listening.
        checks["model_detected_prominent_backing"]=model_passed
    failed=[k for k,v in checks.items() if not v]; objective=not failed
    approved=objective and human_listening_approved
    return {"classification":"approved_song" if approved else ("song_candidate_needs_human_review" if objective else "rejected_or_not_proven_song"),
      "objective_checks_passed":objective,"human_listening_approved":bool(human_listening_approved),
      "production_approved":approved,"checks":checks,"failed_checks":failed,"features":f,
      "model_understanding":model_understanding,"stem_analysis":stems,
      "limitations":["CLAP compares audio/text similarity; its relative scores are not calibrated probabilities.",
        "It cannot reliably determine human vs synthetic voice, child appeal, lyric suitability, natural pronunciation, metallic timbre or catchiness.",
        "The CLAP margin is a screening heuristic and needs validation on real nursery-rhyme examples.",
        "A human must listen to the complete track; objective and model passes alone never authorize publication."]}
