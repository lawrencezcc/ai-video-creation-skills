# 03 — Audio Layers, Omni-Reference Boundaries & Keyframe Transitions

---

## 1. The 4-Layer Audio Rule (`[T1·官方]` `[T2·热门原词]`)

**Never leave the audio section blank**—omitting sound cues causes MAGI-2 to hallucinate generic piano or random SFX `[T1·官方]`. Rank simultaneous sounds strictly from loudest to softest:

| Audio Layer | Production Rule | Anti-Pattern to Avoid |
|---|---|---|
| **1. Dialogue** | Name speaker + **concrete addressee, eye-line & distance projection** + natural colloquial cadence (extend clip duration rather than clipping rhetorical comebacks) + `"exact verbatim quote in target language"` + `lips remain still outside spoken lines` `[T1·官方]` | Indirect summary or aimless shouting without a listener |
| **2. Voiceover** | Explicitly mark `off-screen voiceover / 画外音` AND lock `on-screen characters keep lips completely closed` `[T1·官方]` | Writing voiceover like dialogue so characters mouth the narration |
| **3. Foley** | `Source + contact surface + exact timestamp` (e.g., `3.6s solid glass base tap onto matte acrylic`) `[T1·官方]` | Vague `"realistic sound effects"` |
| **4. Ambience** | Concrete spatial bed (`rain tapping glass, refrigerator hum, distant traffic`); for empty scenic shots add `no foley close to camera` `[T1·官方]` | Vague `"atmospheric background sound"` |
| **5. Music** | Instrument + genre + mood + BPM (declare globally at top across cuts so music does not restart per cut), OR `no music` `[T1·官方]` | Vague `"cinematic score"` |
| **6. True Mute** | Must turn OFF `generateAudio` / `audio: false` in API/UI `[T1·官方]` | Relying on `"no sound"` text alone |

- **Accent-Word Micro-Expression Anchoring** `[T2·热门原词]`: Bind subtle facial shifts to exact timestamps and stressed words inside dialogue (e.g., `At 7.2s on the stressed word "killed", his slight smile freezes and lower lip relaxes`), yielding noticeably sharper acting control.
- **Voiceover Cut-Off & Comedic Silence Windows**: Always bind exact `start–end` timestamps to off-screen voiceover so it **ends cleanly 0.3–0.5s before** a silent visual-comedy cut—never let a long VO track trample Foley and deadpan physical acting.

---

## 2. Omni-Reference Boundaries (`≤10 Images + ≤5 Videos + ≤5 Audio ≤ 20` `[T1·官方]`)

Every uploaded reference must have **1–2 concise positive lines** declaring its job and key exclusion (avoid sprawling `严禁/绝不` walls). **Consistency & accuracy come first—never skimp on reference image count** within MAGI-2's 10-image / 20-asset quota:

1. **Multi-Angle Character Refs & Detachable-Prop Hygiene**:
   - `Image 1 locks identity and wardrobe ONLY; exclude studio backdrop/pose.` Never bake toggleable props (sunglasses worn on/off, held phones, tucked tags) onto base character sheets, or they will clone into two copies. `[T1·官方]`
2. **Operational Vehicle/Container States & Small-Prop Scale Hygiene**:
   - Attach dedicated open-door / open-packed-trunk / snack-anchor plates whenever those states appear on screen.
   - For `<15cm` props (hangtags, badges, cards), attach a **human-scale-in-context** reference (e.g., resting at 4×7.5cm on a collar seam)—never an isolated full-frame macro that inflates 2–3×.
3. **Commercial `LABEL LOCK` vs Narrative UI Reading & Micro-Interaction Anchoring**:
   - Use `LABEL LOCK` for commercial bottle/packaging typography (`typography follows cylindrical glass curvature cleanly`). `[T1·官方]` `[T2·热门原词]`
   - For **narrative phone screens & documents**, **NEVER** write `"正面朝向镜头静止清晰显示"` (creates fake white-PPT billboards). Attach **authentic mundane mobile UI reading AND micro-interaction operation anchors** (e.g., WeChat long-press delete popup), verify **timeline information hygiene** (no future-plot spoilers), and show them via **brief `1.0–1.8s` natural POV/OTS close-up flash inserts** before cutting back to the actor's face.
4. **Video Motion / Camera Replication (Anti-Scene Copy)**:
   - `Video 1 is strictly a reference for camera trajectory, height, speed, and edit rhythm; DO NOT copy its road, trees, lighting, or color palette.` `[T1·官方]`
5. **Audio Reference BPM-to-Seconds Mapping**:
   - Convert music BPM into explicit timestamp beats inside `TIMELINE` (e.g., `96 BPM = 0.625s/beat: 0.0s, 0.625s, 1.25s... camera surges upward on 5.0s drum hit`), and declare `Use ONLY uploaded Audio 1; add no extra music or vocals.` `[T1·官方]`
6. **Character Voiceprint Audio (`@Audio N` / `{{Node a-xxxx}}`) — Voice-Design-First & Non-Blocking Dual-Layer Lock**:
   - By default, run **`音色生成 -> 文本生成音色` (`seed-audio-1.5` `text2voice`)** **FIRST** using pure positive 5-dimension acoustic casting (`age band + register/larynx placement + breathiness/micro-grain + close conversational warmth + pace`; 60–120 ZH chars; ZERO quoted dialogue, ZERO `[...]` brackets, ZERO `"混响/采样"`, ZERO negative `"不要播音腔"` triggers) and ear-audit via `read_file`—never substitute preset TTS voice cards. If the user opts out or `@Audio` is unavailable, skip without blocking and fall back to text `Voice Lock`.
   - **Platform Routing Pitfall (`MCP-First → Chrome DevTools Fallback`)**: Always **prioritize LibTV MCP first** (`get_model("seed-audio-1.5")` / `design_voice`). Currently `get_model("seed-audio-1.5")` omits `scene` (`additionalProperties: false`) and `create_node` hardcodes `scene="Text-to-Speech"` (Tab 1 `配音旁白`). Always verify `read_node` (`scene` must NOT be `"Text-to-Speech"`); **only when MCP does not expose `scene`**, fall back to Mac default Chrome (`chrome-devtools --autoConnect`) to switch the pre-staged `run=false` node to Tab 4 **`音色生成`** before generating. Never write literal celebrity names in Voice Lock / Voice Design prompts—translate to pure acoustic descriptors.
   - Attach ONLY the speaking characters in THIS clip (`≤2` voiceprint clips per run to avoid gateway stacked-audio limits) with: `inherit ONLY vocal timbre, pitch register, and resonance; exclude sample transcript words, neutral pace, and flat emotion.` Always keep the verbatim text `Voice Lock` inside `AUDIO` as reinforcement and non-blocking fallback.

---

## 3. Start+End Frame & Start-Frame-Only Rules (`[T1·官方]`)

- **Start + End Frame (No Ghostly Disappearance)**: Whenever a character visible in the start frame is absent in the end frame, you **must script a physical exit path and timestamp** (walking out frame-left/right, stepping through a doorway) so the model does not fade them out like a ghost.
- **Start Frame Only (`WHAT MOVES` / `WHAT STAYS STILL`)**: Split motion instructions into two explicit lists—`WHAT MOVES` (hair, cloth, eyes, slow push) vs `WHAT STAYS STILL` (architecture, horizon, locked props, non-speaking faces)—to prevent structural drift.
