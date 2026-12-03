# MAGI-2 Output Package & Prompt Skeletons

---

## 1. Standardized Deliverable Format (Step 5 Output)

```markdown
### 1. 推荐生成配置
`模式: [T2V / Start Frame / Start+End Frame / Omni-Reference / Video Edit]` · `时长: [4–30s]` · `画幅像素: [16:9 1920×1080 等]` · `Audio开关: [ON / OFF]` · `PE开关: [OFF]` · `参考槽位: [无 / @Image 1=主体...]`

### 2. MAGI-2 生产级提示词
```text
[单一干净代码块，可直接复制至 MAGI-2 / LibTV / Runware / Higgsfield]
```

### 3. 关键优化点与权威依据
- **[T1·官方]** ...
- **[T2·热门原词]** ...
- **低成本试片建议**：首次验证建议先跑 `5s` 确认主体光影与口型，确认后再扩展至目标时长，每次仅调整单一变量。
```

---

## 2. Skeleton A — 6-Part + `POSITIVE LOCKS` (`4–10s` Single Shot)

```text
Subject: [1 core subject + 2–3 immutable anchors: build, hair, wardrobe color/material].
Scene: [Concrete setting + foreground/midground/background depth + horizontal bounds e.g. x 35% to 55%].
Action: [1–2 continuous causal actions timed to shot seconds].
Light: [Primary source, direction, color temperature, shadow ratio].
Camera: [Single shot size + single movement explicitly stating start framing AND settled endpoint].
Sound: [Quoted verbatim dialogue in target language (lips still outside lines) + surface-bound Foley with timestamps + concrete ambience + specific music or no music].
POSITIVE LOCKS: [Screen side invariants, never mirrored, eyes never look at camera unless requested, zero unrequested subtitles].
```

---

## 3. Skeleton B — Dual-Layer Timed Long Form (`10–30s` / Multi-Ref)

```text
FORMAT: [Duration]s, [Aspect Ratio], 25fps, [single continuous take / controlled sequence with N exact hard cuts]. [Overall cinematography & lens feel].

ACTIVE REFERENCES:
- @Image 1 / {{Node ...}}: [1–2 concise positive lines: what it locks + brief studio/angle exclusion].
- @Audio 1 / {{Node ...}}: [Character dry neutral voiceprint (inherit vocal timbre/pitch/resonance ONLY; exclude sample words & neutral pace) OR BPM beat grid].

LOCATION MAP & AXIS LOCK:
- [Subject/Anchor A fixed at frame-LEFT x 25–38%; Subject/Anchor B fixed at frame-RIGHT x 58–70%].
- [180° axis side + consistent front-vs-backlight rule].

LIGHTING & INTEGRATION:
- [Single motivated light source + shadow-side camera + explicit rim light wrap, shared shadow floor, boot/body contact shadows, shared cold air/haze, and **subtle off-center corneal reflection matching actual light intensity (stated once here only, never repeated per shot or forced bright in dim/backlit scenes)**].

TIMELINE:
- [00.0–04.5s] Shot 1 | [Framing & Camera start->end] | [Start State → 1–2 Key Pivot State(s) → Settled End State (targeted tactile intent, held-prop permanence `clamp/act/reclaim`, `1.0–1.8s` UI flash insert if needed, receiver's startled reaction beat)] | [Hard Cut].
- [04.5–09.0s] Shot 2 | ...

PHYSICS: [Cloth/hair inertia, liquid surface tension, glass refraction, weight recoil].

AUDIO:
- Dialogue / Voiceover: [Speaker + **concrete addressee & distance projection** + natural colloquial `"verbatim quote"` (extend clip duration if needed) + non-speaking lips still / off-screen lips closed].
- Foley: [Source + contact material + timestamp].
- Ambience: [Concrete spatial noise floor].
- Music: [Global instrument/BPM across cuts OR no music].

POSITIVE LOCKS: [Immutable character/prop traits, spatial orientation locked, zero watermarks or unrequested subtitles].
```

---

## 4. Skeleton C — Start Frame Only (`WHAT MOVES` / `WHAT STAYS STILL`)

```text
BASE IMAGE: Preserve the exact composition, lighting, wardrobe, and color palette of the uploaded start frame.
WHAT MOVES: [List ONLY elements allowed to animate: coat hem in wind, blinking eyes, slow 5-second dolly-in settling on medium close-up].
WHAT STAYS STILL: [List elements locked stationary: stone archway, background mountain skyline, tabletop props, silent bystander lips].
AUDIO: [Concrete ambience + surface Foley + no music].
POSITIVE LOCKS: Smooth 25fps motion, consistent identity and geometry from start frame, zero camera shake.
```
