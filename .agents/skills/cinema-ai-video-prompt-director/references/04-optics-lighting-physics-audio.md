# 04 — Optics, Camera, Lighting, Color, Physics & Audio Engineering

> **Core Principle**: Video generators ignore abstract photography jargon (`f/1.4`, `ISO 800`, `"cinematic lighting"`) and drift back to bland defaults. Control the frame through **observable optics (FOV + distance + blur behavior), single-source shadow-side lighting, material-specific speculars, causal physics, and strictly isolated audio**.

---

## 1. Optics & Lens Decision Tree (FOV Degrees Over Millimeters)

Always specify **diagonal Field of View (FOV) + physical camera distance + 3–4 observable visual outcomes**. Never rely on lens brand names or f-stops as primary control.

| Content Class | FOV & Archetype | Physical Distance | Mandatory Observable Outcome Phrases |
|---|---|---|---|
| **Distant Observation / Surveillance** | **`8°` Super-Telephoto** | `20–25m` | Extreme background compression into soft color wash; razor focus solely on subject; **mandatory foreground occlusion** (dark blurred objects framing lower 30–45% of frame). |
| **Tight Emotional Close-Up** | **`18°` Classic Telephoto** | `6–8m` | Close framing achieved by lens reach, not physical proximity; razor-thin focus isolating eyes; background melted into creamy bokeh; distant elements stacked flat behind subject. |
| **Extreme Close-Up / Macro Detail** | **`12°` Long Telephoto** | `0.25–0.8m` (macro) or `8–10m` (telephoto ECU) | One small subject (eye, hand on object, prop detail) fills the frame; focus plane only millimeters deep; everything else dissolves into abstract color. |
| **Medium Portrait / Dialogue** | **`29°` Short Telephoto** | `4–6m` | Flattering stable facial proportions; subject pops sharply from softly compressed bokeh background; zero wide-angle nose distortion. |
| **Natural Documentary / Human Eye** | **`47°` Standard Normal** | `3–5m` | Zero optical distortion; grounded human-eye proportions; comfortable depth of field with readable background context. |
| **Classic Wide-Normal / 35mm Cinema** | **`63°` Wide-Normal** | `1.5–3m` | Slight environmental expansion without edge stretching; subject and surroundings read together; straight lines stay straight. |
| **Wide Environmental Action** | **`84°` Classic Wide** | `1–1.5m` | Immediate foreground body presence looms larger; environment remains visible to frame edges; deep readable focus; **straight architectural lines stay rectilinear, no fisheye curve**. |
| **Epic Architecture / Intimate Wide** | **`107°` Wide Rectilinear** | `0.5–0.8m` | Foreground looms dramatically; wide spatial expansion to all four edges; edge-to-edge focus; rectilinear lines, no circular vignette. |

> **Paired notation**: When a platform or crew vocabulary expects focal lengths, write the FOV degree first and the focal length in brackets, e.g. `47° [50mm]` or `24° [85mm]`. The degree stays the controlling value.

### Content-FOV Alignment & Anti-Drift Rules
- **Never mix incompatible content classes inside one single take** (e.g., macro hand detail + wide room geography + tight telephoto portrait). Mixing causes lens drift—split into separate shots with explicit `HARD CUT` and `LENS LOCK SHOT A = 84°` / `LENS LOCK SHOT B = 29°`.
- **Anti-Drift Lock** (append when needed):
  - *For Telephoto*: `No part of this shot widens to normal or wide-angle coverage; background stays compressed and dissolved in every frame.`
  - *For Wide*: `No telephoto portrait compression; camera stays physically close with deep readable environmental context.`

---

## 2. Camera Contract (`camera_start → camera_path → camera_end`)

1. **One Primary Move Only**: Never ask for `locked static + orbit + push-in` in one shot. Choose one clear move (or steady hold).
2. **Physical Operator Handheld** *(never write `"camera shake"`)*: Describe `shoulder-mounted mass, subtle operator breathing, organic micro-settling, human weight shift`—avoiding digital jitter or gimbal glide unless explicitly desired.
3. **Mandatory End-State**: State exact final framing and focus target (`camera settles into a steady medium-two-shot holding both faces on the right/left thirds`) so the editor has a clean cut point.

---

## 3. Lighting Priority, Color Hierarchy & Material Physics

### 3.1 Single-Source Motivated Lighting & Shadow Side
- **Always name the physical light source + direction** (`cold overcast daylight through tall window at frame-RIGHT`, `one warm sodium streetlamp overhead at frame-LEFT`).
- **Camera on Shadow Side**: Place the camera facing the unlit/shadowed side of the subject so light carves 3D volume across cheekbones and shoulders instead of flat front-flash illumination.
- **Backlight (`Contre-Jour`) Priority Lock**:
  ```text
  Subject stands between camera and the brighter background. Entire shot is exposed for the bright background, NOT for the face. Faces remain in deep natural shadow with only rim light, edge highlights, wet speculars, and faint natural corneal reflections revealing detail. No frontal key light, no beauty fill.
  ```
- **Avoid Contradictions**: Never pair `"deep shadow"` with `"every pore brightly visible"`, or `"pitch dark"` with `"clear background detail"`. Declare exposure priority (`Exposure protects skin midtones; distant hallway drops into crushed shadow`).

### 3.2 Optional `60:30:10` Color Hierarchy
Use ONLY when color separation serves narrative clarity (derive hues from scene context, never impose arbitrary palettes):
- `60%` Dominant world tone (e.g., muted slate concrete)
- `30%` Secondary separation tone (e.g., faded olive uniform / cool shadow)
- `10%` Narrative accent (e.g., single amber warning beacon / crimson cuff)

**Multi-Band Budget**: For stylized or multi-world films, extend the hierarchy into explicit percentage bands (`70% / 20% / 10%`, or five bands such as `34% / 22% / 16% / 12% / 10%`). When two worlds cross-cut (cold real world vs warm dream world), add: `The two palettes never mix in one shot.`

### 3.3 Material Response Differentiation
Name **material + finish + light interaction** so skin, cloth, and metal do not share the same plastic sheen:
- **Skin**: visible pores, fine vellus hair, natural oil on T-zone, subtle subsurface warmth, capillary flush—no airbrushed smoothing.
- **Wet / Rain-Soaked Fabric**: darkens markedly where saturated, clings with heavy folds, sharp narrow speculars on wet leather/nylon.
- **Metal**: anisotropic brushed reflections, sharp edge highlights, scratches/oxidation—never flat uniform grey.
- **Glass / Liquid**: refracts background, surface smudges/condensation, parabolic droplet arcs.
- **Weather Must Interact With World**: Rain darkens ground and coats hair; wind moves hair, coat hems, rain, and dust in **one consistent direction** at different weights/delays; fog/haze lowers background contrast relative to foreground.

### 3.4 Subject-Environment Integration & Anti-Compositing Law (人物与环境自然融合 · 杜绝P图感)
When combining studio character sheets with outdoor or interior location plates, explicitly specify 4–5 physical integration cues so subjects never look "Photoshopped" onto the background:
1. **Environmental Light Wrap & Rim Bleed**: Strong sky/horizon/practical light wraps softly around hair edges, coat shoulders, and fabric folds.
2. **Shared Shadow Floor & Color Bounce**: Subjects inside shade or dark vehicle cabins receive the same cool sky-blue or dim interior bounce across skin midtones as surrounding surfaces.
3. **True Physical Contact Shadows & Surface Compression**: Boots plant dark contact shadows into gravel/mud/snow; seated weight compresses leather bolsters; fingers indent cloth or rest firmly on metal.
4. **Shared Atmospheric Depth & Cold Air**: Cold breath vapor, fine airborne dust/mist, and matched foreground-to-background contrast.
5. **Matched Optical Sharpness & DOF Falloff**: Subject edges share the same lens softness and 180-degree shutter motion blur as nearby props at the same focal distance.
6. **Restrained Once-Only Corneal Reflection (`克制单次自然反光`)**: Specify subtle, faint off-center reflection matching actual scene illumination **once globally** (dim/near-matte in overcast or backlit interiors; zero bright centered pupil dots, studio ring lights, or per-shot catchlight repetition).

---

## 4. Physical Causality Chain & Kinetic Combat Rules

Every physical action must follow a causal chain:
`Trigger → Weight Shift / Prep → Force → Physical Contact → Recoil & Environmental Feedback → Settled End State`

- **Physical & Mechanical Common-Sense Check**: Vehicle exhaust exits rear/side tailpipes, never the front grille; seated legs remain inside their own driver/passenger footwell; doors swing on accurate hinge sides; small paper tags and fabric react lightly to wind and gravity rather than floating rigidly.
- **Start → 1–2 Key Pivot State(s) → End Across Subjects**:
  - *Human*: `holds silver flask in right hand → clamps flask under left armpit to free right fingers → reclaims flask into right hand`.
  - *Animal*: `yak grazes by road → lifts head and flares nostrils toward scent → shifts weight onto front hooves and turns shoulder before stepping forward`.
  - *Object / Fluid*: `exhaust pulses from rear-left tailpipe → curls outward against cold dawn air → disperses rightward`; `tailgate swings on left hinges → compresses rubber seal on latch`.
- **Held-Object Permanence**: Whenever a character holding a cup, phone, or bag needs their hand for another action, explicitly script the hand-freeing chain (`clamp under arm / transfer / set down → act → reclaim`) so held props never vanish mid-shot.
- **Walking / Running**: Specify `heel strike, hip weight transfer, grounded foot pressure, opposing arm swing, torso lean` (`no frictionless gliding`).
- **Heavy Props / Weapons**: Specify inertia and wrist/shoulder drag (`blade/shield carries real mass, swings a beat behind torso turn`).
- **Action/Combat Damage Signals (Critical)**: If a strike lands, specify exact visual evidence on impact (`bright metallic sparks + black fluid spray on armor impact`, `head snaps sideways with airborne droplets`, `dust plume rises on heavy boot plant`).

---

## 5. Audio, Voice Lock & Dialogue Seam Rules

1. **Strict Isolation**: Write dialogue lines and voice profiles **ONLY inside `AUDIO`**. Never put spoken words inside `ACTION TIMING`.
2. **Dual-Layer Voice Lock (`@audio_voice_<char>` + Verbatim Text `Voice Lock`)**:
   - Attach the speaking character's dry neutral voiceprint clip (`@audio_voice_<char>`) by default when voice tools & `@Audio` slots exist (non-blocking: skip cleanly if user opts out or slots are unavailable).
   - Always reinforce (or fall back) with the verbatim 1–2 sentence text `Voice Lock` inside `AUDIO`:
   ```text
   LIN voice (verbatim): "Crisp, low-register adult voice, steady measured cadence, faintly hoarse when guarded." Her line, and nothing else: "Leave the bag by the door."
   ```
3. **Zero Unscripted Mouths & Zero Unwanted Music**:
   - Explicitly list: `All other characters keep lips completely still. No ad-libs, no extra breaths or chuckles outside scripted dialogue.`
   - Always close with: `Diegetic SFX only — [list 2–3 grounded room/prop sounds]. Ambient bed dips cleanly under speech. No music. No subtitles.` (Omit `"No music"` only if the user explicitly wants generated BGM.)
4. **Phonetic Pronunciation Lock**: For non-English lines, regional accents, or invented proper nouns, add a syllable guide and a mispronunciation guard right after the quoted line, e.g. `Phonetic: "kah-BAHL-toh" — three syllables ending in "-alto" like "salto", never "kobelio".` Keep the quoted line itself in the target language.
5. **Dialogue-First Duration Scaling & Colloquial Rhythm**: Real speech runs ~`3.5–4.5` ZH chars/s or `2.2–2.8` EN words/s with natural breaths. **Never butcher colloquial lines or rhetorical comebacks (`反问句`) into robotic fragments just to hit a short clip target—extend the shot/clip duration** so the line lands with real human cadence.
6. **Addressed Vocal Projection & Off-Screen Feedback**: Always bind every spoken line to its concrete addressee, eye-line/torso angle, and distance-accurate volume (intimate murmur vs 3m directed call toward the driver's window—never aimless shouting). When the addressee is off-screen, close the circuit inside `AUDIO` + visual tail via either:
   - **Off-screen muffled reply** (e.g., `1.5–2s` muffled cab/doorway response matching distance and acoustic occlusion),
   - **Mechanical / environmental proxy feedback** (e.g., red brake lights flashing + impatient double-honk `"嘀嘀！"`), or
   - **Intentional non-response** (speaker holds eye-line, expectant breath, and active listening posture through the tail—never dead-air cut-off).
7. **Cross-Cut Emotional Glue**: When a shot directly answers the previous clip's line, add inside `AUDIO`:
   `Prior audio context only, not visual content: "[last 3–5 words of previous shot]." Listener reacts before answering.`
