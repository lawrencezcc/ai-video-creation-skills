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

## 2. Unified `@tag` Asset Registry & State-Split Matrix

> Rule: Never mix dry/wet, clean/bloodied, or day/night inside one asset. Every state change gets its own `@tag`.

| `@TAG` | Category | State / Version | Priority | Reference File / Status | `inherit` Scope | `exclude` Scope |
|---|---|---|---|---|---|---|
| `@char_a_v1` | Character | Base clean outfit | P0 | `assets/char_a_v1.png` (`approved`) | Face, build, hair, base jacket | Grey studio backdrop, flat pose |
| `@char_a_wet` | Character | Rain-soaked, smudged cheek | P0 | `assets/char_a_wet.png` (`approved`) | Same identity + soaked cloth/hair | Studio backdrop, pose |
| `@loc_alley_night` | Location | 3/4 wet alley, sodium lamp | P0 | `assets/loc_alley_night.png` (`approved`) | Architecture, wet asphalt, lamp side | **DO NOT use as start frame**, angle, grade |
| `@loc_alley_rev` | Location | 180° reverse angle | P1 | `assets/loc_alley_rev.png` (`draft`) | Opposite storefront & alley depth | **DO NOT use as start frame**, framing |
| `@prop_case_closed` | Prop | Locked matte aluminum case | P0 | `assets/prop_case_closed.png` (`approved`) | Exact clasp, proportions, matte finish | Studio grey surface |

### 2.1 Workspace Folder + `@Element` Layout (Cinema Studio style)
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
  > Character acting as `[NAME]`. `[Observable build, posture, wear as biography]`. `[Psychological engine]`. Vocal profile: `[timbre, accent, cadence, shift under pressure]`. Key physical habits and tics: `[signature tic + trigger; stress tic + trigger; concealment habit; facial mask]`. Eye life: `[blink pattern, micro-saccades, live catchlights]`. Walking style: `"[Coined Gait Name]"` — `[weight, stride, carriage]`. However, when `[specific trigger]`, `[exact collapse/shift of mask and posture]`. Softening target: `[exactly ONE person/object]`.
- **Voice Lock (Paste verbatim ONLY into `AUDIO` when speaking)**:
  > `"[Origin/accent adult] voice; [pitch and timbre]; [cadence and emotional shift under pressure]."`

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

| Shot ID | Duration & Mode | Active `@TAGs` | FOV & Camera Move | `open_state` (Frame 1) | `close_state` (End Frame → Next Shot Input) | Dialogue / Audio Seam |
|---|---|---|---|---|---|---|
| `S01` | `10s` Single Take | `@char_a_wet`, `@loc_alley_night` | `84°` Wide (`1.5m`), slow chest-height lateral drift left | `@char_a_wet` at Anchor A facing `frame-RIGHT`, hand on case | Stops 1m from door, head turns toward door, breath uneven | SFX only (`No music`) |
| `S02` | `8s` Single Take | `@char_a_wet`, `@loc_alley_rev` | `18°` Close-up (`6m`), static lock | Tight on face, eyes already locked toward doorway | Half-blink, jaw sets, exhales silently | Line: `"You're early."` |

---

## 6. 1-Variable Surgical Iteration Log

| Shot ID | Version | Model & Params | Changed Variable (1 Line Only) | Verdict (`Keep / Salvage / Reject`) | Error Code (`F-*`) & Next Fix |
|---|---|---|---|---|---|
| `S01` | `v1` | Seedance 2 · 1080p · 10s | Baseline prompt | `Reject` (0–2s usable salvage) | `F-REF-SCOPE`: `@loc` hijacked frame 1 → added `DO NOT use as start frame` |
| `S01` | `v2` | Seedance 2 · 1080p · 10s | Added explicit `exclude framing/angle` on `@loc` | `Keep` | Clean blocking, trimmed 0.4s head/tail |
