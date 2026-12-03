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

## 2. The 20-Point Silent Pre-Send Quality Gate (9-Paradigm Focus)

Verify every prompt against these 20 substance checks before outputting (regardless of whether you use 14-Block, Timed Multi-Shot, or Lean Prose—and run `scripts/lint_video_prompt.py` when shell is available):

1. **Regime Match**: Prompt density matches `Multi-Ref R2V` vs `Start-Frame I2V` vs `Pure T2V`.
2. **Reference Completeness & Operational States (No Ref-Count Rationing)**: Every `P0`/`P1` asset (including **open/packed vehicle/trunk states**, **true-scale small props**, **authentic UI reading AND micro-interaction operation states**, and **detachable-prop-free base character sheets**) is mapped with lean positive `inherit`/`exclude` bounds—never skimp on reference image count at the cost of consistency.
3. **Zero Numeric Ages & Filter Triggers**: No numeric ages in any language; hygiene dictionary applied.
4. **Zero Context Leakage**: No scene numbers, `"same as before"`, `"from last shot"`, or unshown characters.
5. **No Stale `@tags`**: 100% of `@tags` in prompt correspond to active attached references in THIS shot.
6. **Exact Subject Count**: Exact character count (`EXACT N CHARACTERS`) matches every entity mentioned.
7. **Pure-Space GEO Map**: Landmarks use camera-relative `frame-LEFT/RIGHT` + 180° axis side + light direction.
8. **First-Frame Occupancy**: Required subjects present at frame 1 (unless empty open requested).
9. **Landmark Proximity**: Zero `near/around/beside/somewhere`—all positions in meters or physical contact.
10. **Body vs Gaze Split**: Torso orientation and eye-line target both stated explicitly.
11. **Content-FOV Optics**: FOV (`8°–135°`) + distance + 3–4 observable optical phrases; no mixed content classes inside one take.
12. **Single Camera Move + End-State**: Maximum 1 primary camera move per cut with explicit `camera_start → path → camera_end`.
13. **Bottom-Up Sub-Shot Duration & Speech-Rate Compatibility (`Start → 1–2 Key Pivot States → End`)**: Each sub-shot satisfies `T_shot ≥ max(T_physical, T_speech + 0.5s) + 0.3s` (never forcing uniform speech speed—emotional slow pauses and urgent `5.5–6.8` ZH chars/s bursts are fine, while blocking impossible `>7.5` chars/s compression), sub-shots are contiguous and sum to the declared clip duration, `1–2` key intermediate pivot states are specified without micro-step clutter, and UI flash inserts get `1.5–2.2s`.
14. **Targeted Acting, Subtext Accuracy & Corneal Catchlights**: Zero raw emotion adjectives; **targeted tactile actions & addressed dialogue** (concrete listener/distance), **subtext-matched micro-expressions** (opportunistic smirk vs naive smile), **causal reaction beats** after physical touch, and **motivated realistic corneal catchlights (`写实眼神光`)**.
15. **Lighting & Subject-Environment Integration**: Single motivated light source, camera on shadow side, plus explicit **light wrap, shared shadow floor, and contact shadows** (no "Photoshopped" cutout look).
16. **Physical Common Sense, Held-Prop Permanence & Timeline Logic**: Weight, inertia, ground contact, accurate vehicle/footwell geometry, **explicit hand-freeing chains (`clamp → act → reclaim`)**, and **epistemic timeline hygiene** (UI/dialogue never spoils unhappened future events).
17. **Audio/Dialogue Isolation & Silence Windows**: Spoken lines & Voice Lock inside `AUDIO` only; silent characters locked; voiceover ends cleanly before silent comedy cuts; `No music. No subtitles.` stated.
18. **UI Params Stripped**: Aspect ratio, resolution, fps, seed omitted from prose unless model requires inline header tags.
19. **Positive-First Control**: No sprawling defensive negative dump (`严禁/绝不/never/no ...` bloat); concise positive choreography instead.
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
| `F-DEAD-EYES` | Glassy unblinking stare, robot/mannequin acting | **Prompt** | Remove `"sad/angry"`; add `Eye Life` (saccades, blink sequence, wet catchlights, eyes-lead-thought) + physical Business + Interrupted Action; start from *Moment Before* (in-medias-res), apply *Public Solitude* (oblivious to lens) or a *Leading Body Center*, calibrate motion to *Lens Scale* (still head + eyes/breath on CU; silhouette/spacing on Wide), or use *Split Tempo-Rhythm*. |
| `F-DIALOGUE-LEAK` | Model invents extra words, silent character moves lips, BGM intrudes | **Prompt** | Move all speech strictly into `AUDIO`; lock verbatim Voice; add `silent characters keep lips still; diegetic SFX only, no music, no subtitles`; for flat TTS-like speech, add `0.2–0.4s` *Vocal Impulse-Breath*, throwaway delivery, or vocal-physical friction inside `AUDIO`. |
| `F-FPS-DRIFT` | Choppy playback / duplicate frames (~12–18fps feel) | **Platform / Post** | Simplify concurrent motion density; anchor `smooth 24fps motion, no repeated frames`; or de-dup frames in post for B-roll only. |
| `F-NSFW-FP` | False-positive NSFW / safety block on clean drama/action | **Hygiene** | Purge numeric ages, swap `"dark/jolting/bare/tight"` via Section 1 dictionary; never re-roll blocked text unchanged. |
| `F-MIRROR-TEXT` | Broken mirror geography or garbled in-frame signs | **Shot Contract** | Shoot reflection in its own isolated shot then `HARD CUT`; bake text onto Keyframe via `NBP` or overlay in post. |
| `F-COMPOSITE-CUTOUT` | Subject looks "Photoshopped" or pasted onto the environment | **Prompt / Lighting** | Add explicit light wrap/rim bleed, shared shadow floor, physical contact shadows, and matched cold air/haze. |
| `F-PROP-SCALE` | Small `<20cm` prop (hangtag, badge, key) inflates 2–3× larger | **Asset** | Replace isolated macro prop sheet with a True-Scale-in-Context sheet beside human hand or garment seam (`Template I`). |
| `F-BILLBOARD-GAG` | Fake white-PPT phone screen or prop shoved unsubtly at lens | **Asset / Acting** | Build authentic dense everyday UI (`Template J`) and stage at natural chest-height reading/over-shoulder angles (`点到为止`). |
| `F-BAKED-PROP-DUP` | Removable/held prop (sunglasses, cup/flask, phone) clones into two copies | **Asset / Acting** | Surgically remove toggleable/handheld props from ALL lead & supporting base `@char_*` sheets; prefer zero-transfer single-hand hold (`Two-Hand Accounting`). |
| `F-MISSING-STATE-ANCHOR` | Open door/trunk/glovebox looks empty, generic, or hallucinated | **Asset** | Generate dedicated open-door threshold, open-glovebox cabin, loaded/packed trunk, and UI micro-interaction operation plates (`Template H / J2`). |
| `F-LOGIC-CONFLICT` | Exhaust exits grille, seat swap (driver vs passenger), clipping into closed glovebox/pocket, or VO tramples gag | **Shot Contract** | Align camera POV to interior ref's native L/R orientation (`3D Ref-POV Alignment`), verify open-container prerequisite before stowing, and end VO cleanly before silent cuts. |
| `F-PROP-VANISH` | Held object (cup, phone, bag) disappears when hands act | **Shot Contract** | Use `Two-Hand Accounting`: prefer zero-transfer single-hand hold (`flask stays in left hand while right hand acts`) or explicit pocket tuck before using both hands. |
| `F-MISSED-REACTION` | Physical pat, intervention, or addressed line receives zero feedback (dead-air tail) | **Acting / Audio** | Close the Dramatic Feedback Circuit (`给球—接球回弹闭环`): hold current business until the trigger lands (*Pinch → 0.2s lag → Ouch*, zero pre-acting), then add a `0.6–1.2s` on-screen reaction beat, an off-screen muffled reply / mechanical proxy (brake lights + double-honk), or active listening posture through the tail. |
| `F-TIMELINE-SPOILER` | In-frame chat or dialogue foreknows an unhappened event | **Story / Asset** | Rewrite UI/dialogue copy strictly within what characters know at this exact plot timestamp. |
| `F-UNTARGETED-ACT` | Aimless shouting, fake prop-patting, or overly naive smile | **Acting** | Swap result adjectives for *Playable Verbs* + physical resistance, use *Impulse+Suppression* (playing against the emotion) to cure mugging, and bind concrete addressee/distance + subtext-specific muscle cues (opportunistic smirk vs naive grin). |
| `F-MISSING-PIVOT` | Prop teleports/vanishes, fake app UI animation, anatomically wrong garment tag, or animal turns woodenly | **Shot Contract** | Run `Real-World Mechanics/UX Pre-Research + Two-Hand Dry-Run`, then insert **1–2 concrete key intermediate pivot states** between Start and End. |
| `F-DURATION-CRAM` | Chipmunk/rushed speech, warped hands, or body/prop clipping after adding sub-shots | **Shot Contract** | Recompute each sub-shot bottom-up (`T_physical` + ZH `~3.8 chars/s` + `0.3s` cut margin), then extend total clip duration or split into 2 clips. |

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
