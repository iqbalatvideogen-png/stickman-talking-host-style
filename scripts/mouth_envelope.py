#!/usr/bin/env python3
"""Turn a narration WAV into per-frame mouth states for a stick-figure host.

States: 0 = closed, 1 = half, 2 = open.

Method (deterministic, no ML):
  1. Read PCM WAV (8/16/24/32-bit int, mono or multi-channel) with the stdlib
     `wave` module; mix to mono; scale to [-1, 1].
  2. Compute RMS per video frame over a centred window of 1.25 frames
     (slight overlap, so short consonants still register).
  3. Convert to dBFS, then normalise against the clip's own loudness:
     ceiling = 95th percentile of voiced frames, floor = ceiling - range (default 24 dB),
     and anything under the gate (default -45 dBFS) is silence.
  4. Smooth with an attack/release follower (fast open, slower close) so the
     mouth snaps open on syllables and relaxes between them.
  5. Threshold into 3 states with hysteresis, then enforce a minimum hold
     (default 2 frames) so the mouth never flickers for a single frame.

Output JSON:
  {"fps": 30, "frames": [0,1,2,...], "env": [0.0..1.0 per frame],
   "states": ["closed","half","open"], "duration": seconds, "source": "voice.wav"}

Paste `frames` into the scene's `const MOUTH = [...]`, or load the JSON at build time.

Examples:
  python3 mouth_envelope.py voice/voice.wav --fps 30 --out scenes/mouth.json
  python3 mouth_envelope.py --demo $TMPDIR/demo.wav --out $TMPDIR/mouth.json
"""
import argparse
import json
import math
import sys
import wave

import numpy as np


def read_wav(path):
    with wave.open(path, "rb") as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if sw == 1:
        x = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128) / 128
    elif sw == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        v = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        v = np.where(v & 0x800000, v - 0x1000000, v)
        x = v.astype(np.float64) / 8388608
    elif sw == 4:
        x = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648
    else:
        raise SystemExit(f"unsupported sample width {sw} bytes (export 16-bit PCM WAV)")
    x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def envelope(x, sr, fps, gate_db, range_db, attack, release, win=1.25):
    hop = sr / fps
    nfr = max(1, int(math.ceil(len(x) / hop)))
    rms_db = np.full(nfr, -120.0)
    for i in range(nfr):
        a = int(max(0, (i + 0.5 - win / 2) * hop))
        b = int(min(len(x), (i + 0.5 + win / 2) * hop))
        if b > a:
            r = math.sqrt(float(np.mean(x[a:b] ** 2)) + 1e-12)
            rms_db[i] = 20 * math.log10(r)
    voiced = rms_db[rms_db > gate_db]
    ceil_db = float(np.percentile(voiced, 95)) if voiced.size else gate_db + 30
    floor_db = max(gate_db, ceil_db - range_db)
    lin = np.clip((rms_db - floor_db) / max(ceil_db - floor_db, 6), 0, 1)
    lin[rms_db <= gate_db] = 0
    # attack/release follower, coefficients per frame
    ka, kr = 1 - math.exp(-1 / max(attack * fps, 1e-6)), 1 - math.exp(-1 / max(release * fps, 1e-6))
    env, e = np.zeros(nfr), 0.0
    for i, v in enumerate(lin):
        e += (v - e) * (ka if v > e else kr)
        env[i] = e
    return env, ceil_db


def quantise(env, half, full, hyst, hold):
    out, state, held = [], 0, hold
    up = [half, full]
    for v in env:
        target = 2 if v >= full else 1 if v >= half else 0
        # hysteresis: leaving a state downward needs the level to drop below threshold - hyst
        if target < state and v > up[state - 1] - hyst:
            target = state
        if target != state and held < hold:
            target = state
        if target != state:
            state, held = target, 0
        held += 1
        out.append(state)
    return out


def demo_wav(path, sr=48000):
    """Synthetic 'speech': syllable bursts of a voiced buzz with pauses."""
    rng = np.random.default_rng(7)
    t = np.arange(int(sr * 4.0)) / sr
    f0 = 140 + 20 * np.sin(2 * np.pi * 0.7 * t)
    buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / sr)) * 0.3 + rng.normal(0, 0.02, t.size)
    amp = np.zeros_like(t)
    for s0 in np.arange(0.25, 3.6, 0.24):
        if 1.6 < s0 < 2.1:  # a pause
            continue
        loud = 0.35 + 0.65 * rng.random()
        amp += loud * np.exp(-0.5 * ((t - s0) / 0.035) ** 2)
    y = np.clip(buzz * amp, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def main():
    ap = argparse.ArgumentParser(description="WAV -> per-frame mouth states (0 closed, 1 half, 2 open) as JSON.")
    ap.add_argument("wav", help="input PCM WAV (narration only, no music)")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--out", help="output JSON path (default: stdout)")
    ap.add_argument("--gate", type=float, default=-45, help="dBFS below which the mouth is closed (default -45)")
    ap.add_argument("--window", type=float, default=1.25, help="RMS window in frames, centred on the frame (default 1.25)")
    ap.add_argument("--range", type=float, default=24, help="dB of dynamic range mapped to 0..1 below the ceiling (default 24)")
    ap.add_argument("--half", type=float, default=0.28, help="normalised level for half-open (default 0.28)")
    ap.add_argument("--full", type=float, default=0.62, help="normalised level for open (default 0.62)")
    ap.add_argument("--hyst", type=float, default=0.06, help="hysteresis on the way down (default 0.06)")
    ap.add_argument("--hold", type=int, default=2, help="minimum frames per state (default 2)")
    ap.add_argument("--attack", type=float, default=0.012, help="seconds (default 0.012)")
    ap.add_argument("--release", type=float, default=0.07, help="seconds (default 0.07)")
    ap.add_argument("--lead", type=int, default=1, help="shift states earlier by N frames; mouths read better slightly early (default 1)")
    ap.add_argument("--demo", action="store_true", help="first write a synthetic test WAV to the given path")
    a = ap.parse_args()
    if a.demo:
        demo_wav(a.wav)
    x, sr = read_wav(a.wav)
    env, ceil_db = envelope(x, sr, a.fps, a.gate, a.range, a.attack, a.release, a.window)
    frames = quantise(env, a.half, a.full, a.hyst, a.hold)
    if a.lead > 0:
        frames = frames[a.lead:] + [frames[-1]] * a.lead
    res = {"fps": a.fps, "duration": round(len(x) / sr, 3), "source": a.wav, "states": ["closed", "half", "open"],
           "ceil_dbfs": round(ceil_db, 1), "frames": frames, "env": [round(float(v), 3) for v in env]}
    txt = json.dumps(res, separators=(",", ":"))
    if a.out:
        with open(a.out, "w") as f:
            f.write(txt)
    else:
        sys.stdout.write(txt + "\n")
    n = len(frames)
    share = [round(frames.count(k) / n * 100, 1) for k in (0, 1, 2)]
    sys.stderr.write(f"{n} frames @ {a.fps} fps, closed/half/open % = {share}, ceiling {ceil_db:.1f} dBFS\n")


if __name__ == "__main__":
    main()
