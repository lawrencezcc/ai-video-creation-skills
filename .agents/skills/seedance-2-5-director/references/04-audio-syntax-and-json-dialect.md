# 04 — Audio Syntax & JSON Dialect

## 1. Default: prose `AUDIO` block `[E2]`
All six most-viewed public 2.5 films used English prose audio blocks. Structure:
```text
AUDIO
Diegetic sound: [ambient bed], [2–3 grounded sounds].
CUT 2 (3.5s–6.0s), [delivery note]:
NAME (delivery): "Exact quoted line."
Phonetic: "[syllable guide]" — [mispronunciation guard].
Diegetic sound only. No music. No subtitles. No on-screen text.
```
- Dialogue lives in `AUDIO`, never inside `ACTION`.
- Attach speaking characters' `@Audio` neutral voiceprints by default when available (non-blocking, `≤2` per clip, timbre-only scope); always reinforce or fall back with the verbatim text `Voice Lock` in `AUDIO`.
- Silent characters keep lips still; silent shots say `No dialogue.`
- **Phonetic Pronunciation Lock** for non-English lines and invented proper nouns.
- Budget words to seconds (~2.2–2.8 words/s).

## 2. Optional: Dreamina bracket syntax `[E1]`
| Bracket | Use |
|---|---|
| `( )` | music only |
| `< >` | sound effects |
| `{ }` | dialogue |
| `【 】` | subtitles |

Rules: non-Chinese dialogue needs a language line before the line; a music suppression **never goes inside `( )`** — `(no music)` reads as a music cue. Write `No music.` outside brackets. Lint with `--audio-syntax dreamina`.

## 3. Optional: JSON dialect `[E2]`
One public film (a vertical 9:16 promo set) used a strict JSON object. Use JSON when the user wants machine-parsed prompts or very rigid fields. Keys:
```json
{
  "scene_context": "",
  "output_settings": {"format": "", "duration_seconds": 0, "take": "", "camera": "", "speech": "", "graphics": ""},
  "active_references": {"@Ref": "role + fidelity"},
  "first_frame_and_blocking": "",
  "action": [{"time": "0.0-3.0", "beat": ""}],
  "dialogue": [{"speaker": "", "delivery": "", "line": ""}],
  "physics_and_light": "",
  "audio": "",
  "positive_constraints": []
}
```
Lint with `--format json`.

## 4. Which dialect?
| Situation | Pick |
|---|---|
| Default / most users / Higgsfield | Prose 14-block |
| Tight, simple shot after a complex setup | Compact narrative paragraphs |
| Programmatic pipeline or strict schema | JSON |
| User explicitly works in Dreamina brackets | Dreamina brackets |
