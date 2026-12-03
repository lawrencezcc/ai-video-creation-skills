# Portable Asset Bible & Production Canvas Template

Use this template in **Mode B (Studio Multi-Shot Mode)** to manage characters, locations, props, state splits, pure-space GEO maps, and continuity across an entire short film, series, or multi-shot sequence. It works across any AI agent or local folder without platform lock-in.

---

## 1. Project Look Baseline (Global Constants)
- **Project Title & Genre**: `[e.g., Harbor Nocturne — Neo-Noir Thriller]`
- **Target Aspect & Delivery**: `[e.g., 21:9 Scope, 24fps]` *(Set in platform UI, not prompt prose)*
- **Core Visual Register**: `[e.g., Live-action 35mm cinema texture, motivated practical/sky light, shadow-side camera placement, pore-level skin realism, 180-degree shutter motion blur]`
- **Color Hierarchy (Optional 60:30:10)**: `60% [dominant world tone] / 30% [secondary separation] / 10% [narrative accent]`
- **Audio Baseline**: `Diegetic SFX and locked character voices only. No generated music. No subtitles.`

---

## 2. Unified `@tag` Asset Registry & Operational State Matrix

> Rule: **Consistency & accuracy first—do NOT artificially limit reference image count.** Never mix dry/wet, closed/open, empty/packed, static-UI/operation-UI, or day/night inside one asset. Every operational state gets its own `@tag`. **Inline Per-Category Visual Gallery Rule**: Immediately beneath EACH registry table (`2.1` Characters / `2.2` Vehicles & Interiors / `2.3` Locations / `2.4` Props, Creatures & UI), embed a `carousel` displaying ALL active assets in that category (both `♻️ Reused` and `🆕 New`) in exact table row order—never dump only new assets in a disconnected gallery at the bottom.

### 2.1 Character Base Sheets *(Detachable-Prop Hygiene Verified)*
| `@TAG` | Role / State | Detachable Props Excluded? | Status | `inherit` Scope | `exclude` Scope |
|---|---|---|---|---|---|
| `@char_a_v1` | Lead base (Headless-Front 3-Panel) | ✅ No sunglasses/phone/tags baked | `approved` | Face, build, hair, base jacket | Grey studio backdrop, standing pose |
| `@char_a_wet` | Rain-soaked, smudged cheek | ✅ Clean state variant | `approved` | Same identity + soaked cloth/hair | Studio backdrop, pose |

### 2.2 Hero Vehicle & Location Operational State Matrix
| `@TAG` | Category & Operational State | Priority | Status | What This State Locks | `exclude` Scope |
|---|---|---|---|---|---|
| `@loc_alley_night` | Location 3/4 wet alley, sodium lamp | P0 | `approved` | Architecture, wet asphalt, lamp side | **DO NOT use as start frame**, angle, grade |
| `@prop_suv_ext` | Vehicle closed 3-view exterior | P0 | `approved` | Paint, grille badge, body lines | Grey studio ground, 3-panel layout |
| `@prop_suv_door_open` | Vehicle driver-door open + cabin threshold | P0 | `approved` | Open door angle, sill, wrapped wheel, floor towel | Studio ground |
| `@prop_suv_trunk_loaded` | Vehicle tailgate open + luggage/snacks/hidden items | P0 | `approved` | Open tailgate, packed bags, regional snacks, taped tubs | Studio ground |

### 2.3 Core Props, Regional Snacks & Observable UI / Document Anchors *(Timeline-Verified)*
| `@TAG` | Prop / UI / Document | Scale, Density & Timeline Check | Viewing Angle (`1.0–1.8s` Flash Insert / Natural Hold) | Status |
|---|---|---|---|---|
| `@prop_hangtag_scale` | Garment hangtag on back collar | True retail scale (`~4×7.5cm` beside collar seam) | Subtle rear/side discovery during lean | `approved` |
| `@prop_snacks_tubs` | Regional snacks + taped mash tubs | Hand-scale studio table sheet | Packed inside trunk & handheld | `approved` |
| `@prop_phone_chat_ui` | Authentic WeChat / Marketplace UI | Full status bar, header, avatars, dense bubbles; **zero future-plot spoilers** | Natural 30° chest-height glance or `1.0–1.8s` OTS flash insert | `approved` |
| `@prop_ui_wechat_delete` | UI Micro-Interaction Operation State | Live WeChat long-press popup / red `删除` confirmation under thumb | `1.0–1.5s` close-up flash insert before pocketing phone | `approved` |

### 2.4 Character Voiceprint Audio Registry *(Default Non-Blocking — `@Audio` + Text `Voice Lock` Dual-Layer)*
*(Generate one `5–10s` dry neutral speech sample per recurring speaking character unless user opts out; attach `≤2` active speakers per clip.)*
| `@TAG` | Character | Tool / Node ID | Status (`generated` / `skipped-fallback`) | `inherit` Scope | `exclude` Scope |
|---|---|---|---|---|---|
| `@audio_voice_a` | `[Character A]` | `design_voice` / `a-xxxx` | `generated` | Vocal timbre, pitch register, resonance ONLY | Sample transcript words, flat reading emotion, BGM |

### 2.5 Workspace Folder + `@Element` Layout (Cinema Studio style)
Projects that do not use a visual canvas organize assets as folders plus reusable named elements addressed inline with `@`:
```text
Characters/   @char_<name>_<state>
Locations/    @loc_<place>_<variant>
Props/        @prop_<item>_<state>
Audio/        voice, score, SFX stems
Scenes/       generated shots by sequence
Approved/     promoted takes only
```
Rule: generate each element once, then reference it in every shot that needs it.

---

## 3. Character Master Acting & Voice Profiles

*(Repeat for each recurring speaking character. NO numeric ages anywhere.)*

### Character: `[NAME]` (`@char_...`)
- **Master Acting Profile (150–220w, rewrite per scene—never paste verbatim)**:
  > Character acting as `[NAME]`. `[Observable build, posture, wear as biography]`. `[Psychological engine]`. Vocal profile: `[timbre, accent, cadence, shift under pressure]`. Key physical habits and tics: `[signature tic + trigger; stress tic + trigger; concealment habit; facial mask]`. Eye life: `[blink pattern, micro-saccades, subtle light-matched eye reflections]`. Walking style: `"[Coined Gait Name]"` — `[weight, stride, carriage]`. However, when `[specific trigger]`, `[exact collapse/shift of mask and posture]`. Softening target: `[exactly ONE person/object]`.
- **Voice Lock (Dual-Layer: `@audio_voice_<char>` default non-blocking + verbatim text fallback inside `AUDIO`)**:
  > `"[Origin/accent adult] voice; [pitch and timbre]; [cadence and emotional shift under pressure]."` *(Attach `@audio_voice_<char>` when supported; fall back seamlessly to text `Voice Lock` alone if user opts out or model lacks `@Audio` slots.)*

---

## 4. Scene Pure-Space `GEO SPATIAL LAYOUT` Maps

*(Write once per location/scene; zero characters, zero actions; copy verbatim into every shot of that scene.)*

### Scene Block: `[Scene Name]` (`@loc_...`)
```text
GEO SPATIAL LAYOUT (locked across every shot — pure spatial map):
- ANCHOR A: [e.g., rusted steel freight container at frame-LEFT, 4m from doorway].
- ANCHOR B: [e.g., flickering amber sodium lamp post at CENTER-RIGHT, 3m right of doorway].
- ENTRY/EXIT: [e.g., heavy corrugated door at far CENTER-BACK wall].
- 180° AXIS: Camera ALWAYS remains on the open loading-dock side and NEVER crosses behind the lamp post.
- PRIMARY LIGHT: Single overhead amber sodium lamp from frame-RIGHT, casting crisp wet reflections across the concrete toward frame-LEFT.
```

---

## 5. Shotlist & Continuity Hand-Off Matrix

| Shot ID | Duration & Mode | Active `@TAGs` | FOV & Camera Move | Action Budget Check | Silent Visual Beat & Light-Integration Cue | Dialogue / Audio Seam |
|---|---|---|---|---|---|---|
| `S01` | `10s` Single Take | `@char_a_wet`, `@loc_alley_night` | `84°` Wide (`1.5m`), slow chest-height lateral drift left | 1 beat (`~4s` walk + stop) | Rain-soaked rim wrap; boots plant dark contact shadow on wet concrete | SFX only (`No music`) |
| `S02` | `8s` Single Take | `@char_a_wet`, `@loc_alley_rev` | `18°` Close-up (`6m`), static lock | 1 beat (half-blink + exhale) | Sodium light wrap on cheekbone; subtle cold breath in night air | Line: `"You're early."` |

---

## 6. 1-Variable Surgical Iteration Log

| Shot ID | Version | Model & Params | Changed Variable (1 Line Only) | Verdict (`Keep / Salvage / Reject`) | Error Code (`F-*`) & Next Fix |
|---|---|---|---|---|---|
| `S01` | `v1` | Seedance 2 · 1080p · 10s | Baseline prompt | `Reject` (0–2s usable salvage) | `F-REF-SCOPE`: `@loc` hijacked frame 1 → added `DO NOT use as start frame` |
| `S01` | `v2` | Seedance 2 · 1080p · 10s | Added explicit `exclude framing/angle` on `@loc` | `Keep` | Clean blocking, trimmed 0.4s head/tail |
