# 05 — 14-Point Cinema & Paradigm Audit, Troubleshooting & Primary Sources

---

## 1. 14-Point Preflight Audit (Run Internally Before Output)

1. Positive choreography over defensive negative bloat (`static tripod head` instead of `严禁/绝不/don't` checklists)? `[T1·官方]`
2. Every camera move specifies BOTH movement path AND final settled endpoint? `[T1·官方]`
3. **Bottom-Up Sub-Shot Duration & Speech-Rate Compatibility**: Every sub-shot satisfies `T_shot ≥ max(T_physical, T_speech + 0.5s) + 0.3s` (never forcing uniform speech speed—emotional pauses and urgent `5.5–6.8` ZH chars/s bursts are fine, while blocking impossible `>7.5` chars/s compression), timestamps are contiguous and sum to the declared duration (`4–30s`), and `1.5–2.2s` is given to UI flash inserts? `[T1·官方]`
4. All spoken lines written verbatim in quotes in target language + **concrete addressee, eye-line & distance projection** + non-speaking lips locked still? `[T1·官方]`
5. Voiceover explicitly marked `off-screen voiceover / 画外音`, `on-screen lips remain closed`, AND **ended cleanly before silent comedy cuts**? `[T1·官方]`
6. Audio section populated (Foley + ambience + music OR `no music`—never blank)? `[T1·官方]`
7. Multi-shot sequences lock World-vs-Camera dual coordinates (`frame-LEFT/RIGHT` / `x %` + oncoming L/R flip, `never cross 180° axis`), match exterior door/camera side to boarding seat side, pin exact portal/hinge side, preserve background landmark depth layers across exterior cuts, and reuse identical entity IDs? `[T1·官方]` `[T2·热门原词]`
8. Known pitfalls avoided (no whip pans / ultra-high-speed blurs, no messy background signage, no stacked conflicting camera moves)? `[T1·官方]`
9. Disappearing subjects in Start+End transitions have explicit timed physical exits; Start-Frame-Only separates `WHAT MOVES` / `WHAT STAYS STILL`? `[T1·官方]`
10. **Targeted Acting, Subtext, Corneal Catchlights & Anti-Billboard**: `1.0–1.8s` natural UI flash inserts (zero `"正面朝向镜头静止清晰显示"`), subtext-matched smiles, **causal reaction beats** after physical touch, and **subtle off-center corneal reflection stated once globally (zero bright/per-shot stacking or sci-fi eye glow)**?
11. **Physical Common Sense, Start→Pivot→End Motion, Held-Prop Permanence & Timeline Logic**: Non-trivial human/animal/object motions anchor **1–2 key intermediate pivot states** between Start and End (without 5+ trivial micro-steps); exhaust exits rear tailpipe, legs stay in own footwell, **held items explicitly clamped/reclaimed** (never vanish), and **UI/dialogue free of future-plot spoilers**?
12. **No Ref-Count Rationing & Complete State Anchors**: Use up to all 10 image slots for small `<15cm` scale-in-context props, open/packed trunks, UI reading + **UI operation states** (e.g., WeChat delete popup), and clean base sheets?
13. **Subject-Environment Integration**: Explicit light wrap / rim bleed, shared shadow floor, contact shadows, and matched atmospheric air/haze?
14. Trailing `POSITIVE LOCKS` / `连续性约束` present? `[T1·官方]` `[T2·热门原词]`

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
| Wrong dialogue language or clipped line | Relied on auto-translate or squeezed long line into short clip | Quote exact colloquial line in target language; **budget ~3.5–4.5 ZH chars/s and extend clip duration (up to 30s) for necessary comebacks** | `[T1·官方]` |
| Product label text warps/scrambles | No typography lock | Add `LABEL LOCK` spelling exact copy + font/placement + cylindrical perspective rule | `[T1·官方]` |
| Style morph leaves background photoreal | Morph described subject only | State `head, wardrobe, lighting, and far background morph on the same exact frame` | `[T2·热门原词]` |
| Small prop (`<15cm`) inflates 2–3× | Isolated macro ref fed directly to video | Replace with human-scale-in-context reference sheet (`4×7.5cm` on collar seam) | `[T2·热门原词]` |
| Removable prop clones (2 sunglasses) | Toggle-prop baked onto base character sheet | Surgically remove prop from base `@char` sheet; keep only in prop/wearing-state ref | `[T2·热门原词]` |
| Subject looks "Photoshopped" onto scene | Studio flat lighting not bridged to location | Add light wrap/rim bleed, shared shadow floor, boot contact shadows, and cold air/haze | `[T1·官方]` |
| Fake white-PPT phone screen / billboard gag | `"正面朝向镜头静止清晰显示"` directive | Attach authentic dense mobile UI ref and film at natural 30° chest-height reading angle | `[T2·热门原词]` |
| Open trunk/door looks empty or hallucinated | Closed exterior 3-view used for open-state shot | Generate dedicated open-door threshold & loaded/packed trunk state anchor plates | `[T2·热门原词]` |
| VO stomps silent physical-comedy cut | Long audio clip runs past intended cut | End VO timestamp `0.3–0.5s` before the cut; leave clean Foley & silence window | `[T1·官方]` |
| LibTV `INVALID_ARGUMENT` on multi-ref | Stacked `≥3` long audio clips on long gateway run | **Never skimp on visual reference accuracy**; trim or split only redundant long *audio* clips if gateway rejects | `[T2·热门原词]` |
| Held prop (cup/phone) vanishes or clones into 2 copies | Baked-in prop on character sheet or unnecessary hand-to-hand transfer | Purge held props from ALL lead & supporting character sheets, and use **zero-transfer single-hand hold** (`flask stays in left hand while right hand acts`) | `[T2·热门原词]` |
| No reaction after shoulder pat, touch, or addressed line | Receiver frozen or off-screen addressee leaves dead air | Close the Dramatic Feedback Circuit: add `0.6–1.2s` on-screen reaction, off-screen muffled reply, mechanical proxy (brake lights + double-honk), or active listening posture through the tail | `[T1·官方]` |
| Phone text unreadable or delete skipped | Missing UI operation anchor or no close-up beat | Attach dedicated UI operation anchor (`delete popup`) + script a `1.0–1.8s` natural POV/OTS flash insert | `[T2·热门原词]` |
| Dead eyes, naive wrong smile, or aimless shout | Missing catchlights, subtext cues, or addressee | Add ONE global subtle off-center natural eye reflection, asymmetric shrewd-smirk cues, and concrete addressee + eye-line/distance | `[T1·官方]` |
| Sci-fi glowing eyes / oversized white dots centered in pupils (`F-SCIFI-EYES`) | Catchlights repeated per shot, bilingual duplication (`眼神光（corneal catchlights）`), `bright/crisp/清亮/明亮` cues, or paired with wide-eyed staring (`双眸骤睁`) on backlit/long holds | State subtle off-center corneal reflection ONCE globally; strip per-shot repeats, glow adjectives, and wide-eyed triggers; allow faint/near-matte eyes in overcast or backlit scenes | `[T2·实测]` |
| Seat swap, closed-container clipping, or fake UI/garment physics | Camera POV fights interior ref, missing open-container state, or unresearched UX/anatomy | Run **3D Ref-POV Alignment** (match interior ref's native L/R angle), verify **open-container prerequisite**, do **real-world UX/mechanics pre-research**, and insert **1–2 key intermediate pivot states** | `[T1·官方]` `[T2·热门原词]` |
| Rushed/chipmunk speech, limb warping, or clipping after adding sub-shots | Sub-shots compressed into original short duration | Compute each sub-shot bottom-up (`T_physical` + ZH `~3.8 chars/s` + `0.3s` margin), extend total clip duration (up to 30s) or split into 2 clips | `[T1·官方]` |
| Flat texture, muddy faces, or patch-accumulation bloat | Stacked patches `>2200` ZH / `>6200` chars + `"wraps evenly across faces"` flat wash | Refactor lean (`~900–1800` ZH chars), drop obsolete constraints, and restore directional side/rim light + shadow-side depth | `[T1·官方]` `[T2·热门原词]` |
| Long VO pulls phantom lip twitch on static front face | `>4s` VO paired with static front-facing medium/wide shot | Stage VO over 2/3 back-profile, side silhouette, or active physical business | `[T1·官方]` |
| Interior leg clipping across center console | Impossible X-ray low-angle camera across high G-Class console | Verify 3D sightline occlusion first; cut redundant seated-feet inserts | `[T1·官方]` |
| Invented UI overlay floats outside phone bezel | Floating banner added on top of full-screen UI ref | Remove conflicting overlay directive; show only the clean authentic UI ref | `[T2·热门原词]` |
| Exaggerated wide-eyed grin / theatrical fist-pump | Superlative emotion wording (`barely contain / eyes shine wide`) | Use restrained micro-cues (`pressed lips, slight asymmetric mouth-corner lift`) and tight `29°` close-up | `[T1·官方]` |
| Distant cab/room reply sounds like near-field studio VO | Generic `muffled voice` without acoustic distance attenuation | Specify `6–8dB` lower volume than foreground speech + cab/window high-frequency muffle + outdoor distance decay | `[T1·官方]` |
| Sub-shot timeline has gap, overlap, or sum ≠ duration (`M2-CHRONO-TIMELINE`) | Edited timestamps without bottom-up contiguous partition check | Make sub-shot intervals strictly contiguous `[t0–t1], [t1–t2], ..., [t_{k-1}–T]` summing to declared `T` | `[T1·官方]` |
| Foley/SFX timestamp misfiled in wrong audio block or > `T` (`M2-CHRONO-AUDIO-RANGE`) | Grouped `04.5s` unlock sound inside `13.5–25.0s` audio text | File every timestamp inside its owning audio window (`01.0–13.5s` vs `13.5–25.0s`) and align 1:1 with X-Sheet | `[T1·官方]` |
| `{{Node ...}}` / `@TAG` swapped or mismatched vs Asset Bible (`M2-REF-ID-MISMATCH`) | Stale memory or swapped character/vehicle/UI IDs | Cross-verify EVERY Node ID & `@TAG` verbatim against the project Asset Bible before linting/rendering | `[T2·热门原词]` |
| Missing `GEO` / `180°` axis / screen coords (`M2-GEO-MISSING-AXIS`) | Multi-shot prompt omits `GEO` or `frame-LEFT/RIGHT` / `x %` zones | Add World-vs-Camera `GEO` block locking `180°` axis and screen-side `x %` bounds | `[T1·官方]` |
| Door/seat L/R contradiction, hand-portal conflation, or slope L/R flip (`M2-SPATIAL-SIDE-CONFLICT`) | Unaudited `@loc_*` plate, `左手/右手` used for car door, or camera/door side contradicts seat side | Audit `@loc_*` plate ground truth; align exterior door side to boarding seat side and separate handedness from vehicle side | `[T2·实测]` |
| Bare `探出车窗` / `拉开车门` without side or hinge (`M2-SPATIAL-PORTAL-VAGUE`) | Unanchored portal action causes driver to emerge from roof or mirrored door swing | Pin exact vehicle portal side (`五菱物理左侧主驾车窗`), hinge/swing vector, and screen-facing direction | `[T2·实测]` |
| Exterior cut drops background landmark or door state (`M2-SPATIAL-LANDMARK-DROP`) | Background building vanishes into bare hillside or adjacent door pops open | Re-anchor foreground screen zone + background architectural/terrain landmark + closed adjacent portal state in every exterior cut | `[T2·实测]` |
| Projectile/overtaking lacks trajectory vector (`M2-DIR-VECTOR-MISSING`) | Bare `颠落/砸在/强超` without `Initial → Trajectory → Final` direction vector | State screen/parabolic trajectory (`从画面左上方五菱后斗向画面右下方抛物线颠落`) | `[T2·实测]` |
| Co-frame vehicles/animals/props lack relative scale anchor (`M2-SCALE-UNANCHORED`) | Model normalizes multi-ref scales or inflates medium props/vehicles | Anchor visible-part fraction (`约与大灯直径相当，窄于引擎盖1/6` / `窄约四分之一`) + attach `@scale_hero_lineup` or `@kf_start` | `[T2·实测]` |
| `-Z` backward cabin puts LHD driver/wheel on screen-left (`M2-SPATIAL-CABIN-MIRROR`) | Forward `+Z` coords applied to `-Z` windshield backward shot | In `-Z` backward cabin shots, lock LHD driver & steering wheel on **screen-RIGHT** and rear-right seat on **screen-LEFT**, paired with `@int_*_rev` | `[T2·实测]` |
| Rear-row close-up collapses into front row (`M2-SPATIAL-ROW-COLLAPSE`) | Missing `Z1` foreground seatback occlusion and `Z3` rear glass boundary | Explicitly script `Z1` blurred front headrest/seatback + `Z2` rear subject + `Z3` rear tailgate glass directly behind | `[T2·实测]` |
| Conflicting `+Z` and `-Z` terrain plates in one clip (`M2-SPATIAL-PLATE-CONFLICT`) | Opposite-facing `@loc` plates cause mountains/buildings to teleport across cuts | Purge opposite-facing `@loc` plate and bind ONLY matching `@loc_*_rev` | `[T2·实测]` |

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
