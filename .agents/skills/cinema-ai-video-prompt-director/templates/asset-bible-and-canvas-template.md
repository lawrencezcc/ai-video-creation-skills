# Portable Asset Bible & Production Canvas Template

Use this template in **Mode B (Studio Multi-Shot Mode)** to manage characters, scale anchors, locations, props, state splits, pure-space GEO maps, and continuity across an entire short film, series, or multi-shot sequence. It works across any AI agent or local folder without platform lock-in.

> **Companion Prompt-Bank Link**: `[<Project>-Prompt-Bank.md](./<Project>-Prompt-Bank.md)` *(REQUIRED companion file. This main Asset Bible MUST contain **ZERO** image-generation, surgical-edit, or voice-design prompt blocks; all Asset/Node IDs, parent `@image1` chains, model/UI params, and `Template A–K1` prompts live in the Companion Prompt-Bank.)*

---

## 1. Project Look Baseline (Global Constants)
- **Project Title & Genre**: `[e.g., Harbor Nocturne — Neo-Noir Thriller]`
- **Target Aspect & Delivery**: `[e.g., 21:9 Scope, 24fps]` *(Set in platform UI, not prompt prose)*
- **Core Visual Register**: `[e.g., Live-action 35mm cinema texture, motivated practical/sky light, shadow-side camera placement, pore-level skin realism, 180-degree shutter motion blur]`
- **Color Hierarchy (Optional 60:30:10)**: `60% [dominant world tone] / 30% [secondary separation] / 10% [narrative accent]`
- **Audio Baseline**: `Diegetic SFX and locked character voices only. No generated music. No subtitles.`

### 1.2 Global Visual Style, Period DNA Lock & Material/Color DAG (`全局统一画风、母版锚点与时代禁令`)
- **Copy-Ready Global Style & Period DNA Prefix** *(Prepend verbatim to EVERY `Template B / C / H / I / J` prompt)*:
  ```text
  [Camera/lens stock, restrained 60/30/10 palette, motivated single light logic, authentic matte surface patina, ZERO game-engine fog glare/studio cyclorama, ZERO period anachronisms: <explicit ban-list>.]
  ```
- **Style Master Anchors** *(Chained as `@image1`/`@image2` on all new locations & in-situ props)*:
  - `@style_anchor_day` (`i-xxxx`): `[Approved daytime cinema still anchor]`
  - `@style_anchor_night` (`i-yyyy`): `[Approved night cinema still anchor]`
- **Forensic Clue & Prop Material/Color Dependency DAG**:
  - `[e.g., @prop_mud_clue -> @prop_seal -> @prop_mold_intact -> @prop_mold_slashed -> @prop_forged_doc (100% locked clay/ink color)]`

---

## 1.5 Script Breakdown & Plot-Beat Coverage (`服化道与 UI 状态机 100% 双向覆盖`)
*(Complete the 7-column Script Breakdown from your text shotlist BEFORE generating assets; every in-scope `@TAG` below MUST map to a `Shot ID`, and future scenes must be explicitly queued.)*

| Shot ID | Cast & Wardrobe | Vehicle / Op State | Location / `+Z/-Z` Plate | True-Scale Props | UI State Machine (`BEFORE → ACTION → AFTER`) / Docs | Voiceprints |
|---|---|---|---|---|---|---|
| `S01` | `@char_a_v1` | `@prop_suv_door_open` | `@loc_alley_night` | `@prop_hangtag_scale` | `@prop_phone_chat_ui` → `@prop_ui_wechat_delete` | `@audio_voice_a` |

- **Deferred Future-Scene Queue**: `[e.g., Scenes 3–8 assets queued for Batch 2 after Scene 1–2 validation]`

---

## 2. Unified `@tag` Asset Registry & Operational State Matrix

> **3 Mandatory Asset Bible Laws**:
> 1. **Compact Table + Inline `carousel` (Anti-Bloat)**: Keep each category as a compact metadata table (`2.1` Characters / `2.2` Locations, Vehicles & Scale / `2.3` Props & UI) with a **`Referenced By Shots`** column for 100% bidirectional coverage, followed **immediately beneath the table** by ONE fenced ````carousel` (`<!-- slide -->` between slides) displaying ALL active assets in that category (both `♻️ Reused` and `🆕 New`) in exact table row order—never stack dozens of vertical full-width per-asset image cards, and never dump images at the bottom.
> 2. **Generate-Don't-Placeholder**: Whenever an image-generation tool or canvas is available (unless user opts out), generate every missing `P0/P1` or invalidated asset into a real verified image so every `carousel` slide shows a real image.
> 3. **Zero-Prompt-Wall Decoupling**: Never paste `Template A–K1` prompts here; link each row via `Prompt ID` (`P-C01`, `P-L01`, etc.) to the separate Companion Prompt-Bank.

### 2.1 Character Base Sheets *(Headless Panel-1 & Detachable-Prop Hygiene Verified)*
| `@TAG` | Role / State | Asset / Node ID | Referenced By Shots | Headless Panel-1 & Prop Hygiene | Status | `inherit` Scope | `exclude` Scope | Prompt ID |
|---|---|---|---|---|---|---|---|---|
| `@char_a_v1` | Lead base (Headless-Front 3-Panel) | `i-xxxx` | `S01, S02` | ✅ Panel-1 headless; no props baked | `approved` | Face, build, hair, base jacket | Grey studio backdrop, standing pose | `P-C01` |
| `@char_a_wet` | Rain-soaked, smudged cheek | `i-yyyy` | `S03` | ✅ Panel-1 headless; clean state variant | `approved` | Same identity + soaked cloth/hair | Studio backdrop, pose | `P-C02` |

````carousel
![@char_a_v1 | i-xxxx](./images/char_a_v1.png)
<!-- slide -->
![@char_a_wet | i-yyyy](./images/char_a_wet.png)
````

### 2.2 Hero Vehicle, Scale Anchor & Location Operational State Matrix
| `@TAG` | Category & Operational State | Asset / Node ID | Referenced By Shots | Priority | Status | What This State Locks | `exclude` Scope | Prompt ID |
|---|---|---|---|---|---|---|---|---|
| `@loc_alley_night` | Location 3/4 wet alley, sodium lamp | `i-aaaa` | `S01, S02` | P0 | `approved` | Architecture, wet asphalt, lamp side | **DO NOT use as start frame**, angle, grade | `P-L01` |
| `@prop_suv_ext` | Vehicle closed 3/4 exterior (real outdoor ground) | `i-bbbb` | `S01` | P0 | `approved` | Paint, authentic OEM grille badge/plate, body lines, sky reflection | Real outdoor courtyard/asphalt ground, eye-level 35mm | `P-L02` |
| `@prop_suv_door_open` | Vehicle driver-door open + cabin threshold | `i-cccc` | `S01` | P0 | `approved` | Open door angle, sill, wrapped wheel, floor towel | Real outdoor ground, eye-level 35mm | `P-L03` |
| `@prop_suv_trunk_loaded` | Vehicle tailgate open + luggage/snacks/hidden items | `i-dddd` | `S02` | P0 | `approved` | Open tailgate, packed bags, regional snacks, taped tubs (optional `@prop_suv_all_open` + `-Z` rear-shell wheel lock) | Real outdoor ground, eye-level 35mm | `P-L04` |

````carousel
![@loc_alley_night | i-aaaa](./images/loc_alley_night.png)
<!-- slide -->
![@prop_suv_ext | i-bbbb](./images/prop_suv_ext.png)
<!-- slide -->
![@prop_suv_door_open | i-cccc](./images/prop_suv_door_open.png)
<!-- slide -->
![@prop_suv_trunk_loaded | i-dddd](./images/prop_suv_trunk_loaded.png)
````

### 2.3 Core Props, Regional Snacks & Observable UI / Document Anchors *(Timeline-Verified)*
| `@TAG` | Prop / UI / Document | Asset / Node ID | Referenced By Shots | Scale, Density & Timeline Check | Viewing Angle (`1.0–1.8s` Flash Insert / Natural Hold) | Status | Prompt ID |
|---|---|---|---|---|---|---|---|
| `@prop_hangtag_scale` | Garment hangtag on back collar | `i-eeee` | `S01` | True retail scale (`~4×7.5cm` beside collar seam) | Subtle rear/side discovery during lean | `approved` | `P-P01` |
| `@prop_snacks_tubs` | Regional snacks + taped mash tubs | `i-ffff` | `S02` | In-situ natural surface / active hand scale still, 35–50mm tactile wear | Packed inside trunk & handheld | `approved` | `P-P02` |
| `@prop_phone_chat_ui` | Authentic WeChat / Marketplace UI | `i-gggg` | `S02` | Full status bar, header, avatars, dense bubbles; **zero future-plot spoilers** | Natural 30° chest-height glance or `1.0–1.8s` OTS flash insert | `approved` | `P-P03` |
| `@prop_ui_wechat_delete` | UI Micro-Interaction Operation State | `i-hhhh` | `S02` | Live WeChat long-press popup / red `删除` confirmation under thumb | `1.0–1.5s` close-up flash insert before pocketing phone | `approved` | `P-P04` |

````carousel
![@prop_hangtag_scale | i-eeee](./images/prop_hangtag_scale.png)
<!-- slide -->
![@prop_snacks_tubs | i-ffff](./images/prop_snacks_tubs.png)
<!-- slide -->
![@prop_phone_chat_ui | i-gggg](./images/prop_phone_chat_ui.png)
<!-- slide -->
![@prop_ui_wechat_delete | i-hhhh](./images/prop_ui_wechat_delete.png)
````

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

### 2.6 Companion Prompt-Bank Contract *(Separate File — NEVER Inline Here)*
Create a dedicated companion file `<Project>-Prompt-Bank.md` containing:
1. **Master ID & Prompt Index Table**: `Prompt ID | @TAG | Asset / Node ID | Local Image File | Status | Parent @image1 | Model & UI Params`
2. **Copy-Ready `Template A–J2` Image/Edit Prompts** (organized by `Prompt ID`, e.g., `P-C01`, `P-L01`, `P-P01`)
3. **Copy-Ready `Template K1` Voiceprint Prompts** (`P-V01`, etc., `60–120` chars pure acoustic)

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
