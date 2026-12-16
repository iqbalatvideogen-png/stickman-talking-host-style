# Stickman Avatar Host

> A recurring illustrated host with mouth-sync, bold semantic captions and metaphor props.

Part of the **[AI Video Production Skills](https://github.com/iqbalatvideogen-png/AI-Video-Production-Skills)** library (Stickman and character styles). Version 1.2.0.

Produces explainers presented by a recurring stick-figure host who talks on screen: a simple, ownable character (bottom corner) with mouth states driven by the narration's amplitude envelope, blinks and pointing gestures on key words, while anonymous stick actors act out the idea on a stage, with semantic captions (up to three short lines per phrase, words flashing in as spoken, one boxed keyword). Ships a wav-to-mouth script (RMS envelope to per-frame closed/half/open JSON, tested on synthetic audio), a runnable deterministic Canvas2D scene in 16:9 and 9:16, caption rules and variations. Use when the user asks for a "talking stickman", "animated host", "stick figure presenter", "avatar explainer", "lip sync a stick figure", "mascot narrator", "explainer with a character who talks", or "faceless channel with a recurring character".

## Install

Claude Code (personal skills folder):

```bash
git clone https://github.com/iqbalatvideogen-png/stickman-talking-host-style.git ~/.claude/skills/stickman-talking-host-style
```

Project-only install: clone into `<your-project>/.claude/skills/stickman-talking-host-style` instead.

Claude.ai / Claude Desktop: download this repo as a ZIP and upload it under Settings → Capabilities → Skills.

Check: start Claude Code and ask *"What skills do you have for video?"*. `stickman-talking-host-style` should be listed.

## Use

Just describe what you want; Claude loads the skill when the request matches. You can also name it:

```text
Use the stickman-talking-host-style skill to ...
```

For the full idea-to-video pipeline, also install `video-explainer`, which routes between all skills in the library.

## What's inside

```text
SKILL.md
VERSION
examples/
  compounding-episode.md
references/
  mouth-and-captions.md
  stick-rig.md
scripts/
  mouth_envelope.py
templates/
  scene.html
```

## Requirements

See the *Inputs* and *Workflow* sections of [SKILL.md](SKILL.md). Typical tools: Python 3.10+, Node 18+, FFmpeg, Playwright (Chromium) for code-rendered styles. Narration uses your own recorded voice or ElevenLabs (API key in the `ELEVENLABS_API_KEY` environment variable, never in chat).

## Credits

Original skill. Technique research drew on the MIT-licensed [DoorlessAI explainer-video](https://github.com/doorlessai/explainer-video) and [stickman-video-director](https://github.com/doorlessai/stickman-video-director) projects; no code or text was copied from them.

## License

MIT. See [LICENSE](LICENSE).
