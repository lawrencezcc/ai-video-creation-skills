# 03 — Audio Layers, Omni-Reference Boundaries & Keyframe Transitions

---

## 1. The 4-Layer Audio Rule (`[T1·官方]` `[T2·热门原词]`)

**Never leave the audio section blank**—omitting sound cues causes MAGI-2 to hallucinate generic piano or random SFX `[T1·官方]`. Rank simultaneous sounds strictly from loudest to softest:

| Audio Layer | Production Rule | Anti-Pattern to Avoid |
|---|---|---|
| **1. Dialogue** | Name speaker + pace/pause/emotion/gaze + `"exact verbatim quote in target language"` + `lips remain still outside spoken lines` `[T1·官方]` | Indirect summary (`"He tells her the train is late"`) |
| **2. Voiceover** | Explicitly mark `off-screen voiceover / 画外音` AND lock `on-screen characters keep lips completely closed` `[T1·官方]` | Writing voiceover like dialogue so characters mouth the narration |
| **3. Foley** | `Source + contact surface + exact timestamp` (e.g., `3.6s solid glass base tap onto matte acrylic`) `[T1·官方]` | Vague `"realistic sound effects"` |
| **4. Ambience** | Concrete spatial bed (`rain tapping glass, refrigerator hum, distant traffic`); for empty scenic shots add `no foley close to camera` `[T1·官方]` | Vague `"atmospheric background sound"` |
| **5. Music** | Instrument + genre + mood + BPM (declare globally at top across cuts so music does not restart per cut), OR `no music` `[T1·官方]` | Vague `"cinematic score"` |
| **6. True Mute** | Must turn OFF `generateAudio` / `audio: false` in API/UI `[T1·官方]` | Relying on `"no sound"` text alone |

- **Accent-Word Micro-Expression Anchoring** `[T2·热门原词]`: Bind subtle facial shifts to exact timestamps and stressed words inside dialogue (e.g., `At 7.2s on the stressed word "killed", his slight smile freezes and lower lip relaxes`), yielding noticeably sharper acting control.

---

## 2. Omni-Reference Boundaries (`≤10 Images + ≤5 Videos + ≤5 Audio ≤ 20` `[T1·官方]`)

Every uploaded reference must have **one assigned job AND explicit anti-leakage exclusions**:

1. **Multi-Angle Character Refs**:
   - `Image 1 locks front face; Image 2 locks 3/4 profile & hair; Image 3 locks outfit; Image 4 locks body build. Reference images lock character identity ONLY and do not dictate lighting, location, or camera angle.` `[T1·官方]`
2. **Commercial Product Replacement + `LABEL LOCK`**:
   - Explicitly exclude the reference image's stand/backdrop (`Images 1–3 define ONLY the bottle silhouette and label; replace the stone pedestal and beige backdrop with a deep navy acrylic set`).
   - Add a dedicated **`LABEL LOCK`** block spelling out exact brand/product copy, font weight, placement, and perspective warp rules (`typography follows cylindrical glass curvature cleanly without garbling`). `[T1·官方]` `[T2·热门原词]`
3. **Video Motion / Camera Replication (Anti-Scene Copy)**:
   - `Video 1 is strictly a reference for camera trajectory, height, speed, and edit rhythm; DO NOT copy its road, trees, lighting, or color palette.` `[T1·官方]`
4. **Audio Reference BPM-to-Seconds Mapping**:
   - Convert music BPM into explicit timestamp beats inside `TIMELINE` (e.g., `96 BPM = 0.625s/beat: 0.0s, 0.625s, 1.25s... camera surges upward on 5.0s drum hit`), and declare `Use ONLY uploaded Audio 1; add no extra music or vocals.` `[T1·官方]`

---

## 3. Start+End Frame & Start-Frame-Only Rules (`[T1·官方]`)

- **Start + End Frame (No Ghostly Disappearance)**: Whenever a character visible in the start frame is absent in the end frame, you **must script a physical exit path and timestamp** (walking out frame-left/right, stepping through a doorway) so the model does not fade them out like a ghost.
- **Start Frame Only (`WHAT MOVES` / `WHAT STAYS STILL`)**: Split motion instructions into two explicit lists—`WHAT MOVES` (hair, cloth, eyes, slow push) vs `WHAT STAYS STILL` (architecture, horizon, locked props, non-speaking faces)—to prevent structural drift.
