# Mouth sync and semantic captions

## Why an RMS envelope (and when it is not enough)

A stick-figure host has three mouth shapes, not a phoneme set. Loudness alone predicts "mouth open vs closed" well enough for that: vowels are loud, closures (p, b, m) and pauses are quiet. Phoneme-accurate visemes only pay off for realistic faces; for this style they add cost and look busier.

Limits: sustained consonants (s, f) are loud but mouth-narrow, so they read as half-open; whispered passages may stay closed. Accept these or hand-edit a few frames in the JSON.

## `scripts/mouth_envelope.py` pipeline

1. Read the dry voice WAV with stdlib `wave` (8/16/24/32-bit PCM), mix to mono, scale to [−1, 1].
2. Per video frame, RMS over a centred window of 1.25 frames (`--window`).
3. Convert to dBFS. Ceiling = 95th percentile of frames above the gate; floor = ceiling − `--range` (24 dB). Map linearly to 0–1; anything below `--gate` (−45 dBFS) is 0.
4. Attack/release follower: attack 12 ms (snaps open), release 70 ms (relaxes).
5. Quantise: `>= --full` (0.62) open, `>= --half` (0.28) half, else closed; hysteresis 0.06 on the way down; minimum hold 2 frames.
6. Shift 1 frame early (`--lead 1`).

Output: `{"fps", "duration", "states", "frames": [0|1|2 ...], "env": [...]}`. The scene uses `frames`; `env` is for plotting or driving secondary motion (head bob amplitude = 2 % × env).

Test without a recording: `python3 scripts/mouth_envelope.py --demo $TMPDIR/demo.wav --out $TMPDIR/mouth.json` writes a 4 s synthetic voice (syllable bursts and a pause) and analyses it. Expected: pulses `--OOO---OOOO--` per syllable group and a closed run during the pause.

## Tuning table

| Problem | Parameter |
|---|---|
| too much open | `--full` up, `--range` down |
| barely opens | `--full` down (0.5), `--range` up (30) |
| chatter on noise | `--gate` up (−40), denoise stem |
| late | `--lead 2` |
| too snappy | `--hold 3`, `--release 0.1` |

## Semantic caption rules

1. One group per spoken phrase (between punctuation or ≥ 0.25 s pauses), 1.5–3.5 s on screen.
2. Lines of ≤ 3 words / ≤ 18 characters; break after commas and colons; keep article + noun, number + unit, first + last name together.
3. Max 3 lines; if a phrase needs more, split the phrase into two groups.
4. One keyword per group: the stressed word in the script (`**bold**`). Box it in the accent colour; never box two.
5. Words render muted until spoken, then ink with a 0.14 s ease-out and 3 px rise. The group card appears 0.05 s before the first word.
6. A group stays until the next group starts (no empty gaps under 0.6 s); after a long pause the caption clears.
7. Place captions away from the host's face and the stage's action point; check every group's box from `__scene.texts(t)` against the safe area.

## Building groups from `words.json`

```js
// words: [{w, s, e}] from voice/words.json; keywords: Set of lowercase words from the script
const groups = []; let cur = [];
words.forEach((wd, i) => {
  cur.push(i);
  const gap = words[i + 1] ? words[i + 1].s - wd.e : 9;
  if (/[.!?]$/.test(wd.w) || gap > 0.25) { groups.push(cur); cur = []; }
});
```

Then split each group into lines with the rules above and store `{t0, t1, lines, key}`. The template's `PHRASES` loop shows the line-splitting step.
