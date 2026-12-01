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
- **Auto-Downgrade High-Risk Shots**: When facing `>2` interacting characters, fine finger work, glass/liquid refraction, fire/smoke, crowds, or sprinting, simplify to: **1 primary action + 1 active subject + static/steady side-tracking camera + deeper DOF + staggered sequential actions**.

---

## 3. Precision Long-Form (`10–30s`) Architecture `[T1·官方]` `[T2·热门原词]`

For clips `>15s`, choose ONE: **Timed Hard-Cut Shot List** OR **Single Take with Foreground Occlusion Hidden Wipes**. Empirical measurements show MAGI-2 achieves **`0.03–0.16s` average timestamp cut accuracy** on explicit timecodes `[T2·热门原词]`.

### Industrial Long-Form Section Order `[T2·热门原词]`
1. **Specs Header**: Duration, aspect ratio, `25fps`, cut count or one-take, overall film look & lens feel.
2. **`ACTIVE REFERENCES`**: Bind `@Image N` / `@Video N` / `@Audio N` roles and explicit exclusions.
3. **`LOCATION MAP & AXIS LOCK`**: Lock left/right positions (never cross the 180° axis), travel direction (e.g., always left-to-right), and dynamic front-vs-backlight logic as orientation changes.
4. **Timecoded `TIMELINE`**:
   - Format: `[00.0–03.5s] Shot N | Framing & Camera | Action & Causal Result | Exact Event Anchor (e.g., 【精确事件①：02.4s】) | Cut Type (Hard Cut / Action Match)`
   - **Main shots `≥ 3.0s`**; macro insert shots **`1.0–1.5s`** `[T1·官方]`.
   - **Hidden-Wipe One-Take Trick**: Pass a thick tree trunk, bridge pillar, corner wall, or passing truck across the foreground to mask seasonal, era, or lighting swaps cleanly on the exit frame `[T1·官方]` `[T2·热门原词]`.
5. **`PHYSICS`**: Cloth/hair delay, liquid surface tension, glass refraction, gravity recoil.
6. **4-Layer `AUDIO`**: See [03-audio-omni-ref-and-keyframes.md](./03-audio-omni-ref-and-keyframes.md).
7. **`POSITIVE LOCKS` / `连续性约束`**: Re-lock faces, outfits, prop continuity, screen orientation, no watermarks/unrequested subtitles.

---

## 4. Duration Budgets & Low-Cost Iteration `[T1·官方]`

| Clip Duration | Action Budget | Dialogue Budget | Camera Budget |
|---|---|---|---|
| **4–10s** | 1 continuous action | `≤10` EN words / `≤15` ZH chars | Static OR 1 slow move |
| **10–15s** | 1–2 connected actions | `8–16` EN words / `15–30` ZH chars | 1 steady move OR 2–5 timed hard cuts |
| **15–30s** | 3–4 stages (or dense micro-cuts) | `15–40` EN words / `30–80` ZH chars | 1 continuous long take OR timed multi-shot |

- **Cost-Saving Workflow**: Since MAGI-2 bills every run at 1080p (no 720p draft), always test new ideas at **4–6s** first to lock identity, lighting, and lip-sync before scaling to 15–30s. Change **one variable per iteration** (action OR lighting OR camera OR audio).
