---
name: stickman-talking-host-style
description: "Produces explainers presented by a recurring stick-figure host who talks on screen: a simple, ownable character (bottom corner) with mouth states driven by the narration's amplitude envelope, blinks and pointing gestures on key words, while anonymous stick actors act out the idea on a stage, with semantic captions (up to three short lines per phrase, words flashing in as spoken, one boxed keyword). Ships a wav-to-mouth script (RMS envelope to per-frame closed/half/open JSON, tested on synthetic audio), a runnable deterministic Canvas2D scene in 16:9 and 9:16, caption rules and variations. Use when the user asks for a \"talking stickman\", \"animated host\", \"stick figure presenter\", \"avatar explainer\", \"lip sync a stick figure\", \"mascot narrator\", \"explainer with a character who talks\", or \"faceless channel with a recurring character\"."
---

# Stickman avatar host

Gives a faceless channel a face: one recurring stick-figure host who speaks the narration (mouth synced to the voice track), reacts, and points at a stage where nameless stick actors demonstrate the idea. Captions are semantic: short phrase lines that flash word by word with one keyword boxed in red, so the screen reads even with the sound off.

## When to use

- Channels that want a consistent on-screen persona without a camera.
- Finance, psychology, science and "why does X happen" topics where a host comments on a demonstration.
- Long-form with Shorts cut-downs; the host makes clips recognisable.

## When not to use

- No presenter wanted, calm diagram builds only: `stickman-minimal-style`.
- Visible-pen drawing is the point: `whiteboard-sketch-style`.
- Wordless physical comedy: `stickman-desktop-action-style` or `silent-slice-of-life-style`.
- Fast relatable sketch comedy for Shorts: `stickman-meme-shorts-style`.

## Inputs

| Input | Default |
|---|---|
| Topic, takeaway | required |
| Host design (name, 1–2 traits: hair cap, glasses, scarf, colour) | hair cap + round glasses, off-white head |
| Host position | bottom right (16:9), bottom right above caption-free zone (9:16) |
| Voice | own voice; else ElevenLabs via `voiceover-direction`, preset "Fast explainer" with persona tweak "friendly host" (150–160 WPM, `[curious]`, `[wry]`, `[excited]` at most once per minute) |
| Caption style | semantic lines, keyword box red |
| Variation | Warm paper |

Ask all of this once. If the user has no host design, propose two options as a still frame each (use `character-design-consistency` to lock a model sheet: proportions, colours, 6 expressions, 4 gestures).

## Workflow

1. **Gates**: topic → research direction → outline → script → voice sample → style + animated sample → first full scene → full production (record in `brief.md` `## Decisions`).
2. **Script with host moments.** In `retention-scriptwriting`, tag where the host reacts rather than narrates: `{host: shrug}`, `{host: point stage}`, `{host: lean in}`. One keyword per phrase in `**bold**` — it becomes the boxed caption word and the gesture time.
3. **Voice.** Record or generate; export `voice/voice.wav` (48 kHz) and align to `voice/words.json`.
4. **Mouth track.** `python3 scripts/mouth_envelope.py voice/voice.wav --fps 30 --out scenes/mouth.json`. Check the printed closed/half/open split: a healthy narration is roughly 25–40 % closed, 20–35 % half, 30–50 % open. If open dominates, raise `--full` (0.62 → 0.7) or lower `--range` (24 → 18).
5. **Caption groups.** Build from `words.json`: one group per phrase (1.5–3.5 s), lines of ≤ 3 words or ≤ 18 characters, break after commas and colons, never split a name or number from its unit, max 3 lines. Keyword = the bold word.
6. **Scene.** Copy `templates/scene.html`; replace `PHRASES` with groups from `words.json`; paste `frames` from `mouth.json` into `const MOUTH = [...]`; set host gestures at keyword times (`KEYTIMES`). Stage acts are functions of `t` per beat.
7. **Sample → approval → first scene → full production**; render, mix (`sound-design-mix`), assemble (`video-assembly-render`), review (`video-quality-review`).

## Style bible

**Palette (Warm paper)**

| Role | Hex |
|---|---|
| Paper | `#F3EEE3` |
| Ink | `#1D1B19` |
| Keyword box | `#D23C2C` with white text |
| Unspoken caption words | `#A39C90` |
| Host head fill | `#FFFDF7`; hair `#2A2320` |
| Stage ground / hill | `#E6DCC8` |

**Host.** Head radius 150 px at 1080p (16:9) — large enough for the mouth to read on a phone. Body cut off by the frame bottom (chest-up framing), hands at rest at chest height. Blink every 2.6–4.2 s (seeded), 0.12 s closed. Mouth states:

| State | Shape | Envelope |
|---|---|---|
| 0 closed | short line, slight smile | below `--half` |
| 1 half | small dark oval, 35 % of open height | between thresholds |
| 2 open | tall oval with tongue/teeth hint | above `--full` |

Hold each state ≥ 2 frames (the script enforces this) and shift the track 1 frame early (`--lead 1`): mouths that open slightly before the sound read as in sync.

**Gestures.** At each keyword onset the near arm rises to point at the stage in 0.2 s (`E.back`), holds 0.6 s, returns in 0.35 s. Head tilts 4° toward the stage. Never more than one gesture per 1.5 s. Use 2-bone IK for the arm (`ik2`), elbow down.

**Stage actors.** Anonymous stick figures (no hair, no glasses) so the host stays unique. Same ink and line width as the host. Their motions use poses from `references/stick-rig.md`; walks and runs use `gait()` (see `walk-cycle-character-motion`).

**Titles.** One act title per section, top left, heavy sans 84–96 px with a hand-drawn red underline drawn in 0.35 s. Max 4 words.

**Captions (semantic lines).** 800-weight sans, 54 px (16:9 top right, centred column; 9:16 left-aligned under the stage). Phrase card enters in 0.17 s; each word turns from muted to ink at its onset with a 3 px rise; the keyword gets the red box that pops 12 % and settles in 0.18 s. Max 3 lines; line height 1.4. Captions never overlap the host's face or the stage action.

**Camera.** Static. Cut between stage set-ups on section changes; the host stays in the same place across cuts (continuity anchor).

**SFX palette.** Soft pop on keyword box (−24 dB), cartoon whoosh on stage swaps, prop-specific Foley on the stage (snow crunch, thud), no SFX on the host's mouth. Music bed −9 dB under voice, ducks further (−4 dB) during the keyword phrase of each section.

## Variations

1. **Warm paper** (default).
2. **Dark studio**: background `#15161A`, ink `#F2EFE8`, host head `#F2EFE8` with ink `#15161A` features, keyword box `#FF5A4E`, muted `#6E6C68`.
3. **Colour accent host**: host gets a coloured hoodie triangle `#2F7BEF` and matching keyword box; stage stays monochrome.
4. **Notebook**: paper `#FBF8EF` with blue rules every 48 px, captions in a hand-lettered stroke font (the template's `letters()` at cap 42).
5. **Neon night**: background `#0E0B1F`, ink `#E9E6FF`, keyword box `#FF3EA5`, glow via a second stroke at 3× width and 0.18 alpha.

## The template

`templates/scene.html`: 15.5 s sample "Why compounding feels slow". Host bottom right with mouth states, blinks and keyword pointing; three stage acts (pushing a small snowball, the snowball rolling down a hill growing exponentially while a runner panics, a giant ball beside a hand-drawn exponential curve labelled SLOW / SLOW / HUGE!); semantic captions with word flash. `const MOUTH = null` derives a stand-in envelope from word timings; paste real frames from `mouth_envelope.py` to drive it from audio. Exports `__scene.words` and `__scene.captionGroups` for QA. See `references/stick-rig.md` and `references/mouth-and-captions.md`.

## Demo

`examples/demo/` holds a 41 s silent film with burned-in CC, "The Rule of 72": the host (right edge, clear of the centred CC box) presents six acts with their own staging: jars and an hourglass hook, an actor carrying the 72 block into `÷ RATE`, a 1.08^year curve walked by a tiny actor (2× at year 9, 4× at 18), a 4 % walker vs 12 % runner race to 2× flags, a dartboard for "an estimate", and the formula end card. With no voice there is no `words.json`, so the mouth is driven from the caption timing: the cue list is copied into the page, each cue's words are spread over its duration by length, and `mouthAt(t)` opens on each word onset (1-frame lead, 2-frame hold) and closes in the gaps; blinks are seeded. Rebuild: `python3 tools/make_demo.py stickman-talking-host-style`.

## Quality checklist

- [ ] Mouth open frames coincide with audible syllables (scrub 3 random seconds with sound); no 1-frame flicker.
- [ ] Mouth is closed during every pause longer than 0.25 s.
- [ ] Each caption group ≤ 3 lines, ≤ 18 characters per line, keyword boxed, nothing off-screen in either aspect.
- [ ] Host appears in the same position and design in every scene (compare with the model sheet).
- [ ] Gestures land on keyword onsets (± 2 frames).
- [ ] Stage actors never look like the host.
- [ ] Both aspects checked; no console errors; −14 LUFS mix.

## Common mistakes

- Using the mixed track (voice + music) for the envelope: the mouth moves to music. Always use the dry voice stem.
- Mouth states changing every frame: keep the 2-frame hold.
- Captions as full sentences in one line: break by meaning, not by width.
- Host gesturing on every sentence: it becomes noise; gesture on keywords only.
- Giving stage actors the host's traits, which confuses who is speaking.
- Silent or CC-only cut with the mouth still flapping on a timer: drive it from the caption cues (word onsets spread across each cue) exactly as the demo does, and keep it closed between cues.
- Host bust overlapping burned-in captions: at 16:9 keep the host at x ≥ 1680 so a centred 42-character caption box (≈ x 420-1500) never covers it.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Mouth always open | Lower `--range` (18) or raise `--full` (0.7); check the WAV is not heavily compressed/limited. |
| Mouth lags the voice | Increase `--lead` to 2; confirm the scene fps matches `--fps`. |
| Mouth flutters in pauses | Raise `--gate` toward −40 dBFS (room noise), or denoise the stem first. |
| `unsupported sample width` | Export 16-bit or 24-bit PCM WAV (not float, not MP3). |
| Captions crowd the host in 9:16 | Move captions under the stage (`L.cap.y` ≈ 1290) and keep the host below y 1400. |

## Works with

- `voiceover-direction` (voice and words.json), `character-design-consistency` (host model sheet), `retention-scriptwriting`, `storyboard-shot-planning`.
- `walk-cycle-character-motion` for stage actors that walk or run.
- `kinetic-typography-style` when a Short needs captions without the host.
- `deterministic-canvas-engine`, `sound-design-mix`, `video-assembly-render`, `video-quality-review`, `video-explainer`.
- Family: `stickman-minimal-style`, `whiteboard-sketch-style`, `stickman-meme-shorts-style`, `stickman-survival-thriller-style`, `stickman-desktop-action-style`.

Example: `examples/compounding-episode.md`.
