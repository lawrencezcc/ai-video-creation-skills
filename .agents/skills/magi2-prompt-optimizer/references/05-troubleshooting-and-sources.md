# 05 — 10-Point Preflight Audit, Troubleshooting & Primary Sources

---

## 1. 10-Point Preflight Audit (Run Internally Before Output)

1. Negative wording converted to positive visible states (`no shaking` → `static tripod head`)? `[T1·官方]`
2. Every camera move specifies BOTH movement path AND final settled endpoint? `[T1·官方]`
3. Action density and dialogue word/char count fit the target duration budget? `[T1·官方]`
4. All spoken lines written verbatim in quotes in target language + non-speaking lips locked still? `[T1·官方]`
5. Voiceover explicitly marked `off-screen voiceover / 画外音` + `on-screen lips remain closed`? `[T1·官方]`
6. Audio section populated (Foley + ambience + music OR `no music`—never blank)? `[T1·官方]`
7. Multi-shot dialogue locks left/right screen coordinates (`never cross 180° axis`) and reuses identical entity IDs? `[T1·官方]` `[T2·热门原词]`
8. Known pitfalls avoided (no whip pans / ultra-high-speed blurs, no messy background signage, no stacked conflicting camera moves)? `[T1·官方]`
9. Disappearing subjects in Start+End transitions have explicit timed physical exits; Start-Frame-Only separates `WHAT MOVES` / `WHAT STAYS STILL`? `[T1·官方]`
10. Trailing `POSITIVE LOCKS` / `连续性约束` present? `[T1·官方]` `[T2·热门原词]`

---

## 2. Single-Variable Troubleshooting Matrix

Change **one variable per iteration** to isolate root causes cleanly:

| Symptom | Root Cause | Single-Variable Fix | Authority |
|---|---|---|---|
| Unwanted cheesy BGM or weird SFX | Audio section left blank | Add concrete ambience + `no music` (or disable `generateAudio` switch for pure silence) | `[T1·官方]` |
| Face / outfit drifts after 5s | Weak anchors or conflicting ref lighting | Use consistent-lighting multi-angle refs + lock 2–3 immutable traits + `POSITIVE LOCKS` | `[T1·官方]` |
| Character fades out like a ghost in Start+End | Start has person, End does not, no exit scripted | Add timed physical exit (walk through door, exit frame-left/right) | `[T1·官方]` |
| Camera spins out or limb mesh clips | Stacked camera moves or ultra-fast motion | Reduce to 1 shot size + 1 move + settled endpoint; slow motion to followable speed | `[T1·官方]` |
| Characters swap left/right across cuts | Missing screen coordinate lock | Pin horizontal bounds (`Subject A stays left x 25-38%, Subject B right x 58-70%, never mirrored`) | `[T1·官方]` |
| Reference backdrop/lighting bleeds in | Missing exclusion bounds | State in `ACTIVE REFERENCES` exactly what to ignore (backdrop, pedestal, lighting) | `[T1·官方]` |
| Character mouths the voiceover | Voiceover written like normal dialogue | Label `off-screen voiceover` + `on-screen character lips remain closed` | `[T1·官方]` |
| Wrong dialogue language or clipped line | Relied on auto-translate or over-packed words | Quote exact line in target language; cap 10–15s shots at `8–16` EN words / `15–30` ZH chars | `[T1·官方]` |
| Product label text warps/scrambles | No typography lock | Add `LABEL LOCK` spelling exact copy + font/placement + cylindrical perspective rule | `[T1·官方]` |
| Style morph leaves background photoreal | Morph described subject only | State `head, wardrobe, lighting, and far background morph on the same exact frame` | `[T2·热门原词]` |

---

## 3. Primary Source Index

- **`[T1·官方]` Sand.ai Official Blog (480B architecture, capabilities, alignment tax, demos)**: https://sand.ai/blog/magi-2/
- **`[T1·官方]` Sand.ai Official API Docs (limits, parts schema, PE/Audio switches)**: https://platform.sand.ai/docs/api-reference/
- **`[T1·官方]` Sand.ai Open-Source Repo & Official PE Pipeline**: https://github.com/SandAI-org/MAGI-2-preview
- **`[T1·官方]` Sand.ai PE Rule Analysis (FlyAIgh)**: https://www.flyaigh.com/blog/guide-magi-2-prompt-guide
- **`[T1·官方]` Runware Official Prompting Guide (6 exact 1080p pixel pairs, camera endpoint rule)**: https://runware.ai/docs/models/sandai-magi-2/guides/prompting
- **`[T1·官方]` Higgsfield Official Launch Guide & 6-Shot Skateboard Prompt**: https://higgsfield.ai/blog/higgsfield-magi-2
- **`[T1·官方]` Higgsfield 10 Official Demo Scripts Breakdown (XiaoHu.AI)**: https://xiaohu.ai/en/article/magi-2-prompt-guide/
- **`[T2·热门原词]` LibTV Deep Tests & Long Chinese Prompts (24-shot cat, 4-person diner, 6-material fall, paintings)**: https://www.163.com/dy/article/LCITR9O10556LD7I.html
- **`[T2·热门原词]` LibTV & X Production Prompts (30s Wuxia HUD, 8-scene anime fight, Mustang)**: https://www.163.com/dy/article/LCJAVSE30556FPPU.html
- **`[T2·热门原词]` Multi-Style Anime & Action Prompts (Anime crossover, Tokyo rooftop chase, 10-year call)**: https://www.163.com/dy/article/LCJ00CGM0556BJF1.html
- **`[T2·热门原词]` `[T3·反推]` Commercial Benchmarks & Cut-Timing Error Analysis**: https://www.163.com/dy/article/LCMC9HLN0511DPVD.html
- **`[T2·热门原词]` `[T3·反推]` Art Style & Multilingual Video Edits (Matisse/Magritte, 1917 one-take)**: https://www.163.com/dy/article/LCJ6UJJL05118O8G.html
