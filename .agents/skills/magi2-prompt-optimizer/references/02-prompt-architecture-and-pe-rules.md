# 02 — Prompt Architecture, Sand.ai PE Rules & Duration Budgets

---

## 1. Short Single-Shot Formula: 6-Part + `POSITIVE LOCKS` (`4–10s`, ~60–150 Words) `[T1·官方]`

Always follow **Static Anchor → Dynamic Evolution → Sound & Locks** so identity and geography do not drift after 5 seconds:

1. **Subject**: 1 core subject + 2–3 immutable visual anchors (observable age tier, hairstyle, fabric/material, wardrobe color).
2. **Scene**: Specific location + foreground / midground / background depth; optionally pin horizontal screen bounds (e.g., `x 35% to 55%`).
3. **Action**: 1–2 continuous causal actions paced to the shot's seconds.
4. **Light**: Concrete source, direction, color temperature, and shadow ratio (ban empty hype adjectives like `"epic"` / `"atmospheric"`).
5. **Camera**: One shot size + one camera movement, **explicitly stating BOTH start and end framing** (e.g., `pushes in slowly to a close-up on the zipper pull`).
6. **Sound**: Quoted verbatim speech + surface-bound Foley + concrete ambience + specific music or `no music`.
7. **`POSITIVE LOCKS`**: Positive invariants locked at the end (`Firepit stays in right foreground, elder stays left of firepit, never mirrored; eyes never look at camera`).

---

## 2. Sand.ai Official Prompt Enhancement (PE) Core Principles `[T1·官方]`

Verified directly from `SandAI-org/MAGI-2-preview` (`inference/prompt_enhancement/`):

- **Dual-Layer Serialization**:
  - `Global Layer`: Immutable aesthetic baseline, lighting conditions, static entity registry (`objects_static`, `alive_subjects_static`), aspect ratio & duration.
  - `Dynamic Layer`: Chronological `timeline_segments` (`00:00.0-00:05.0`), camera delta, object state changes, causal physics, and `audio_event_timeline`.
- **I2V 3-Level Motion Director Fill** (`prompts/i2v.md`): Start frame is the absolute baseline—never alter past facts. Enrich strictly in motion, joint kinematics, fluid dynamics, and 3D camera extension (`Light` / `Medium` / `Strong` fill).
- **Positive Wording**: Convert negative bans into desired visible states (`"don't shake"` → `"fixed tripod head / static camera"`; `"don't change face"` → repeat identical descriptor). State exclusions as exact counts (`1 person visible, 0 cuts, 0 spoken lines`).
- **Constant Entity Naming**: Assign stable IDs (`Subject 1` / `Object 1` / `@Image 1` / `Calico Sous-Chef`) and keep the exact same ID even on tight hand inserts.
- **Minimum Physical Action Durations**:
  - Facial reaction / simple reveal: **`1.2–1.7s`**
  - Simple gesture / short object move: **`1.5–2.2s`**
  - Pick up, hand-off, jump, throw, turn, vehicle maneuver: **`2.0–3.5s`**
  - Legible in-frame text: hold nearly static facing camera for **`≥ 1.0s`**
- **Universal Motion Rule (`Start → 1–2 Key Pivot States → Settled End State`)**: Because of MAGI-2's Alignment Tax, never jump blindly from Start to End across a topology, occlusion, contact, or behavioral gap for a **human, animal, or object/fluid**—always anchor **1–2 non-obvious intermediate process states** (e.g., `clamp cup under arm → tuck tag → reclaim cup`; `yak lifts head, flares nostrils, shifts weight onto front hooves → steps forward`; `slide snack pouches aside → press carpet flap flush → drag tote over seam`; `exhaust pulses → curls in cold air → disperses rightward`). Cap at `1–2` critical pivots per beat to prevent 5+ micro-step temporal smearing.
- **Auto-Downgrade High-Risk Shots**: When facing `>2` interacting characters, fine finger work, glass/liquid refraction, fire/smoke, crowds, or sprinting, simplify to: **1 primary action + 1 active subject + static/steady side-tracking camera + deeper DOF + staggered sequential actions**.

---

## 3. Precision Multi-Shot & Long-Form (`10–30s`) Architecture `[T1·官方]` `[T2·热门原词]`

Timed multi-shot sequences (`2–5` hard cuts across `10–30s`) are a proven core strength of MAGI-2 (`T1-D`, `T1-E`, `T1-G`, `T2-B`)—**do NOT dogmatically split every scene into isolated 5–6s single shots**. Instead, enforce **honest per-shot action budgets, state-matched anchors, and lean positive direction**. Empirical measurements show MAGI-2 achieves **`0.03–0.16s` average timestamp cut accuracy** on explicit timecodes `[T2·热门原词]`.

### Industrial Multi-Shot Section Order (Flexible — Lean Prose or Dual-Layer)
1. **Specs Header**: Duration, aspect ratio (`16:9`), `1920x1080`, `25fps`, cut count or one-take, overall film look & lens feel.
2. **`ACTIVE REFERENCES` (Lean, Positive & Scoped)**: 1–2 crisp lines per `@Image N` / `{{Node ...}}` / `@Audio N` declaring what it locks AND explicit `exclude` bounds (`排除棚拍灰底/地面/院景`, `不作为首帧且排除构图机位`). Keep `1-Prop-1-Asset` (`M2-MULTIPROP-OVERLOAD`). Avoid 2,000-char `严禁/绝不` checklists.
3. **`LOCATION MAP & AXIS LOCK`**: Lock visible screen left/right positions, travel direction, and **subject-environment light integration** (keep `+Z/-Z`, `Z1/Z2/Z3`, and `x %` math inside X-Sheet/`asset-manifest.json`—do not leak engineering acronyms into the prompt).
4. **Timecoded `TIMELINE` (One-Cut-One-Scale & Honest Action Budget)**:
   - Format: `[00.0–04.5s] Shot N | Framing & Camera start->end | Action & Causal Result | Cut Type (Hard Cut)`
   - **One Cut = One Scale (`M2-MIXED-SHOT-SCALE`)**: Never mix `"中近景接手机微距"` or `"微距稳拉至中景"` inside one cut; give UI/macro inserts their own `1.5–3.0s` hard cut. Vary static frontal cabin angles (`M2-DUPLICATE-STATIC-CUT`).
   - **Main action/comedy shots `3.5–7.0s`** (`1` primary continuous physical beat, max `2` naturally linked actions if `≥5.5s`); **quick POV/OTS UI flash-inserts `1.5–2.2s`**; reaction/detail inserts **`1.2–3.0s`** `[T1·官方]`.
   - **Targeted Action, Addressed Dialogue & Dramatic Feedback Circuit (`给球—接球回弹闭环`)**: Give every prop interaction real tactile weight/intent; bind every spoken line to a concrete addressee & eye-line; and whenever Character A touches/intervenes on or addresses Character B (on-screen or off-screen), close the circuit with either (1) `0.6–1.2s` on-screen reaction, (2) off-screen muffled reply, (3) mechanical/environmental proxy feedback (e.g., brake lights flashing + impatient double-honk), or (4) active listening posture through the tail—never cutting on dead air.
   - **Subtext-Matched Micro-Expressions & Restrained Corneal Reflection**: Distinguish opportunistic smirks (`narrowed calculating eyes, asymmetric corner twitch`) from naive warmth, and keep corneal reflection subtle, off-center, and stated **once globally** in lighting (never repeat per shot, never use `bright/crisp/清亮/明亮/双眸骤睁`, and allow faint reflection in dim/backlit interiors to prevent glowing sci-fi eyes).
   - **Visual Restraint, Timeline Hygiene & Silent Comedy Timing**: End any preceding voiceover **before** a physical-comedy cut so Foley and silent acting get `2–4s` of clean breathing room; verify in-frame UI/dialogue never spoils unhappened future plot events.
   - **Hidden-Wipe One-Take Trick**: Pass a thick tree trunk, bridge pillar, corner wall, or passing truck across the foreground to mask seasonal, era, or lighting swaps cleanly on the exit frame `[T1·官方]` `[T2·热门原词]`.
5. **`PHYSICS & COMMON SENSE`**: Cloth/hair delay, liquid surface tension, gravity recoil, mechanical/anatomical accuracy (exhaust from rear tailpipe, LHD driver on vehicle-LEFT, open-container prerequisite before stowing items), **3D Ref-POV Alignment** (camera matches interior ref's native left/right orientation), and **Two-Hand Accounting** (`zero-transfer single-hand hold: flask stays in left hand while right hand acts`).
6. **4-Layer `AUDIO`**: See [03-audio-omni-ref-and-keyframes.md](./03-audio-omni-ref-and-keyframes.md).
7. **`POSITIVE LOCKS` / `连续性约束`**: Concise positive invariants (faces, outfits, prop scale, screen orientation, no watermarks/subtitles).

---

## 4. Duration Budgets, Bottom-Up Coarse-Math & Dialogue-First Scaling `[T1·官方]`

Never butcher colloquial lines or witty rhetorical comebacks (`反问句`) into robotic minimalist fragments just to fit a short clip, AND **never add sub-shots (UI flash inserts, pivot steps, reaction beats) without expanding total clip duration**:
- **Bottom-Up Formula**: `T_shot ≥ max(T_physical, T_speech + 0.5s) + 0.3s cut settle`
- **Speech Coarse Rate (Anti-Compression Floor — Never Uniform Speed)**: Real acting naturally varies tempo (slow drawl `~2.5–3.5`, normal talk `~3.5–4.8`, frantic panic/argument bursts `~5.5–6.8` ZH chars/s with pauses). Use `~3.5–4.2` ZH chars/s (`~2.2–2.6` EN words/s) strictly as a **duration-compatibility headroom floor** so added sub-shots never force physically impossible `>7.5` ZH chars/s (`>5.0` EN words/s) slurring.
- **Physical Coarse Floors**: UI flash insert `1.5–2.2s`; reaction/turn-back `1.2–2.0s`; single continuous action `3.0–4.5s`; heavy mechanical close + step + turn `2.5–3.5s` *(before adding speech)*; multi-pivot chained interaction + reaction `6.0–8.5s`.
- **Sum-First Split Rule**: Sum all sub-shots bottom-up to derive total duration (`4–30s`). If the honest sum exceeds `30s` or feels overcrowded, split cleanly at a character seam into 2 clips rather than compressing sub-shots.

| Clip Duration | Action Budget | Natural Dialogue Pacing Guideline | Camera Budget |
|---|---|---|---|
| **4–10s** | 1 continuous action (or 2 short cuts) | Natural short exchange (`~15–35` ZH chars / `10–22` EN words) | Static OR 1 slow move / 2 cuts |
| **10–15s** | 1–2 connected actions / 2–4 cuts | Natural multi-beat dialogue + reaction pauses (`~30–55` ZH chars / `20–35` EN words) | 1 steady move OR 2–4 timed hard cuts |
| **15–30s** | 3–5 stages / 3–6 cuts (incl. `1.0–1.8s` UI flash inserts) | Full colloquial lines & rhetorical comebacks with natural breath (`~50–110+` ZH chars) | 1 continuous long take OR `no_tc` / hard-cue multi-shot |

- **Default `no_tc` for Narrative Multi-Shot**: Keep exact per-shot second budgets in the Stage 3.5 X-Sheet, and write MAGI-2 narrative multi-shot prompts in **`no_tc` mode (numbered `镜头1 / 镜头2 / ...` + physical causality)** by default, using inline timestamps only for hard audio/lip-sync cues (never `>=16` micro-timestamps in one clip).
- **Cost-Saving Workflow**: Since MAGI-2 bills every run at 1080p (no 720p draft), always test new ideas at **4–6s** first to lock identity, lighting, and lip-sync before scaling to 15–30s. Change **one variable per iteration** (action OR lighting OR camera OR audio).
