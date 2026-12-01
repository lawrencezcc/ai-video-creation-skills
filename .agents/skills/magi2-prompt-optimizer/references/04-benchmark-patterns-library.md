# 04 — MAGI-2 Benchmark Patterns Library (T1 / T2 / T3)

Match the user's scenario to the nearest validated pattern below and preserve its authority badge when explaining optimizations.

---

## 1. `[T1·官方]` Official Benchmark Patterns

- **`T1-A`｜Realistic Dialogue + Spatial Coordinate Anti-Mirror (10s North Sea Black Sand)**:
  `SCENE CONTEXT` → `CAMERA AND LENS (focal feel, unstabilized handheld breathing)` → `CHARACTER` → `LOCATION MAP` → `FIRST FRAME AND SPATIAL BLOCKING (exact x 35%-55% bounds + eyeline offset right of lens, never look into camera)` → `ACTION TIMING (0–3.6s / 3.6–7.2s / 7.2–10s)` → `VOICE AND DELIVERY (anti-theatrical natural pauses)` → `PHYSICS` → `LIGHTING` → `AUDIO` → `POSITIVE LOCKS`.
- **`T1-B`｜Pure-Foley Macro Commercial (6s Whisky Ice Crack)**:
  Tripod-locked macro framing + 4 tactile contact beats (three ice taps → drop into glass → pour → stir) + `AUDIO: foley only, loudest first ... No speech, no music`.
- **`T1-C`｜Pure-Ambience Establishing Shot (10s Desert Motel Pool)**:
  Zero people; bind micro-events (neon flicker at `6.0s`, distant headlights at `8.0s`) to distant environmental audio + `No speech, no music, no foley close to the camera`.
- **`T1-D`｜Multi-Image Product Swap + 100 BPM Cuts (10s SOLARIO Perfume 5-Shot)**:
  3 product angle refs lock bottle only + `LABEL LOCK` locks typography + exact hex backdrop (`#0B1630 → #2C4470`) + 5 cuts locked to 100 BPM drum hits + shot 4 explicitly scopes `cap off for this shot only`.
- **`T1-E`｜24s 3-Shot Axis-Locked Dialogue (2 A.M. Diner)**:
  `FORMAT` locks exact hard cuts (`8.3s / 16.3s`) + `CHARACTERS` locks screen sides (clerk always left `x 25–38%`, customer always right `x 58–70%`) + colloquial speech fillers (`uh / mm / like`) + 4-layer numbered audio mix (continuous 92 BPM radio across cuts without restarting).
- **`T1-F`｜30s Single-Take Hidden-Wipe Four Seasons (3:4 Tram) + Voiceover**:
  Interior & passenger never cut; every `7.5s` a passing tree trunk / bridge pier / wall corner wipes across foreground to transition Spring → Summer → Autumn → Winter lighting; explicit voiceover lock `her lips do not move`.
- **`T1-G`｜Multi-Shot Dynamic Front/Back Light Logic (15s Skateboard 6-Shot)**:
  Dedicated `LIGHT LOGIC` block: frontal angles catch low warm golden sunlight directly on face; rear angles toward skyline render crisp rim-lit silhouette and lens flare so reverse cuts remain physically consistent.

---

## 2. `[T2·热门原词]` Community & LibTV Production Patterns

- **`T2-A`｜30s High-Density 24-Beat One-Take (Calico Sous-Chef, ~3,500 ZH chars)**:
  Divided into 5 story acts across 24 micro-beats (`1–2s` each) with explicit `【精确事件①：02.4s】` physics anchors (flame surge, meat drop, lid lift) and trailing `连续性约束` locking landing velocity of beat N to launch posture of beat N+1.
- **`T2-B`｜4-Character Omni-Ref Ensemble Seat Lock (30s Retro-Future Diner)**:
  `@图片1–@图片4` bind 4 visually distinct characters + fixed seats (back-left / front-left / back-right / front-right), model generates room natively; `6.5s` per shot focuses on 1 speaker delivering 1 clean Chinese punchline with `0.5–1.0s` comedic beat pause; final wide catches synchronized group reaction flip.
- **`T2-C`｜Hand Anatomy Topology + First-Cut Gate (30s Needle-Felt Bay)**:
  For puppet/stop-motion hands prone to extra fingers, explicitly lock `one opposable thumb + four separated long fingers, fixed five-finger proportions`; gate FPV chase cut: `do not execute first cut until viewer clearly sees rider and moving motorcycle past his shoulder`.
- **`T2-D`｜Single-Image 6-Material Seamless Morph One-Take (15s Top-Down Fall)**:
  Lock single top-down camera & continuous fall; at exact timestamps (`2.4 / 4.1 / 5.0 / 7.8 / 12.5s`) switch **head, wardrobe, and entire world simultaneously on one frame** (live-action → LEGO → cel anime → clay → deep sea → analog film) while keeping eye-line, smile curve, and ongoing limb gesture continuous across worlds.
- **`T2-E`｜First-Person Game Capture + Live HUD State Sync (30s Wuxia Herb Gathering)**:
  Separate `Game HUD (screen-locked, zero shake)` declaring HP bar, mana bar, minimap arrow, quest text; synchronize physical actions with HUD updates (`pick herb → 1/3`, `dash landing → mana drops half`, `180° turn → landmarks stay identical behind, minimap arrow rotates 180°`).
- **`T2-F`｜Commercial Video Motion Replication + Glass Optics (15s 9:16 Fragrance)**:
  `Video ref locks 7-shot order & easing curve + 4-view product sheet locks bottle/text` + dedicated optics block (left soft diffusion through glass, rear-right amber refraction caustic, front black flags carving dark glass shoulders while speculars glide across static typography).
- **`T2-G`｜Ancient Painting / Watercolor Activation (1:1 Song Dynasty / Watercolor)**:
  Preserve original silk weave, red seals, or cold-press paper tooth without drifting to photorealism; use relative spatial ratios (`gap of roughly two ball-widths between spheres`) and 4-phrase instrumental phrasing to pace gentle camera breath.

---

## 3. `[T3·反推]` Reverse-Engineered Showcase Patterns

*(Label clearly as `[T3·反推]` when adapting for users.)*

- **`T3-A`｜Multi-Painting / Seasonal Oil Morph One-Take**: 5 style refs + single steady push/orbit + consistent horizon/subject; trigger style blend every `5–6s` via swirling brushstrokes, water ripples, clouds, or petals instead of hard cuts.
- **`T3-B`｜High-Frequency Snap-Cut Costume Swap (`1.5s/cut`, 9 cuts)**: Center-lock subject (`x 40–60%`), unify physical trigger (finger snap every `1.5s`), swap era outfit & background on snap frame while `POSITIVE LOCKS` preserves exact facial features and framing scale.
- **`T3-C`｜Sequential Multi-Prop Physics Causality**: Bind `@Image 1` (subject) + `@Image 2–4` (3 tabletop props) + `@Image 5` (out-of-focus window); chain strictly one-by-one (`knock A → look at lens → knock B → look at lens → knock C → sit`) so concurrent motions never merge.
- **`T3-D`｜Surreal Physical Anomaly + Shockwave Restoration**: Establish melting/drooping city fixtures (readable brand sign intact) → hero product action (twist cap & sip) triggers expanding pink-bubble shockwave → swept fixtures snap upright sequentially by distance → final bottle pour + crisp slogan lock.
