# 05 — 20-Point QA Gate, Filter Hygiene, Error Diagnosis & Iteration Playbook

> **Core Principle**: Never blindly re-roll an unchanged prompt. Run preflight hygiene before generation, diagnose failed outputs to their exact responsible layer, change **one variable at a time**, and simplify the shot if it fails to lock within 10–15 iterations.

---

## 1. Content-Filter & Trigger-Word Hygiene Dictionary

Avoid provider-side false-positive rejections before generating:

| High-Risk / Trigger Token | Why It Fails | Safe Replacement |
|---|---|---|
| **Any numeric age** (`20yo`, `16-year-old`, `18岁`, `8 years old`) | Safety classifiers tighten dramatically or reject the moment age numbers appear | Observable build & maturity cues: `lean young-adult frame`, `weathered middle-aged features`, `silver-haired senior`, `small childlike silhouette` *(only if adult non-risk or strictly needed)* |
| `"dark"` (as standalone mood/skin/scene adjective) | Frequently trips safety/underexposure filters | `low key`, `deep shadow`, `dimly lit`, `unlit corner` |
| `"jolting"` / `"violent jerking"` | Triggers motion/violence classifiers unnecessarily | `rapid motion`, `sharp camera recoil`, `sudden kinetic impact` |
| Weapon / explosive / sensitive anatomical terms | Triggers NSFW/violence false positives | Neutral industrial/material descriptions (`compact matte-black metal device with numeric LED readout`, `bare shoulders` → `shoulders`, `tight-fitting` → `fitted`, `sultry` → `composed`) |
| `"tear off"` / `"undress"` / `"getting dressed"` | Vocabulary (not content) trips NSFW filters | Mannequin / detachable-component framing: `parts that unseat like an articulated mannequin piece`, `wardrobe change` |
| Brand names, celebrity names, third-party IP | Triggers IP blocklists | Describe visual design, era, material, and observable features only |

---

## 2. The 20-Point Silent Pre-Send Quality Gate

Verify every prompt against these 20 checks before outputting (and run `scripts/lint_video_prompt.py` when shell is available):

1. **Regime Match**: Prompt density matches `Multi-Ref R2V` vs `Start-Frame I2V` vs `Pure T2V`.
2. **Reference Dependency Evaluated**: Every `P0`/`P1` asset identified with `inherit` + `exclude` bounds and generation prompts provided for missing assets.
3. **Zero Numeric Ages & Filter Triggers**: No numeric ages in any language; hygiene dictionary applied.
4. **Zero Context Leakage**: No scene numbers, `"same as before"`, `"from last shot"`, or unshown characters.
5. **No Stale `@tags`**: 100% of `@tags` in prompt correspond to active attached references in THIS shot.
6. **Exact Subject Count**: `EXACT N CHARACTERS — NO DUPLICATES` matches every entity mentioned.
7. **Pure-Space GEO Map**: Landmarks use camera-relative `frame-LEFT/RIGHT` + 180° axis side + light direction.
8. **First-Frame Occupancy**: Required subjects present at frame 1 (unless empty open requested).
9. **Landmark Proximity**: Zero `near/around/beside/somewhere`—all positions in meters or physical contact.
10. **Body vs Gaze Split**: Torso orientation and eye-line target both stated explicitly.
11. **Content-FOV Optics**: FOV (`8°–135°`) + distance + 3–4 observable optical phrases; no mixed content classes inside one take.
12. **Single Camera Move + End-State**: Maximum 1 primary camera move with explicit `camera_start → path → camera_end`.
13. **Beat Budget**: `≤3` sentences per timecode beat; states written rather than long wind-up transitions.
14. **Acting Behavior + Eye Life**: Zero raw emotion adjectives (`sad/angry`); visible muscle/breath/business + saccades/blinks/catchlights present.
15. **Lighting Priority**: Single motivated light source, camera on shadow side, no exposure contradictions.
16. **Physics Causality**: Weight, inertia, ground contact, and environmental/impact feedback present.
17. **Audio/Dialogue Isolation**: Spoken lines & Voice Lock inside `AUDIO` only; silent characters locked; `No music. No subtitles.` stated.
18. **UI Params Stripped**: Aspect ratio, resolution, fps, seed omitted from prose unless model requires inline tags.
19. **Positive-First Control**: No bloated standalone negative dump (`>6` generic `no ...` clauses); local locks sit beside the rule they protect.
20. **Deliverable Completeness**: Includes user-friendly summary, ref table, missing ref prompts, copy-ready video prompt, and troubleshooting tips.

---

## 3. Error-Code Failure Diagnosis & 1-Variable Surgical Fix Matrix

When a user brings a failed generation or weak prompt (Mode C), diagnose the **responsible layer** first (`Asset → Shot Contract → Prompt Wording → Platform Adapter → Post`), then apply the **minimal fix**:

| Error Code | Symptom in Video / Draft | Root Cause Layer | Minimal Surgical Fix |
|---|---|---|---|
| `F-ID-DRIFT` | Face, hair, or build morphs mid-shot or between cuts | **Asset** | Build/attach Headless-Front 3-Panel Sheet; strip conflicting facial prose; verify catchlights & neutral base (no double full-pass edits). |
| `F-STATE-DRIFT` | Wet clothes turn dry, wounds vanish/swap sides, prop disappears | **Asset / Contract** | Split into separate state `@tag` (or attach BOTH `@before` + `@after` refs for mid-shot change); explicitly pin side (`right sleeve`). |
| `F-REF-SCOPE` | Location image hijacks frame 1 composition or tints character | **Prompt** | Add `DO NOT use as starting frame, exclude framing/angle/grade` to `@loc` line; use 3/4 location angle. |
| `F-COUNT` | Extra phantom people, duplicated characters, or cloned props | **Prompt** | Add `EXACT N CHARACTERS — NO DUPLICATES` + explicit prop count (`exactly ONE knife`); convert >3 extras into Crowd Variety `VARIETY reference`. |
| `F-SPATIAL-RESET` | Characters teleport, swap left/right, or camera jumps the 180° line | **Shot Contract** | Add pure-space `GEO SPATIAL LAYOUT`, `frame-LEFT/RIGHT` coords, 1s wide position lock, and corner-restricted blocking. |
| `F-ACTION-OVERLOAD` | Actions blur, skip, reverse order, or cut off before result | **Shot Contract** | Cut beats to `≤3` sentences; start mid-state (`already mid-swing`); split into two separate shots (`approach` vs `impact`). |
| `F-PHYSICS` | Floating bodies, weightless weapons, motionless cups/cloth, no hit recoil | **Prompt** | Add explicit weight, ground pressure, cloth delay, and kinetic damage/impact signals (`sparks + head snap`). |
| `F-CAMERA-CONFLICT` | Camera spasms, drifts, or stalls between competing instructions | **Prompt** | Delete conflicting moves (`static` + `orbit`); keep ONE physical move + `camera_start`/`camera_end`; replace `shake` with shoulder-mounted breath. |
| `F-LENS-DRIFT` | Telephoto widens mid-shot or wide turns into flat medium | **Prompt** | Replace `mm/f-stop` with FOV degrees (`18°`/`84°`) + 3–4 observable bokeh/rectilinear phrases + Anti-Drift lock; split mixed content classes. |
| `F-FLAT-LIGHT` | Overlit soap-opera look, washed-out night/silhouette | **Prompt** | Put camera on shadow side; add `exposed for bright background, face falls into deep shadow, no frontal key, no beauty fill`. |
| `F-DEAD-EYES` | Glassy unblinking stare, robot/mannequin acting | **Prompt** | Remove `"sad/angry"`; add `Eye Life` (saccades, blink sequence, wet catchlights, eyes-lead-thought) + physical Business + Interrupted Action. |
| `F-DIALOGUE-LEAK` | Model invents extra words, silent character moves lips, BGM intrudes | **Prompt** | Move all speech strictly into `AUDIO`; lock verbatim Voice; add `silent characters keep lips still; diegetic SFX only, no music, no subtitles`. |
| `F-FPS-DRIFT` | Choppy playback / duplicate frames (~12–18fps feel) | **Platform / Post** | Simplify concurrent motion density; anchor `smooth 24fps motion, no repeated frames`; or de-dup frames in post for B-roll only. |
| `F-NSFW-FP` | False-positive NSFW / safety block on clean drama/action | **Hygiene** | Purge numeric ages, swap `"dark/jolting/bare/tight"` via Section 1 dictionary; never re-roll blocked text unchanged. |
| `F-MIRROR-TEXT` | Broken mirror geography or garbled in-frame signs | **Shot Contract** | Shoot reflection in its own isolated shot then `HARD CUT`; bake text onto Keyframe via `NBP` or overlay in post. |

---

## 4. Iteration Stop-Rule Ladder & Post-Production Salvage

1. **1-Variable Surgical Log**: When iterating, change **only ONE line/variable per batch** so you know what fixed or broke the shot.
2. **Stop-Rule Ladder**:
   - *Same flaw 2 times in a row* → Stop re-rolling; diagnose root error code (`F-*`) and rewrite the responsible block.
   - *10–15 iterations without success* → **The shot design itself is overloaded, NOT the wording.** Split the shot in two, remove a simultaneous action, switch angle, or fix the underlying reference sheet.
   - *Same defect across 4 batches* → Four-Batch Ceiling: it is a prompt or source fault; more batches only burn credits.
3. **Post-Production & Salvage Discipline**:
   - **Frame-by-Frame Scrub**: Inspect every kept clip frame-by-frame (faces, fingers, prop geometry)—one bad frame breaks the cut.
   - **Head/Tail 0.5s Trim Margin**: Models drift most in the first and last 0.5s; design shot pacing slightly longer to trim edges cleanly.
   - **Failed-Take Salvage**: Before deleting a rejected 10s take, scrub for 1–3s of clean eye-reaction, hand insert, or atmospheric B-roll and bank it.
   - **Cleanup Before Color, Continuous Ambience for Glue**: Retouch minor finger/texture artifacts before color unification; lay continuous room ambience under cuts to stitch minor visual shifts seamlessly.
