# 02 — Omni-Reference & Fidelity Grammar

## 1. Material budget
- Cap: 30 images · 10 videos (≤30 s total) · 10 audio (≤30 s total) · 50 materials max `[E1]`.
- Stable range in practice: **1–8 image subjects**, **1–5 video/audio subjects at 5–10 s** `[E2]`. The most-viewed public 2.5 films attached 3–9 references per generation.
- Attach only what is active in this generation; unused references leak into the frame (**Active-Ref Contamination Ban**).

## 2. Role sentence + fidelity grade
Every material gets one role sentence and one grade:

| Grade | Meaning | Example clause |
|---|---|---|
| `full-preserve` | Reproduce identity/design exactly | `@Image 1 is the courier. 100% matches the reference, including jacket and satchel.` |
| `partial-preserve` | Keep identity, allow state change | `@Image 2 is the courier; same face and build, but soaked from rain.` |
| `attribute-transfer` | Take one named attribute, not the subject | `@Image 3: transfer only the amber color grade to the new scene; do not copy its subjects.` |
| `loose-guide` | Mood or composition hint only | `@Image 4: loose guide for the alley's depth; do not copy details.` |

Beat lines name characters by **name + one visible marker** (`Ines, red scarf`), not by handle.

## 3. Scope contracts
- **Place-Ref Decoupling**: `@Image 1 — place reference only: room geometry, wall color, materials, light direction. Framing is set entirely by OPTICS and CAMERA; this is not the rendering target.`
- **Explicit Plate-Light Override**: if the plate contradicts the shot (lit windows in a dark scene), name it: `the plate shows lit windows; in this sequence every window is dark.`
- **Character**: inherit identity and current state; exclude the neutral backdrop and sheet pose.

## 4. First / last frames and keyframes
- First/last frames are `omni_reference` work: either the platform `start_image` / `end_image` roles or an in-prompt declaration (`@Image 1 is the first frame`). Which holds better is unmeasured; pick one and stay consistent.
- Keyframes 3+ always live in the prompt, one anchor per sentence — never merge two anchors into one sentence.
- First and last frame should share an aspect ratio; the output follows the first image.

## 5. Storyboard grids
A grid is an `omni_reference` image. Map panels to timestamps in the prompt (`Panel 1 → 0.0–3.0s`). If the board is monochrome and the film is not, add: `Do not render in pencil, ink, or monochrome — the board's drawing style is not the film's style.` Also exclude panel borders and labels.

## 6. Dual-Layer Voice Lock (`Voice-Design-First @Audio` + Role Sentence)
By default (non-blocking), run **`音色生成` (`seed-audio-1.5` with `force_instrumental=0` / `Voice Design`)** **FIRST** to generate one `5–10s` dry live-action sync-sound voiceprint per recurring speaking character (ban `"独白/咬字颗粒分明/语速平直"` broadcast triggers) and ear-audit via `read_file`—never substitute preset TTS voice cards (`inherit ONLY vocal timbre, pitch, and resonance; exclude sample words and neutral pace`; attach `≤2` active speakers per clip). If the user opts out or `@Audio` is unavailable, skip without blocking and reinforce/fall back with the text voice descriptor in the role sentence and verbatim in `AUDIO` for speaking characters.
