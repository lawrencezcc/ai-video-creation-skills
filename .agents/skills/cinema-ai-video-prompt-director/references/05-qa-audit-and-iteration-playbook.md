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

## 2.0 Mandatory Stage 2.5 Post-Generation & Existing-Asset 3-Dimension Visual QA Gate (`充分性 / 准确性 / 一致性`)

Before running Stage 4 video linting or wiring ANY reference image into a video prompt, inspect **every generated AND reused (`♻️`) reference image at 100% native resolution via `read_file` (ZERO exemption for reused assets; never from `3×3` / `4×4` contact-sheet thumbnails)** and verify:
- **Axis 1 (`F-ASSET-HEAD-ON-FRONT`, `F-ASSET-GEOM-SKEW`, `F-ASSET-CAM-VIEW-MISMATCH`, `F-ASSET-ORIENTATION-FLIP`)**: Every `Template A` character sheet MUST be `16:9` 3-panel with Panel 1 strictly collar-to-shoes headless (`0` heads/chins/floating hats; use `Layer 3D` PIL crop when Panel 2 & 3 are approved); plumb walls, true `90°` corners aligned to floor grids, zero hallucinated windows/doors on enclosed walls; Exterior (`外景`) plates must place the camera physically outside (never `Template E` cutaway holes on an Interior master); asymmetric mechanical parts must match 3D camera direction (`-Z` cabin plates show ONLY the steering wheel's matte-black rear hub shroud & stalks, never a 180°-reversed front airbag/logo).
- **Axis 2 (`F-ASSET-TOY-MINIATURE`, `F-ASSET-ANACHRONISM`, `F-ASSET-OVERT-CLUE`, `F-ASSET-TOOL-BLEED`, `F-ASSET-CLONE-PROP`, `F-ASSET-RELIEF-INVERT`)**: Reject white-studio/orthographic 1:18 diecast vehicle sheets, high-angle tilt-shift miniature look, sterile plastic props, floating studio mud, and hallucinated OEM badges (`G 455`/`V5`)—enforce real outdoor/diegetic grounding, eye-level `35–50mm` (`f/4–f/5.6`), tire weight compression, and tactile micro-wear; reject out-of-era/cross-cultural artifacts (`F-ASSET-ANACHRONISM`: European chairs, glass kerosene lamps, Victorian skeleton keys, modern `米`/`元`, simplified/traditional mix); covert marks (`暗记`) stay hairline-subtle (`~0.5–1.0mm` recessed material scratch—never giant `>2mm` carpentry notches and **never naming the carving tool** in the prompt so zero metal pins/needles appear), multi-prop sets have real functional differentiation, pressed clay seal molds show **sunken intaglio grooves** (not raised ridges), and candles sit on tables (never inside brush-washers).
- **Axis 3 (`F-ASSET-CROSS-CONFLICT`, `F-ASSET-STYLE-DRIFT`, `F-ASSET-COUNT-DRIFT`, `F-ASSET-STYLE-SPLIT`, `F-ASSET-TWIN-CAST`)**: Pairwise side-by-side comparison of sibling views AND **forensic clue-chain props** (`Exterior ↔ Interior ↔ Reverse ↔ Night ↔ Open-Cabinet`, `Room Table ↔ Dish Set ↔ Prop Macro`, `Mud Crumb ↔ Seal ↔ Clay Mold Before/After ↔ Forged Print ↔ Hand-Scale`, `Char Base ↔ Wardrobe`) shows 100% matching wall openings, window counts, candle counts, table joinery, **exact tabletop object counts**, **forensic substrate/pigment colors & silhouettes**, unified Project Global Style DNA & `35mm` film-still cinematography across all locations & in-situ props (`F-ASSET-STYLE-DRIFT`), and distinct non-cloned cast faces. Record per-asset falsifiable verdicts (no cluster rubber-stamping).
- **Axis 4 (`F-ASSET-BREAKDOWN-GAP`, `F-ASSET-EMPTY-PROP`, `F-ASSET-ERA-SELFNAME`, `F-ASSET-TYPO-DUP`, `F-ASSET-DOC-CONTRADICTION`)**: 100% bidirectional `@TAG ↔ Shot ID` coverage against the 7-column Script Breakdown; reject sparse "4-line billboard" paper/screen props (`>60%` empty whitespace) lacking real commercial headers/clauses/seals or full app UI chrome; character-by-character 100% proofreading of calligraphy/document props (zero duplicated/garbled glyphs like `臨臨安`), zero historical self-naming anachronisms (`南宋/西汉`), zero internal math contradictions, pure era-consistent script, and zero future-plot spoilers.
- **Axis 5 (`F-ASSET-PROP-VEH-SCALE`, `F-ASSET-ANATOMY-TINT`, `F-SCALE-UNANCHORED`)**: Props, animals, and vehicles preserve exact real-world proportions via visible-part ratios + surrounding empty space (`~28cm` Napa cabbage `<1/6` hood width; narrow Wuling ~25% narrower than G-Class), verified by quantitative pixel-ratio checks (`w_prop / w_parent` or `h_A / h_B`); route to Layer 3A metric-scaled PIL collage + single-pass harmonize if 2 prompt rolls fail. Never prompt literal `"purplish/bluish lips"` for fatigue/hypoxia (use pale skin, subtle under-eye shadows, and natural dry skin-toned lips).
| `F-SPATIAL-CABIN-MIRROR` | `-Z` backward-looking cabin shot puts LHD driver/wheel on screen-left or rear-right seat on screen-right | **Spatial (Stage 3.5)** | In `-Z` backward cabin shots, lock LHD driver & steering wheel on **screen-RIGHT** and rear-right seat on **screen-LEFT**, paired with `@int_*_rev`. |
| `F-SPATIAL-ROW-COLLAPSE` | Rear-row close-up collapses into front row without `Z1` seatback occlusion or `Z3` rear glass boundary | **Spatial (Stage 3.5)** | Explicitly script `Z1` blurred front headrest/seatback + `Z2` rear subject + `Z3` rear tailgate glass directly behind. |
| `F-SPATIAL-PLATE-CONFLICT` | Conflicting `+Z` and `-Z` terrain plates in one generation cause mountains/buildings to teleport across cuts | **Spatial (Stage 3.5)** | Purge opposite-facing `@loc` plate and bind ONLY matching `@loc_*_rev` plate. |

---

## 2.5 Mandatory Stage 3.5 Pre-Render X-Sheet Storyboard Chronology & Spatial-Geometry Zero-Ambiguity Gate

Before delivering or rendering ANY multi-shot prompt (`≥2` cuts or `≥10s`), perform a **7-Axis X-Sheet Chronology & Spatial-Geometry Zero-Ambiguity Audit** (inspired by Script Supervisor Continuity Breakdown, Animation Exposure Sheets / X-Sheets, and Film Editing Causality) and output a synchronized multi-track audit table:

`| 时间段 | 景别与机位 | 画面动作与物理状态 | 音频 / 台词 / 声效 | 时序因果与空间几何校验 |`

1. **Physical Causality & Precondition Chain (`F-CHRONO-CAUSALITY`)**: Effects strictly follow physical triggers (e.g., parked engine-OFF vehicle with zero exhaust → remote unlock → remove sunglasses → open door; container opens → item stowed → lid snaps shut; hand freed → act).
2. **Multi-Track X-Sheet A/V Alignment & L-Cut/J-Cut Filing (`F-CHRONO-AV-SYNC`)**: Every SFX/Foley timestamp inside `AUDIO` matches its visual trigger in `TIMELINE` and is filed inside its owning audio time window (never file a `04.5s` unlock chirp inside a `13.5–25.0s` block); L-Cut VO keeps on-screen lips closed for the full VO window and ends `0.5–2.0s` before silent comedy cuts.
3. **Action-Reaction & Neurological Lag Timing (`F-CHRONO-REACTION`)**: Enforce *Stimulus → ~0.2s lag → Eye-lead → Physical/Vocal Reaction* (no pre-acting, no dead-air non-reaction tails).
4. **Contiguous Gapless Timeline & Speech-Rate Budget (`F-CHRONO-GAP-OVERLAP`)**: Sub-shot windows `[t0–t1], [t1–t2], ..., [t_{k-1}–T]` must be contiguous with zero gaps/overlaps (`≤0.15s`) and sum to declared total duration `T`; dialogue timestamps stay inside their owning shot (except explicit L-Cut/J-Cut VO).
5. **100% Asset-Bible Node-ID / `@TAG` Fidelity (`F-REF-ID-MISMATCH`)**: Cross-verify EVERY `{{Node ...}}` / `@TAG` (character, vehicle, location, prop, UI `BEFORE → AFTER` pair, speaker `@Audio`) verbatim against the Asset Bible—zero swapped IDs or unanchored state jumps; UI stays inside bezels.
| `F-GEO-MISSING-AXIS` | Multi-shot prompt lacks `GEO`, `180°` axis lock, or screen-side coordinates (`frame-LEFT/RIGHT` / `x %`) | **Spatial (Stage 3.5)** | Add World-vs-Camera `GEO` block with `180°` axis side and explicit `frame-LEFT/RIGHT` / `x %` zones. |
| `F-SPATIAL-SIDE-CONFLICT` | Door/camera side contradicts boarding seat side, hand-to-portal conflation (`右手车门`), or landmark L/R inversion | **Spatial (Stage 3.5)** | Audit `@loc_*` plate ground truth; align exterior door side to seat side and separate handedness from vehicle side. |
| `F-SPATIAL-PORTAL-VAGUE` | Bare `探出车窗` / `拉开车门` without physical side, hinge/swing vector, or facing direction | **Spatial (Stage 3.5)** | Pin exact portal side (`五菱物理左侧主驾车窗`), hinge/swing vector, and screen-facing direction. |
| `F-SPATIAL-LANDMARK-DROP` | Exterior cut beyond Shot 1 omits background landmark depth layer and screen-side coords (causing backdrop loss or door mirroring) | **Spatial (Stage 3.5)** | Re-anchor foreground screen zone + background architectural/terrain landmark + carry-over closed portal state in every exterior cut. |
| `F-DIR-VECTOR-MISSING` | Projectile or overtaking motion (`颠落/砸在/强超`) lacks `Initial → Trajectory → Final` direction vector | **Spatial (Stage 3.5)** | Specify screen/parabolic trajectory (`从画面左上方五菱后斗向画面右下方抛物线颠落`). |
| `F-SCALE-UNANCHORED` | Co-frame vehicles, animals, or medium props lack relative-scale ratio anchor (`<1/6`, `窄约四分之一`) | **Spatial / Scale (Stage 2.5 & 3.5)** | Add visible-part relative ratio anchor and attach `@scale_hero_lineup` or `@kf_start`. |
6. **3D Sightline & Acoustic Perspective Alignment (`F-CHRONO-SPACE-AUDIO`)**: Camera height avoids opaque center-console/spare-tire occlusion; distant off-screen replies carry `6–8dB` attenuation, cab muffle, and outdoor decay.
7. **5-Layer Spatial-Geometry, 3-State Direction & Full-Scale Continuity (`F-GEO-MISSING-AXIS`, `F-SPATIAL-SIDE-CONFLICT`, `F-SPATIAL-PORTAL-VAGUE`, `F-SPATIAL-LANDMARK-DROP`, `F-DIR-VECTOR-MISSING`, `F-SCALE-UNANCHORED`, `F-SPATIAL-CABIN-MIRROR`, `F-SPATIAL-ROW-COLLAPSE`, `F-SPATIAL-PLATE-CONFLICT`)**: Verify `@loc_*` plate ground truth and match plate orientation (`+Z` vs `-Z`, never mixing opposite-facing terrain plates or relying on text to flip an opposite plate); lock World-vs-Camera dual coordinates (`frame-LEFT/RIGHT` / `x %`, Depth `Z`, `+Z/-Z` LHD cabin projection where `-Z` puts driver/wheel on screen-RIGHT); enforce `Z1/Z2/Z3` multi-row occlusion (`Z1` blurred front headrest + `Z2` rear subject + `Z3` rear glass); state `Initial → Motion/Trajectory → Final` 3-state direction chains; match exterior door/camera side to boarding seat side; anchor exact vehicle window/door/hinge side & closed adjacent portals; preserve background landmarks beyond Shot 1; apply L0–L3 escalation; and anchor cross-scale objects via visible-part relative ratios.

For Mode B multi-shot packages and prompt audits, also include a **Section-by-Section Skill-Rule Traceability Table** (`| 提示词区块 | 对应 Skill 文件与具体规则 | 本镜落地说明 |`).

---

## 2. The 20-Point Silent Pre-Send Quality Gate (9-Paradigm Focus)

Verify every prompt against these 20 substance checks before outputting (regardless of whether you use 14-Block, Timed Multi-Shot, or Lean Prose—and run `scripts/lint_video_prompt.py` when shell is available):

1. **Regime Match**: Prompt density matches `Multi-Ref R2V` vs `Start-Frame I2V` vs `Pure T2V`.
2. **Reference Completeness & Operational States (No Ref-Count Rationing)**: Every `P0`/`P1` asset (including **open/packed vehicle/trunk states**, **true-scale small props**, **authentic UI reading AND micro-interaction operation states**, and **detachable-prop-free base character sheets**) is mapped with lean positive `inherit`/`exclude` bounds—never skimp on reference image count at the cost of consistency.
3. **Zero Numeric Ages & Filter Triggers**: No numeric ages in any language; hygiene dictionary applied.
4. **Zero Context Leakage**: No scene numbers, `"same as before"`, `"from last shot"`, or unshown characters.
5. **No Stale `@tags`**: 100% of `@tags` in prompt correspond to active attached references in THIS shot.
6. **Exact Subject Count**: Exact character count (`EXACT N CHARACTERS`) matches every entity mentioned.
7. **4-Layer Dual-Coordinate GEO & Per-Cut Spatial Anchor**: Verified-against-plate `GEO` locks World-vs-Camera `frame-LEFT/RIGHT` / `x %` + oncoming L/R flip + `180°` axis + light direction; every exterior cut beyond Shot 1 preserves background landmarks and exact door/window/hinge/seat sides.
8. **First-Frame Occupancy**: Required subjects present at frame 1 (unless empty open requested).
9. **Landmark Proximity**: Zero `near/around/beside/somewhere`—all positions in meters or physical contact.
10. **Body vs Gaze Split**: Torso orientation and eye-line target both stated explicitly.
11. **Content-FOV Optics**: FOV (`8°–135°`) + distance + 3–4 observable optical phrases; no mixed content classes inside one take.
12. **Single Camera Move + End-State**: Maximum 1 primary camera move per cut with explicit `camera_start → path → camera_end`.
13. **Bottom-Up Sub-Shot Duration & Speech-Rate Compatibility (`Start → 1–2 Key Pivot States → End`)**: Each sub-shot satisfies `T_shot ≥ max(T_physical, T_speech + 0.5s) + 0.3s` (never forcing uniform speech speed—emotional slow pauses and urgent `5.5–6.8` ZH chars/s bursts are fine, while blocking impossible `>7.5` chars/s compression), sub-shots are contiguous and sum to the declared clip duration, `1–2` key intermediate pivot states are specified without micro-step clutter, and UI flash inserts get `1.5–2.2s`.
14. **Targeted Acting, Reciprocal Presence, Subtext & Corneal Catchlights**: Zero raw emotion adjectives; **targeted tactile actions & addressed dialogue** (concrete listener/distance), **reciprocal speaker-listener orientation + live mid-line listener micro-reactions** (lip-closure anti-leak ≠ frozen statue), **subtext-matched micro-expressions** (opportunistic smirk vs naive smile), **causal reaction beats** after physical touch, and **subtle off-center corneal reflection stated once globally (zero bright/centered-pupil/per-shot catchlight stacking)**.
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
| `F-DEAD-EYES` | Glassy unblinking stare, robot/mannequin acting | **Prompt** | Remove `"sad/angry"`; add `Eye Life` (saccades, blink sequence, subtle off-center natural eye reflection, eyes-lead-thought) + physical Business + Interrupted Action; start from *Moment Before* (in-medias-res), apply *Public Solitude* (oblivious to lens) or a *Leading Body Center*, calibrate motion to *Lens Scale* (still head + eyes/breath on CU; silhouette/spacing on Wide), or use *Split Tempo-Rhythm*. |
| `F-SCIFI-EYES` | Oversized glowing white/silver dots centered in pupils (sci-fi/android eye look) | **Prompt / Lighting** | Delete per-shot catchlight repeats, bilingual duplicates (`眼神光（corneal catchlights）`), and `bright/crisp/清亮/明亮` cues; replace wide-eyed triggers (`双眸骤睁/瞪大双眼`) with restrained eyelid tension; state subtle off-center corneal reflection ONCE globally and allow faint/near-matte eyes in overcast or backlit shots. |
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
| `F-MISSED-REACTION` | Physical pat, intervention, or addressed line receives zero feedback (dead-air tail), speaker ignores listener's direction, or on-screen listener freezes motionless during partner's line | **Acting / Audio** | Enforce the **Mandatory Reciprocal Dialogue Baseline** (mutual eye/head/torso orientation + 1–2 mid-line silent listener shifts; never let `lips closed` freeze posture) and close the Dramatic Feedback Circuit (`给球—接球回弹闭环`): hold current business until the trigger lands (*Pinch → 0.2s lag → Ouch*, zero pre-acting), then add a `0.6–1.2s` on-screen reaction beat, an off-screen muffled reply / mechanical proxy (brake lights + double-honk), or active listening posture through the tail. |
| `F-TIMELINE-SPOILER` | In-frame chat or dialogue foreknows an unhappened event | **Story / Asset** | Rewrite UI/dialogue copy strictly within what characters know at this exact plot timestamp. |
| `F-UNTARGETED-ACT` | Aimless shouting, fake prop-patting, or overly naive smile | **Acting** | Swap result adjectives for *Playable Verbs* + physical resistance, use *Impulse+Suppression* (playing against the emotion) to cure mugging, and bind concrete addressee/distance + subtext-specific muscle cues (opportunistic smirk vs naive grin). |
| `F-MISSING-PIVOT` | Prop teleports/vanishes, fake app UI animation, anatomically wrong garment tag, or animal turns woodenly | **Shot Contract** | Run `Real-World Mechanics/UX Pre-Research + Two-Hand Dry-Run`, then insert **1–2 concrete key intermediate pivot states** between Start and End. |
| `F-DURATION-CRAM` | Chipmunk/rushed speech, warped hands, or body/prop clipping after adding sub-shots | **Shot Contract** | Recompute each sub-shot bottom-up (`T_physical` + ZH `~3.8 chars/s` + `0.3s` cut margin), then extend total clip duration or split into 2 clips. |

| `F-ASSET-GEOM-SKEW` | Reference room wall tilts diagonally, or enclosed wall hallucinates a window/door | **Asset (Stage 2.5)** | Regenerate chained to parent `@loc` plate (`@image1`) locking strict `90°` corners aligned to floor tiles and zero extra openings. |
| `F-ASSET-OVERT-CLUE` | Secret mark (`暗记`) looks like a giant `2cm` woodworking mortise notch instead of a covert scratch | **Asset (Stage 2.5)** | Specify `~0.6mm` hairline recessed scratch in the substrate edge (zero square cutouts) and inspect at 100% zoom. |
| `F-ASSET-TOOL-BLEED` | Covert-mark edit draws a literal metal pin/needle/knife into the substrate because prompt named the tool | **Asset (Stage 2.5)** | NEVER name the carving tool (`hairpin`/`needle`/`knife`/`nail`) inside the mark-edit prompt; describe ONLY the matte material groove itself. |
| `F-ASSET-CAM-VIEW-MISMATCH` | Exterior (`外景`) plate generated via `Template E` on an Interior master keeps camera indoors with cutaway holes | **Asset (Stage 2.5)** | Anchor camera physically outside via `Template B` or dual-ref (`@image1 = exterior courtyard/facade` + `@image2 = interior master`). |
| `F-ASSET-STYLE-SPLIT` | Daytime overcast location plate looks like a bright tourist snapshot or bare museum hall compared to night film-still plates | **Asset (Stage 2.5)** | Enforce `Template B` `35mm` film-still lens, motivated directional light, atmospheric haze, and 60/30/10 cinema grade. |
| `F-ASSET-TWIN-CAST` | Two same-gender cast sheets share an identical default face prior | **Asset (Stage 2.5)** | Compare same-gender cast sheets side-by-side; regenerate with explicit craniofacial & complexion differentiation. |
| `F-ASSET-COUNT-DRIFT` | Master room, tabletop scale, and macro plates disagree on dish/bowl/cup/teapot counts | **Asset (Stage 2.5)** | Run explicit per-cluster object-inventory count diff and lock exact counts in prompt (`ZERO teapot`, etc.). |
| `F-ASSET-TYPO-DUP` | Calligraphy/document prop contains duplicated or garbled characters (`臨臨安`, `陸陸拾畝`) | **Asset (Stage 2.5)** | Proofread every calligraphy character at 100% zoom and run surgical typography edit if any glyph is duplicated. |
| `F-ASSET-RELIEF-INVERT` | Pressed clay seal mold shows raised ridges instead of sunken intaglio channels | **Asset (Stage 2.5)** | Regenerate chained to seal ref locking `deeply SUNKEN, INCISED grooves pressed INTO the cavity floor (never raised ridges)`. |
| `F-ASSET-HEAD-ON-FRONT` | `Template A` character sheet has a head, chin, or floating hat on Panel 1, or is a legacy single-panel portrait | **Asset (Stage 2.5)** | Upgrade single-panel portraits to `16:9` 3-panel; apply `Layer 3D` deterministic PIL Panel-1 neck-down crop when Panel 2 & 3 are approved. |
| `F-ASSET-ANACHRONISM` | Reference plate/prop injects out-of-era or cross-cultural objects (Western chair, kerosene lamp, Victorian key), modern `米`/`元`, or mixed script | **Asset (Stage 2.5)** | Prepend the **Period Anachronism Ban-List** inside Global Style DNA Prefix and regenerate chained to `@style_anchor_*`. |
| `F-ASSET-STYLE-DRIFT` | Locations/props drift in look-dev across batches (game-engine sky glare/beams, sterile concrete, `#888` studio props mixed with cinema stills) | **Asset (Stage 2.5)** | Prepend the **Global Style & Period DNA Prefix** verbatim and chain `@style_anchor_day`/`@style_anchor_night` via `@image1`/`@image2`. |
| `F-ASSET-CROSS-CONFLICT` | Exterior vs Interior, Night vs Day, Table vs Prop Close-up, or clue-chain siblings disagree on windows, candles, table legs, or forensic material/pigment colors & silhouettes | **Asset (Stage 2.5)** | Enforce **Parent-Plate & Clue Material/Color DAG Chaining** (`@image1`/`@image2` = approved upstream view/clue) and compare sibling pairs side-by-side at 100% zoom. |
| `F-ASSET-ERA-SELFNAME` | Period document/book self-labels `"南宋/西汉/公元前"` or mixes contradicting math columns | **Asset (Stage 2.5)** | Replace with contemporary dynasty/prefecture era name (`紹興府印置` / `淳熙三年`) and audit column math before wiring. |
| `F-ASSET-VOICE-TEMPLATE` | Voiceprint sounds artificial, robotic, off-age, or like an AI announcer | **Asset (Stage 2.5)** | Run **`音色生成 -> 文本生成音色` (`seed-audio-1.5` `text2voice`)** FIRST using the 5-dimension pure positive acoustic formula (`age band + register/larynx placement + breath/micro-grain + close-mic conversational feel + pace`). Ban quoted dialogue, `[...]` brackets, post-FX words (`混响/采样`), and negative triggers (`不要播音腔`), and ear-audit via `read_file`. |
| `F-PATCH-BLOAT` | Prompt swells past `>2200` ZH chars / `>6200` total chars from stacked patches; texture turns flat/muddy | **Prompt** | Refactor from scratch deleting obsolete constraints/padding shots; keep 15–25s prompts lean (`~900–1800` ZH chars). |
| `F-VO-LIP-PULL` | Long `>4s` off-screen VO causes static front-facing character's lips to twitch/half-open | **Shot Contract** | Use 2/3 back-profile, side silhouette, or active business during long VO; never hold a static front-facing face for `>4s` of VO. |
| `F-CAMERA-OCCLUSION` | Interior camera asks to see across opaque center console/spare tire, causing leg/body clipping | **Shot Contract** | Verify real 3D camera sightlines first; drop impossible X-ray cutaways instead of forcing legs across consoles. |
| `F-UI-OVERFLOW` | Invented floating banner/popup overflows phone bezel over a full-screen UI ref | **Asset / Prompt** | Never overlay unanchored floating UI onto a full-screen UI ref; keep only the authentic screen ref or bake the composite in a dedicated still ref. |
| `F-AUDIO-NEARFIELD-VO` | Off-screen distant cab/room reply sounds like dry near-field studio VO at foreground loudness | **Audio** | Specify explicit spatial attenuation: `6–8dB` lower than foreground speech, high-frequency cab/window muffle, and outdoor distance decay. |
| `F-ASSET-PROP-VEH-SCALE` | Prop resting on vehicle/furniture inflates to absurd scale (e.g., giant cabbage on car hood) | **Asset (Stage 2.5)** | Regenerate chained to parent vehicle/furniture plate locking exact real-world cm proportions (`~28cm`, `<1/6` hood width). |
| `F-ASSET-ANATOMY-TINT` | Literal `"purplish/bluish lips"` turns character into zombie/lipstick look | **Asset (Stage 2.5)** | Replace color-tint words with natural dry skin-toned lips + subtle under-eye shadows and tired posture. |
| `F-CHRONO-CAUSALITY` | Visual/physical effect precedes its trigger (e.g., exhaust before ignition, stowing before opening) | **Chronology (Stage 3.5)** | Enforce strict precondition → trigger → effect order across screenplay and prompt timeline. |
| `F-CHRONO-AV-SYNC` | SFX/Foley timestamp in `AUDIO` falls outside its owning audio block or conflicts with visual timing | **Chronology (Stage 3.5)** | File every Foley timestamp inside its exact temporal audio window and align 1:1 with visual beat. |
| `F-CHRONO-GAP-OVERLAP` | Sub-shot windows have gaps, overlaps, or fail to sum to declared clip duration | **Chronology (Stage 3.5)** | Make sub-shot intervals strictly contiguous `[t0–t1], [t1–t2], ...` summing to `T`. |
| `F-REF-ID-MISMATCH` | Prompt `{{Node ...}}` / `@TAG` swapped or mismatched against Asset Bible | **Chronology (Stage 3.5)** | Cross-verify every Node ID & `@TAG` verbatim against the project Asset Bible before linting/rendering. |
| `F-SPATIAL-OVERLOAD` | Repeated `x %`, `Z1/Z2/Z3`, or L/R tags across multiple blocks starve action, velocity, and acting tokens | **Prompt** | State global `GEO` once and let orientation-matched refs carry geometry; cut repeated spatial tags from timeline/physics/locks so `≥70%` of tokens direct motion & acting. |
| `F-STATIC-TREADMILL` | Mid-climax side-by-side `@kf_start` freezes overtaking/chasing vehicles in place like a treadmill | **Asset / Shot Contract** | Replace mid-pass standoff `@kf_start` with a **kinetic onset** keyframe (`1.5–2` lengths behind) and script clear speed differential & pass-through exit. |
| `F-CAST-GHOST` | Scripted car/room occupants vanish on cut because an empty-seat interior ref was attached | **Asset / Shot Contract** | Lock a permanent Seating/Occupancy Matrix; ensure all scripted occupants appear in frame (or use tight OTS framing that doesn't expose empty seats). |
| `F-STATE-SNAPBACK` | Post-crash vehicle tilt (`~20°`) or mud-streaked glass snaps back to `0°` level spotless interior on next cut | **Asset / Contract** | Attach a tilted/muddy post-impact interior anchor (`@kf_*_tilted`) and script canted horizon, braced belts, and external ditch bank through the window. |
| `F-ASSET-BREAKDOWN-GAP` | In-scope shot mentions a prop, vehicle open/loaded state, or UI interaction missing from the Asset Bible | **Breakdown / Asset (Stage 2.5)** | Run the 7-column Script Breakdown (`Shot ID ↔ @TAG`), generate every missing in-scope asset (including `BEFORE → ACTION → AFTER` UI states), and explicitly queue deferred future scenes. |
| `F-ASSET-EMPTY-PROP` | Document or UI prop is a sparse "4-line billboard" (`>60%` blank white page) lacking real-world density | **Asset (Stage 2.5)** | Regenerate in-hand / in-context with full commercial header, multi-clause legal table/seal, or authentic app status bar + dense bubbles + native modal. |
| `F-ASSET-TOY-MINIATURE` | Vehicle or prop reference looks like a 1:18 diecast toy or dollhouse miniature (blank white/grey studio cyclorama, orthographic projection, high tilt-shift macro blur, sterile plastic, floating mud, fake `G 455`/`V5` badges) | **Asset (Stage 2.5)** | Reshoot in-situ via `Template C / H / I` on real story-matched ground/surfaces at human eye-level `35mm–50mm` (`f/4–f/5.6`), with sky reflections, tire weight compression, tactile micro-wear, and authentic OEM badges/plates. |
| `F-ASSET-ORIENTATION-FLIP` | Asymmetric 3D mechanical part is reversed 180° (e.g., `-Z` backward-looking cabin plate shows steering wheel front airbag & logo facing the windshield) | **Asset (Stage 2.5)** | Lock rear plastic hub shroud, stalks/paddle backs, and outer rim facing camera while front airbag pad & OEM emblem face AWAY toward the driver seat backrest (`Template H` note). |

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

---

## 5. Fresh Full-Scope Video Audit Protocol (全新全量盲审协议)

Never perform an incremental "old-bug-only" check. On every rendered video take, extract a 1fps contact sheet, hero stills for **every sub-shot**, **1:1 zoomed crops** of faces/phones/small props, and the full `.mp3` audio track, then inspect all 8 dimensions fresh with strict skepticism:

1. **画质锐度与电影质感**：对比前版检查是否因提示词膨胀或景别拉远而变平、变糙、变糊。
2. **方向性光影塑形**：检查是否退化成无反差数码平光；确认主光方向、轮廓光与阴影立体感。
3. **表演真实感与克制微表情**：检查是否有呆站、浮夸瞪眼/咧嘴假笑、或调度过载导致的机械连招/错位仰头。
4. **口型匹配与声像空间距离**：检查长段 VO 是否拉扯正脸嘴唇；检查远处车内/门外回应是否真实带有距离衰减与闷声，而非近场干声。
5. **UI 真实性与边界**：检查手机界面是否贴合屏幕边框（无漂出边框）、无新旧需求缝合冲突、删除后画布干净。
6. **3D 物理几何、跨镜空间拓扑三检与穿模**：放大检查手/腿/座椅/中控台/车门/玻璃倒影，并**强制将同场景全部切镜并排拼图做跨镜空间拓扑三检**：① 所有外景切镜山体/建筑/道路边线左右是否一致（严禁山体跨镜瞬移）；② 车内方向盘/主驾左右是否严格符合 `+Z`（在左）/ `-Z`（在右）左舵物理；③ 后排特写是否具备 `Z1` 前景前排椅背虚化遮挡与 `Z3` 后挡玻璃边界（绝无多余排次）。
7. **叙事节奏与连续性**：检查是否存在为修旧 Bug 硬塞的无意义废镜，以及镜头间动作/道具/情绪的连贯度。
8. **电影常识、物理完成度与全员在场终审（反“只勾 Gate”盲区）**：跳出技术检查清单，用普通观众与导演常识终审：① 运动事件是否真正发生（如超车是否真实从后方加速超过并甩开，而非并排“跑步机”）；② 物理触发是否有肉眼可见的地形依据（如陷坑前路面上必须有清晰深沟/暗渠，而非平地无故歪车）；③ 全车/全场应到人员是否全部在场（绝不因用了空座底图而凭空“蒸发”乘客）；④ 撞击/倾斜后的车体倾角、泥污与车外环境是否延续到下一镜内景（绝不切回 `0°` 水平洁净棚拍感）。
