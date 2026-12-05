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

## 2. Flexible Paradigm-First Architecture (3 Valid Delivery Shapes)

Do **not** force a rigid 14-block ALL-CAPS cage when a leaner structure fits the target model better. Choose the cleanest shape that satisfies all **9 Core Cinema Paradigms** (human behavior, physical common sense, scale accuracy, environment consistency, adequate action duration, before/after logic, fluent acting, motivated lighting/shadow, and subject-environment integration):

1. **Shape A — Timed Multi-Shot Sequence (`10–30s`, 2–5 cuts)**: Ideal for MAGI-2, Seedance 2.0/2.5, Kling Omni. Uses lean `FORMAT` → `ACTIVE REFERENCES` → `LOCATION MAP & AXIS` → `TIMELINE` (honest per-shot seconds + `HARD CUT`) → `LIGHTING & INTEGRATION` → `AUDIO` → `POSITIVE LOCKS`.
2. **Shape B — Structured 14-Block Engineering Contract**: Best for complex spatial blocking, multi-state transforms, or strict continuity handoffs.
3. **Shape C — Lean Cinematic Prose (3–4 flowing paragraphs)**: Best for Veo 3/3.1, Sora 2, or Runway I2V.

Include ONLY blocks relevant to the shot and regime. Keep `ACTIVE REFERENCES` to **1–2 crisp positive lines per asset** and avoid sprawling defensive prohibition walls (`严禁/绝不/never` lists) that dilute model attention and trigger pink-elephant artifacts. Do NOT duplicate UI-locked params (aspect ratio, resolution, fps, seed) unless driving a model-specific header.

### Action Duration Realism Budget & Dialogue-First Scaling
Never cram 4–5 fine-motor tasks into a 4-second beat, AND **never butcher natural colloquial speech or witty rhetorical comebacks (`反问句`) into robotic fragments just to keep a clip short**—when authentic spoken cadence requires longer lines, **extend the shot/clip duration** to give the line honest breath and rhythm:
| Action Complexity | Minimum Honest Duration | Example |
|---|---|---|
| Quick POV/OTS UI flash-insert | `1.0–1.8s` | Brief natural close-up flash of authentic chat text or thumb tapping WeChat `删除`, then cut back |
| Micro-reaction / glance / breath | `1.2–2.0s` | Eyes flick to phone, suppressed opportunistic smirk, or startled look back after shoulder pat |
| Single deliberate physical action | `2.5–4.5s` | Smoothly patting towel flat on floor mat; shifting snack bags to press cargo flap |
| Multi-step physical interaction | `4.5–6.5s` | Clamping flask under arm → tucking tag → reclaiming flask; or pressing flap + deleting message + shutting tailgate |
| Continuous multi-beat sequence | `8.0–15.0s+` *(across 2–4 cuts)* | Establishing wide → quiet physical comedy → deadpan two-shot with startled reaction |

### Bottom-Up Sub-Shot Duration Math & Compatibility Formula
When adding sub-shots (UI flash inserts, held-prop steps, reaction beats, longer lines), **never keep the old total duration fixed**. Compute every sub-shot bottom-up using human-experience coarse math:
- **Formula**: `T_shot ≥ max(T_physical, T_speech + 0.5s) + 0.3s cut settle`
- **Speech Coarse Rate (Anti-Compression Floor — Never Uniform Speed)**: Real acting shifts tempo naturally with emotion (slow drawl `~2.5–3.5`, normal talk `~3.5–4.8`, frantic panic/argument bursts `~5.5–6.8` ZH chars/s with pauses). Use `~3.5–4.2` ZH chars/s (`~2.2–2.6` EN words/s) strictly as a **duration-compatibility headroom floor** so added sub-shots never force physically impossible `>7.5` ZH chars/s (`>5.0` EN words/s) slurring.
- **Physical Coarse Floors**: UI flash insert `1.5–2.2s`; reaction/turn-back `1.2–2.0s`; single continuous action `3.0–4.5s`; heavy mechanical close + step + turn `2.5–3.5s` *(before adding speech)*; multi-pivot chained interaction + reaction `6.0–8.5s`.
- **Sum-First Compatibility Rule**: Sum all sub-shots bottom-up to derive the total clip duration. If the honest sum exceeds the model's safe single-clip envelope (or feels overcrowded with `≥5` cuts), split cleanly at a character/scene seam into 2 clips rather than shrinking sub-shots back down.

### Held-Object Permanence & Causal Reaction Loops
- **Held-Object Permanence**: If a character is holding an object (vacuum flask, phone, bag) and needs both hands—or their active hand—to perform a task, explicitly script **how they free the hand and reclaim it** (`clamps the silver flask securely under his right arm → reaches two fingers to tuck the collar tag → reclaims the flask into his hand`). Never let a held prop vanish mid-shot.
- **Causal Reaction Completion**: Whenever Character A physically touches, pats, or intervenes on Character B, always script Character B's **causal reaction beat** (`0.6–1.2s`: hands pause → eyes flick → startled look back over shoulder) before cutting away.

### Universal Motion Rule: `Start State → 1–2 Key Pivot State(s) → Settled End State`
Whether animating a **person, animal, or object/fluid**, never leave a blind jump between Start and End (which forces the model to hallucinate topology or vanish props), and never pad a 3–4s cut with 5+ trivial biomechanical micro-steps (which causes temporal smearing). Specify ONLY the **1–2 non-obvious intermediate pivot states** across these 4 triggers:
1. **Topology / Hand-State / Occlusion Pivot**: `clamps flask under armpit → frees fingers`; `slides snack pouches sideways → seats cargo flap`.
2. **Mechanical / Contact / Weight Pivot**: `tailgate swings on left hinge → compresses rubber seal`; `yak shifts weight onto front hooves → lowers head`.
3. **Behavioral / Psychological Pivot**: `hands freeze → eyes widen & flick sideways → head turns back in surprise`; `asymmetric smirk → snaps to neutral mask`.
4. **Trajectory / Fluid / UI Mid-State**: `exhaust pulses from rear pipe → curls in cold air → disperses rightward`; `thumb hovers over red 删除 → taps → bubble vanishes`.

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

3. **`GEO SPATIAL LAYOUT`** *(Pure Spatial Map — Copy Verbatim Across Every Shot in the Same Scene; see §2.5)*:
   - Zero characters, zero action.
   - Lock **BOTH World-Space physical geometry** (verified pixel-by-pixel against the `@loc_*` plate—never guessed) **AND Camera-Space screen projection** (`frame-LEFT / CENTER / frame-RIGHT`, `画面左/中/右`), meter distances, **180° Axis Rule**, and primary light source side. Keep exact `x %` percentages, `+Z/-Z`, and `Z1–Z3` in Stage 2.5/3.5 X-Sheets (new prompts use plain visual direction; the linter tolerates `<=6` legacy `x %` tokens for compatibility with accepted baselines such as V5).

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
   - **Key Pivot States, Not Blind Jumps or Long Wind-Up Chains**: Anchor Start State → 1–2 critical intermediate pivot states → Settled End State; avoid both blind Start→End gaps and 5+ trivial micro-step wind-ups.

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

## 2.5 5-Layer Spatial-Geometry, 3-State Direction Vector & L0–L3 Escalation Protocol (五层空间几何、三态方向矢量与 L0–L3 分级锁定协议)

A single global `GEO` paragraph is not enough for multi-shot vehicle, exterior, or reverse-angle sequences. Enforce all five layers before finalizing any multi-shot prompt:

1. **Layer 1 — World-Space vs Camera-Space Dual-Coordinate Lock (`世界物理坐标 ↔ 镜头画面坐标双轨锁定`)**:
   - **Separate Intrinsic Physical Side from Screen Side**: Always distinguish physical object orientation (LHD driver side = vehicle-LEFT, road heading left/right, architecture side, character left/right hand) from camera screen projection (`frame-LEFT / CENTER / frame-RIGHT`, `画面左/中/右`, `x %`), plus **Depth `Z` occlusion order** (foreground / midground / background) and **Elevation `Y`** (high bank vs lower ditch).
   - **Oncoming / Reverse-Angle Flip Rule (`迎面/反打左右翻转律`)**: When cutting from forward-looking/rear-follow (`顺行`) to oncoming/front-3/4 (`迎面`), World-LEFT and World-RIGHT mathematically flip on screen (`道路物理右侧泥草山坡 → 画面左侧 x 10%–45%`). Explicitly state BOTH physical side and screen side whenever camera orientation flips.
   - **Ref-Plate Ground-Truth Audit**: Inspect the actual `@loc_*` reference image pixel-by-pixel before writing `GEO`—never guess from memory which side of the road a slope, ditch, or building sits on.
   - **Ban Hand-to-Portal Conflation**: Never mix human handedness with vehicle/architectural sides (`右手后排车门` / `left-hand wall`); write `车辆右后门（画面右侧）`.
2. **Layer 2 — 180° Axis, Seating Matrix & 3-State Rigid-Body Direction Chain (`初始摆放朝向 → 运动/抛物线矢量 → 终态落位朝向`)**:
   - Lock the `180°` camera axis side, vehicle travel vector, overtaking pass side, and gaze target vector (`视线朝向画面左前3.5米主驾窗`).
   - For multi-character vehicles/interiors, lock an explicit **Seating Matrix** (`左前主驾 / 右前副驾 / 左后 / 右后`) and verify that any exterior boarding/door camera angle matches the boarding character's actual seat side.
   - **3-State Direction Chain**: For any moving vehicle, airborne projectile, or turning/stepping character, state **`Initial Pose & Orientation → Motion / Parabolic Trajectory Vector → Settled Final Pose & Orientation`** (e.g., `初始位于画面左上方五菱后斗 → 向画面右下方抛物线颠落 → 终态砸烂停留在画面中右大G引擎盖中右方`).
3. **Layer 3 — Portal, Hinge, Opening-State & Held-Prop Hand Lock**:
   - Every vehicle window, door, tailgate, or container interaction MUST specify: (a) exact physical portal side (`五菱车辆物理左侧主驾车窗`, `右后车门`, `左铰链尾门`), (b) hinge & swing vector (`铰链在画面左 x 32% → 向画面右侧锁扣甩关`), and (c) carry-over closed state of untouched adjacent portals (`左前主驾门保持关闭，仅车窗降下`), plus held-prop hand side (`左手全程单持不换手`).
4. **Layer 4 — Per-Cut Spatial Inheritance, Background Landmark Depth & Frustum Coverage (`>60°` 视锥校验)**:
   - Every exterior cut beyond Shot 1 in a multi-shot prompt (`≥2` cuts) MUST include a concise 1-clause spatial anchor: foreground subject screen zone (`画面左/右` or `x %`) + mandatory background architectural/terrain landmark depth layer (`背景右上方保留藏式石木民宿主楼外墙` / `左侧见谷侧泥埂、右侧见山侧泥草坡`) + carry-over portal/prop state.
   - **Frustum Coverage Check**: If a cut rotates `>60°` outside the `@loc_*` plate's visible frustum, supply a dedicated reverse-angle plate (`@loc_*_rev`) or `@kf_start` instead of asking text alone to hallucinate unseen 3D walls.
5. **Layer 5 — L0 → L1 → L2 → L3 Spatial Locking Escalation Ladder (`分级升级阶梯 · 白模可选非必须`)**:
   - **L0 (Light)**: Tight static close-ups / simple two-shots → basic `GEO` + `180°` axis.
   - **L1 (Standard Multi-Shot, ~65% shots)**: Layers 1–4 text dual-coordinates + 3-state direction chain + state/reverse refs.
   - **L2 (High-Risk Geometry Start Frame, ~15% shots)**: Complex multi-vehicle/multi-subject initial geometry or steep slope offsets (e.g., oncoming overtaking) → pre-lock initial pose, relative scale, and portal position in a static **`@kf_start`** image first, then drive motion in video.
   - **L3 (3D White-Model Previs, ~5% — OPTIONAL, NOT Mandatory)**: Only for extreme 3D multi-room one-takes, `180°–360°` continuous orbits, multi-vehicle cross-weaving, or after 3 failed geometry takes → route to Blender 1:1 metric white-model previs (`libtv-blender-live-action`).
6. **5 Hard Spatial-Topology Laws (`实测反推五大空间拓扑铁律 · 像素先验大于文字翻转`)**:
   - **Law A — Plate-Frustum Orientation Lock (`底图朝向匹配律 · 最高优先级`)**: Video diffusion models cannot mirror an opposite-facing `@loc_*` or `@int_*` reference image via text alone. Any exterior or interior cut rotating `>90°` (`-Z` oncoming or backward-looking cabin/door view) MUST bind a matching-orientation reverse plate (`@loc_*_rev` / `@int_*_rev`). **Law A strictly overrides Law B**: never delete a reverse/door plate needed by a visible entrance/exit.
   - **Law B — Same-Shot / Unlabelled Conflicting-Plate Exclusion (`单镜底图朝向互斥律`)**: NEVER attach two location plates with opposite terrain L/R topology inside the **same shot** or an unlabelled exterior terrain clip. Multi-shot architectural interiors with explicit per-shot view-switch cues (`北向南回望` / `反打`) may bind matching `+Z` and `-Z` plates across separate cuts (split the clip at the axis turn only if views bleed).
   - **Law C — Vehicle-Cabin Camera Look-Direction (`+Z / -Z`) × LHD Projection Law** *(Vehicle Cabin Shots ONLY — do not generalize to architectural rooms)*:
     - `+Z` (rear-to-front forward view): LHD driver & steering wheel = **Screen-LEFT**, passenger/rear-right = **Screen-RIGHT**.
     - `-Z` (front windshield backward-looking view showing faces): LHD driver & steering wheel = **Screen-RIGHT**, passenger/rear-right = **Screen-LEFT**. Never place an LHD driver on `画面左` or rear-right seat on `画面右` in a `-Z` cabin cut.
   - **Law D — Multi-Row Vehicle `Z1 / Z2 / Z3` Depth-Occlusion Proof** *(Vehicle Cabin Shots ONLY)*: Any rear-row close-up or two-row cabin shot MUST specify `Z1` foreground blurred front-row headrest/seatback occlusion + `Z2` sharp rear-row subject + `Z3` rear tailgate glass/D-pillar boundary directly behind the subject (zero extra seat row behind).
   - **Law E — Cross-Cut Spatial Topology & Continuous Orbit Audit (`跨镜空间拓扑三检`)**: Inspect all exterior/interior cuts side-by-side (doors/landmarks/walls L/R consistency), vehicle interior cuts (`+Z/-Z` LHD steering wheel), multi-row cuts (`Z1` + `Z3`), and any **continuous camera orbit (`>90°`)** that flips screen sides mid-shot (log Start→End landmarks along the X-Sheet camera path).
7. **Two-Layer Separation, One-Cut-One-Scale, Causal Acting Focus & Physical Pivots (`设计校验层 vs 提示词表达层`)**:
   - **Two-Layer Separation**: Keep `+Z/-Z`, `Z1/Z2/Z3`, `x %`, and `180°` math inside the **Stage 2.5 `asset-manifest.json` & Stage 3.5 X-Sheet** (`F-COORD-JARGON-LEAK` warns if `+Z/-Z` or `Z1/Z2/Z3` leaks into the final video prompt). In the final prompt, translate them into **plain visual direction** (`从前风挡向车内回拍，主驾在画面右侧`, `前景虚化前排头枕、身后紧贴尾门玻璃`) and avoid pasted checklist clichés (`F-BOILERPLATE-NOISE`).
   - **Causal Acting Over Micro-Reaction Checklists**: Target **1 main physical beat + 1 decisive causal reaction per cut** rather than packing 10 concurrent micro-instructions; explicitly state **when a dialogue partner moves, the speaker's gaze and torso track to the new position** (preventing talking to empty air). When compressing prompts, cut abstract clichés—**never delete `Start→Pivot→End` contact/hand-transfer/release pivots**.
   - **One Cut = One Scale (`F-MIXED-SHOT-SCALE`)**: Never blend incompatible scales inside one cut (`中近景接手机微距` / `微距稳拉至中景`); split into a dedicated `1.5–3.0s` UI/macro hard-cut insert and a separate medium/portrait cut.
   - **Anti-Static-Box Coverage Variety (`F-INTERCLIP-STATIC-BOX`, `F-DUPLICATE-STATIC-CUT`)**: Never lock `>=3` consecutive clips or adjacent sub-shots on the same static frontal interior framing; vary OTS, side profiles, and close-up cutaways.
   - **Dynamic Onset Keyframe (`F-STATIC-TREADMILL`)**: Any L2 `@kf_start` for overtaking, chasing, or passing MUST depict the *kinetic onset* (`1.5–2` lengths behind angled forward) rather than a mid-climax side-by-side standoff.
   - **Cast-Occupancy & Post-Impact State Persistence (`F-CAST-GHOST`, `F-STATE-SNAPBACK`)**: Lock a permanent per-scene Seating Matrix so passengers never vanish; carry post-impact vehicle tilt (`~20°` verified against exterior horizon vs roof beam—never `0°` flat!) and mud-streaked glass directly into the following interior cut.
   - **High-Physics Split Cap**: Split `≥3` heavy rigid-body physics events into lean `10–18s` clips rather than cramming into `28s`.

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
