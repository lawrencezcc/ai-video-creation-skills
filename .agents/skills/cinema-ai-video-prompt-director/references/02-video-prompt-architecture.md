# 02 — Video Prompt Architecture, Spatial Blocking & Cross-Model Adapters

> **Core Principle**: A production video prompt is a **sealed current-shot engineering contract**, not poetic prose. Structure spatial geometry first, optics second, physical action & acting third, lighting & audio fourth, and positive locks last.

---

## 1. Input Regime Matrix (How Density & Content Adapt)

Before assembling sections, select the exact **Input Regime** so prose never fights attached references:

| Regime | Attached Inputs | What Goes Into Character / Location Text | Target Prompt Length |
|---|---|---|---|
| **1. Multi-Ref R2V** *(Seedance 2.0/2.5, Kling Omni, Vidu R2V)* | `@CHAR`, `@LOC`, `@PROP` sheets | **Compact identity anchors + current state + action-critical props + `"100% matches reference"`**; explicit `inherit`/`exclude` on `@LOC`. Heavy density goes into **blocking, timing, acting, physics, audio**. | ~1,200–3,500 chars *(dense where control matters, zero redundant facial prose)* |
| **2. Start / End-Frame I2V** *(Runway, Veo I2V, Kling I2V, Wan I2V)* | `@kf_start` (and optional `@kf_end`) | **Motion, acting beats, camera path, lighting evolution, physics, audio ONLY.** Do NOT re-describe static appearance already visible in frame one. | ~500–1,400 chars *(tight, kinetic, beat-driven)* |
| **3. Pure T2V** *(no image references)* | None | **Full locked character & location descriptors pasted verbatim** every single shot so identity and room geometry do not drift across cuts. | ~1,500–4,000 chars *(complete self-contained world)* |

---

## 2. The 14-Block Director Skeleton (Canonical Order)

Include ONLY blocks relevant to the shot and regime. Do NOT duplicate settings already locked in platform UI (resolution, aspect ratio, fps, seed, UI duration) unless driving an internal multi-shot edit.

```text
SCENE CONTEXT
ACTIVE REFERENCES          (Multi-Ref R2V / I2V only)
GEO SPATIAL LAYOUT         (pure space, zero characters/actions; locked across scene)
FIRST FRAME AND SPATIAL BLOCKING
FORMAT MODE
OPTICS
CAMERA
ACTION TIMING
PHYSICS
LIGHTING
AUDIO
CHARACTER ACTING
LOOK & TECHNICAL CONTRACT
POSITIVE CONSTRAINTS
```

### Block-by-Block Specification

1. **`SCENE CONTEXT`**:
   - Line 1 (Mandatory): `EXACT [N] CHARACTER[S] — NO DUPLICATES: [CHAR_ID_1, CHAR_ID_2...].`
   - Line 2: 1–2 short present-tense sentences stating who is here, where they are, and the single core dramatic event of THIS shot only.
   - *Forbidden*: Scene numbers (`Scene 25`), episode tags, `"continues from"`, `"same as before"`, or unshown characters.

2. **`ACTIVE REFERENCES`**:
   - List ONLY active `@tags` appearing in this exact shot with explicit role & `inherit/exclude` bounds:
     - `@char_lin: character reference — inherit identity, face, build, soaked jacket state; exclude studio backdrop/pose. 100% matches the reference.`
     - `@loc_pier: location reference — inherit ONLY architectural layout, wet concrete textures, and overhead lamp logic; DO NOT use as starting frame, DO NOT inherit framing, angle, or grade.`
   - For mid-shot transformations, bind both `@char_before` and `@char_after` explicitly.

3. **`GEO SPATIAL LAYOUT`** *(Pure Spatial Map — Copy Verbatim Across Every Shot in the Same Scene)*:
   - Zero characters, zero action.
   - Define: landmarks with `frame-LEFT / CENTER / frame-RIGHT` (always from **camera's perspective**, never `"hero's left"`), meter distances, **180° Axis Rule** (which side the camera always stays on and never crosses), and primary light source side.

4. **`FIRST FRAME AND SPATIAL BLOCKING`**:
   - State immediately: `First frame already contains all required subjects in their exact positions; no empty establishing frame, no delayed reveal.` (Unless an empty establishing beat is explicitly requested.)
   - **1-Second Wide Position Lock** (for complex multi-character scenes): Hold frame 0.0–1.0s as a steady wide read locking every subject's distance, body orientation (`torso angled frame-RIGHT`), and gaze target (`eyes locked on doorway`) before major movement begins. Optional tiny utterance (`"hm"`) helps anchor timing.
   - **Physical Landmark Proximity Lock**: Ban vague prepositions (`near`, `around`, `beside`, `somewhere`, `nearby`). Replace with measurable contact or distance: `within 1 meter of`, `boots planted inside`, `right palm flat on the steel counter`, `back pressed against the north pillar`.

5. **`FORMAT MODE`**:
   - Choose `Single continuous take, real time, no cuts, no speed ramps.` OR `Controlled multi-shot sequence with explicit HARD CUTS only; NO crossfade, NO dissolve, NO fade-to-black.`
   - If multi-shot, specify exact duration, `LENS LOCK`, first-frame occupancy, and spatial blocking for **each sub-shot (Shot A / Shot B / Shot C)**, preserving screen direction, wounds, props, and light across every cut.

6. **`OPTICS`**:
   - Specify **diagonal FOV (`8°/18°/29°/47°/84°/107°/135°`) + physical camera distance + 3–4 observable optical outcomes + anti-drift lock** (full tree in [04-optics-lighting-physics-audio.md](./04-optics-lighting-physics-audio.md)).

7. **`CAMERA`**:
   - `camera_start` (height, angle, framing, subject size as % of frame width, focus target) → **ONE** primary physical camera move (`camera_path`: direction, speed, distance, human shoulder-mounted weight/breath if handheld) → `camera_end` (settled final framing & handoff to next shot).

8. **`ACTION TIMING`**:
   - Break shot into explicit second-by-second beats (`0.0–1.5s`, `1.5–4.0s`, `4.0–7.0s`, `7.0–10.0s`).
   - **Max 3 sentences per beat**—overloading a beat causes temporal smearing.
   - **States, Not Transitions**: Start tough physical actions already in progress (`already mid-swing`, `door already splintering`) rather than slow wind-up chains.

9. **`PHYSICS`**:
   - Specify mass, inertia, gravity, ground friction, cloth/hair delay, liquid viscosity, and explicit impact/damage signals (`metallic sparks + oil spray on impact`, `head snaps back`).

10. **`LIGHTING`**:
    - One motivated light source + direction; **camera on shadow side**; exposure priority (what stays in clean midtones vs crushed shadow vs controlled highlight); optional derived `60:30:10` color hierarchy; distinct material specular/matte responses.

11. **`AUDIO`**:
    - **Strict Separation**: Dialogue and voice descriptors live **here ONLY**, never inside `ACTION TIMING`.
    - Paste each speaking character's **Voice Lock** verbatim, followed by exact quoted line (`"..."`). State explicitly that silent characters keep lips still.
    - Close with `Diegetic SFX only. Ambient sound ducks cleanly under speech. No music. No subtitles.` (If continuing emotion from prior cut: `Prior audio context only, not visual content: "tail of previous line."`)

12. **`CHARACTER ACTING`**:
    - Per-character prose paragraph adapted to THIS shot (never pasted raw): current state, objective toward partner, what is hidden, physical business/habits, **Eye Life**, **Mask + Crack** beat shift, and end-state inertia.

13. **`LOOK & TECHNICAL CONTRACT`** *(Modular Replacement for Rigid Style Prefixes)*:
    - Apply ONLY non-conflicting look rules for this shot (e.g., `Photorealistic live-action cinema texture, natural film grain, 180-degree shutter motion blur, pore-level skin realism, rule of thirds composition, smooth 24fps motion with no repeated frames`).
    - Omit `Natural light only` if the scene uses practical neon/lamps; omit `moving from frame one` if using a 1s static hold.

14. **`POSITIVE CONSTRAINTS`**:
    - Summarize positive visual invariants: exact character count, exact prop counts (`exactly ONE briefcase, never duplicated`), scale anchors if giants/miniatures appear (`Scale Law: figure reaches only to the statue's ankle`), camera-side axis lock, and concise local failure guards (`No extra people, no identity drift, no jitter`).

---

## 3. Specialized Blocking & Transition Hacks

- **Scale Law (Giants / Kaiju / Statues)**: Always pair (a) concrete real-world comparisons (`palm as wide as a sedan`), (b) a human figure standing in the same frame for scale (`human reaches only to the ankle`), and (c) framing proof (`frame cannot hold both feet and head simultaneously`).
- **Threshold Seam (Entering a New Space)**: Attach both `@loc_room_A` and `@loc_room_B` in one shot separated by a doorway with a **deliberate color/light temperature jump** (`warm amber room opening into a cold steel-blue corridor`). The contrast sells the cut and masks minor layout variance.
- **High-Risk Shot Mitigations**:
  - *Mirrors / Water Reflections*: Do NOT frame both the physical subject and their mirror/water reflection in one continuous moving take—shoot the reflection as its own dedicated shot, then `HARD CUT` to the physical body.
  - *In-Frame Text*: Keep critical signage out of video generation (bake onto a Keyframe image via `NBP` first, or add in post).

- **Split-by-JOB Rule**: Do not combine heavy physics (impacts, crowds, water) and subtle dramatic acting in one generation. Split into two prompts and stitch with a hard cut.
- **Dual-Palette Separation Lock**: When cross-cutting two worlds (cold real world vs warm dream world), add `The two palettes never mix in one shot.`
- **Whip-Pan State-Transition Masking**: An impossible state change succeeds inside a whip pan; the same change on a slow move degrades into a dissolve.
- **Constructive Missing-Anatomy Rule**: Never write "missing one finger"; build a four-fingered hand digit by digit.
- **CONTACT FIRST, THEN MOTION**: Anchor the physical contact (hand on object, foot on floor) before describing the kinetic follow-through.

---

## 4. Cross-Model Adapter Table (Universal Portability)

Keep the 14-block design as your internal source of truth, then adapt the **output wrapper** to the user's target video model:

| Target Model | Optimal Duration | Native Multi-Ref Support | Optimal Format & Adaptation Rules |
|---|---|---|---|
| **Seedance 2.0** *(Higgsfield / Dreamina)* | `4–15s` *(ideal `8–12s`)* | Yes (`@Image1` / `@tag` multi-ref + video/audio refs) | Supports the full 14-block skeleton, timecoded `0.0–3.0s` beats, FOV-degree optics, controlled `HARD CUT` multi-shot, native lip-synced `AUDIO` with Voice Lock; has a 4K lane and a `genre` hint. Strip UI params (`16:9/21:9/1080p`) from prose. |
| **Seedance 2.5** *(Higgsfield / Dreamina)* | `4–30s` | Yes (up to 50 materials: 30 images / 10 videos / 10 audio) | `480p/720p/1080p` only (no 4K, no `genre`); four modes `t2v` / `omni_reference` / `video_edit` / `video_extension`. Use the 14-block skeleton as the source of truth, then hand deep 2.5 jobs (Extend chains, v2v, JSON/bracket dialects) to `seedance-2-5-director`. |
| **MAGI-2** *(Sand.ai)* | `4–30s` | Yes (up to 20 assets) | `1080p @ 25fps` only. Hand deep MAGI-2 jobs to `magi2-prompt-optimizer`. |
| **Kling 3.0 / Kling Omni** | `5–10s` *(multi-shot up to `15s`)* | Yes (Element/Subject refs in Omni; Start/End frame in standard) | If using **Custom Multi-Shot**, write per-shot blocks **without `0.0–3.0s` timecodes** (use Shot 1 / Shot 2 headers + shot durations in UI). Keep prompts under ~1,800 chars; prioritize spatial blocking, camera path, and 1–2 crisp actions per cut. |
| **Google Veo 3 / Veo 3.1** | `4–8s` *(extendable)* | Reference images / Start-End frame | Excels at natural physics, lighting, and native dialogue/SFX. Collapse rigid ALL-CAPS headers into **3–4 clean flowing paragraphs** (Visual Subject & Space → Beat-by-Beat Action & Camera → Lighting/Optics/Texture → Audio & Dialogue) while keeping FOV, landmark proximity, Eye Life, and `No background music, no subtitles`. |
| **OpenAI Sora 2** | `5–20s` | Image/Character cameo & storyboard keyframes | Responds cleanly to structured cinematic prose or storyboard beat cards. Keep each beat strictly `≤2–3` concrete actions; anchor physical gravity/contact explicitly to avoid floaty motion; state exact speaker + voice timbre in Audio block. |
| **Runway Gen-4 / Gen-4.5** | `5–10s` | Strongest as **Start-Frame I2V** (+ Character/Ref modes) | Use **Regime 2 (I2V)**: cut static appearance prose, focus 100% on camera trajectory, subject motion direction, micro-acting/eye life, and lighting/physics reaction. Keep to `400–900 chars`. |
| **Wan 2.2 / 2.5 & Vidu** | `5–10s` | Start/End Frame + Multi-Subject Ref (Vidu Q1/Q2 / Wan R2V) | Bind subject tags cleanly (`@主体1` or `Image 1`), simplify compound clauses into direct SVO sentences (`Subject + Action + Spatial Target`), enforce 1 primary camera move and explicit end-pose rest state. |
