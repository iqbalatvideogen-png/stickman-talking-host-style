# Worked example: host-led episode on compound growth (opening 60 s)

Hypothetical project. The script explains the shape of compound growth with round illustrative numbers that are computed, not cited ("a value that grows 10 % per step roughly doubles in about 7 steps" — check with arithmetic in `research/ledger.md`: 1.1^7 ≈ 1.95). No investment advice; the host says so in the outro.

## Host model (from `character-design-consistency`)

- Name: "Pip". Off-white head `#FFFDF7`, dark hair cap `#2A2320`, round glasses, ink `#1D1B19`.
- Expressions: neutral, curious (brow up, mouth half), wry (one brow, smile), alarmed (eyes wide, mouth open), proud (grin), thinking (look up-left).
- Gestures: point stage, open palm, shrug, finger-count.

## Script excerpt with host tags

```
[B01] {host: lean in} Compound growth is **sneaky**.
[B02] {host: point stage} At first, your snowball **barely** grows.
[B03] Then it starts **rolling** on its own.
[B04] {host: finger-count} Every turn picks up **more** than the last.
[B05] {host: point stage} That's the **curve**: slow, slow...
[B06] {host: alarmed} then suddenly **huge**.
```

## Commands

```
python3 scripts/mouth_envelope.py voice/voice.wav --fps 30 --out scenes/mouth.json
# 1830 frames @ 30 fps, closed/half/open % = [31.4, 27.9, 40.7]   (healthy split)
```

Paste `frames` into `const MOUTH = [...]` of `scenes/s01.html`; replace `PHRASES` with groups built from `voice/words.json`.

## Caption groups (first three)

| Group | Lines | Keyword |
|---|---|---|
| 0.30–2.20 | "Compound growth is" / "sneaky." | sneaky |
| 2.40–4.60 | "At first, your" / "snowball barely grows." | barely |
| 4.90–7.10 | "Then it starts" / "rolling on its own." | rolling |

## Shot list (storyboard/shots.json excerpt)

```json
[
 {"id": "A1", "beat": "B01-B02", "start": 0.0, "end": 4.6, "visual": "actor pushes a small snowball on flat ground",
  "camera": "static", "text_on_screen": "THE SNOWBALL", "sfx": "snow crunch per push", "style_skill": "stickman-talking-host-style"},
 {"id": "A2", "beat": "B03-B04", "start": 4.6, "end": 9.6, "visual": "ball rolls downhill, grows, actor runs after it",
  "camera": "static", "text_on_screen": "IT ROLLS", "sfx": "rumble rising", "style_skill": "stickman-talking-host-style"},
 {"id": "A3", "beat": "B05-B06", "start": 9.6, "end": 15.5, "visual": "giant ball, hand-drawn exponential curve",
  "camera": "static", "text_on_screen": "THE CURVE", "sfx": "pop on HUGE", "style_skill": "stickman-talking-host-style"}
]
```

## Review findings on the sample

- Pusher's hands floated off the ball: fixed by computing the hand target from the ball radius and placing the hip at the ball edge (IK reach).
- 9:16 hill top collided with the act title: hill top lowered by 40 px.
- The mouth track built from a music-mixed preview opened on drum hits: regenerated from the dry stem.
