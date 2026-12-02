# 03 — Multi-Shot, Extend & Edit Playbooks

## 1. Timed multi-shot (15–30 s) `[E2]`
The most-viewed public 2.5 films author 17–30 s sequences with 3–9 hard cuts in one generation.

**Skeleton (prose default):** `SCENE CONTEXT → ACTIVE REFERENCES → LOCATION MAP → FIRST FRAME / BLOCKING → FORMAT MODE → OPTICS → CAMERA → ACTION → PERFORMANCE → PHYSICS → LIGHTING → AUDIO → STYLE → POSITIVE LOCKS`.

Rules:
1. `FORMAT MODE` lists each cut with exact start/end seconds and states `Hard cuts land only at the stated points.`
2. `OPTICS` gives a **FOV per cut** (`12°` ECU, `29°` portrait, `47°` normal, `63°` wide-normal, `84°` wide); `47° [50mm]` pairing is allowed. Add `no drift mid-segment`.
3. `CAMERA` gives one move per cut with start and end framing; keep screen direction across cuts.
4. `ACTION` beats ≤3 sentences each; start mid-state; **CONTACT FIRST, THEN MOTION**.
5. Long single takes (20–30 s) use millisecond beats and a final `hard cut to black` if needed.
6. Describe eyelines as text vectors (`her gaze travels from her left hand to the doorway`).
7. **Dual-Palette Lock** when cross-cutting two worlds: `The two palettes never mix in one shot.`
8. **Split by JOB**: heavy physics and subtle performance are separate generations; stitch them.

## 2. `video_extension` (Extend) `[E1][E2]`
Use when more footage is needed before or after an existing clip.
- Set `extension_mode`: `forward` (after the source) or `backward` (before it). Aspect ratio follows the source.
- Attach the source as `@video1`. In `ACTIVE REFERENCES` write the **boundary contract**:
  `@video1: this sequence begins on the exact final frame of the clip — same pose, wardrobe, light, and framing continue with no jump.`
  (Backward: `this sequence ends on the exact first frame of the clip`.)
- Re-attach character and location references so identity survives long chains.
- Workflow seen in public work: cheap `480p` drafts → `720p`/`1080p` final of the approved prompt; 7 / 10 / 15 s extension lengths.
- Chain ceiling ≈ 60 s; past that, re-anchor from the original references.
- Review both sides of each seam; expect slight audio-volume change.

## 3. `video_edit` scoped order `[E1]`
Use only for a scoped change inside a master whose timeline must survive.
- Structure: `MASTER (@video1) → SCOPE → PRESERVE LIST → CHANGE`.
- Say whether the change applies to the **whole clip** or an explicit window (`from 4.0s to 7.0s`); an unscoped edit causes mid-clip reversion.
- Remember: duration and aspect ratio are ignored and billing follows the master.

## 4. `omni_reference` v2v plate transform `[E3]`
For "swap the subject, keep every other pixel":
1. Attach the plate as a video reference (≥4 s; freeze-frame pad shorter clips) and set `duration` equal to the source.
2. Write a performance-inheritance clause: `Inherit the plate's timing, camera, and body performance frame for frame; change only the subject's identity.`
3. v2v cannot invent an action the plate has no anchor for; fall back to image-to-video from a location still and plan a deliberate **empty-frame pause** as the stitch point.
4. **Four-batch rule**: the same defect across four batches is a prompt or source fault.
