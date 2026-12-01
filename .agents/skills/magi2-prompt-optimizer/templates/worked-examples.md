# MAGI-2 Worked Examples (Production-Ready)

---

## Example 1 — 8s `16:9` T2V Realistic Dialogue + Spatial Anti-Mirror Lock (`T1-A`)

### 1. 推荐生成配置
`模式: T2V` · `时长: 8s` · `画幅像素: 16:9 (1920×1080 @ 25fps)` · `Audio开关: ON` · `PE开关: OFF` · `参考槽位: 无`

### 2. MAGI-2 生产级提示词
```text
Subject: Subject 1 is a weathered adult harbor mechanic in a faded navy oilskin jacket with salt-stained cuffs and short grey-streaked hair; Subject 2 is a lean young-adult courier in a matte olive canvas parka holding a leather satchel.
Scene: Narrow wooden pier beside a foggy harbor at dawn; coiled mooring rope rests in the right foreground, weathered timber planks form the midground, and blurred steel trawlers sit in mist across the far background. Subject 1 stands fixed on the left side (x 25% to 40%) facing right; Subject 2 stands fixed on the right side (x 60% to 75%) facing left.
Action: From 0.0s to 3.0s, Subject 1 wipes grease off a brass valve with a rag, stops mid-wipe, and lifts his eyes toward Subject 2. From 3.0s to 6.5s, Subject 1 speaks calmly while lowering the rag to his side; Subject 2 shifts weight onto her back heel and nods once without interrupting. From 6.5s to 8.0s, both hold quiet eye contact as morning mist drifts past the pilings.
Light: Cool overcast dawn sky light from camera right creates soft directional contrast across Subject 1's cheek and highlights damp wood grain, while keeping shadows open with natural film tonal depth.
Camera: Medium two-shot at chest height, slow steady 0.5-meter push-in from 1.0s to 7.0s, settling cleanly on Subject 1's weathered face and Subject 2's profile shoulder at 7.0s.
Sound: Subject 1 speaks in a low, unhurried gravelly voice, pausing slightly before the final word: "The ferry already left." Subject 2 keeps lips completely closed throughout. Foley: crisp cloth rustle at 1.2s, soft boot creak on damp wood at 4.8s. Ambience: gentle harbor water lapping against timber pilings, distant foghorn once at 6.5s. No music.
POSITIVE LOCKS: Exactly 2 people on the pier; Subject 1 remains on frame-left (x 25% to 40%), Subject 2 remains on frame-right (x 60% to 75%), coiled rope stays in lower-right foreground, never mirrored; neither person looks directly into the camera lens; zero subtitles.
```

---

## Example 2 — 15s `9:16` Omni-Reference Commercial Perfume (`T1-D` + `T2-F`)

### 1. 推荐生成配置
`模式: Omni-Reference` · `时长: 15s` · `画幅像素: 9:16 (1080×1920 @ 25fps)` · `Audio开关: ON` · `PE开关: OFF` · `参考槽位: @Image 1–3 (瓶身三角度产品图) + @Audio 1 (100 BPM 电子极简配乐)`

### 2. MAGI-2 生产级提示词
```text
FORMAT: 15s, 9:16, 1080x1920, 25fps, 4 timed hard cuts locked to a 100 BPM beat grid (0.60s per beat). High-craft commercial glass product cinematography.

ACTIVE REFERENCES:
- @Image 1, @Image 2, @Image 3: Lock ONLY the amber octagonal glass perfume bottle silhouette, brushed brass cap, and front paper label. Strictly exclude the original white stone plinth and warm studio background; rebuild the set entirely as deep midnight-blue matte acrylic (#0B1630 fading to #243C68) with dark water ripples.
- @Audio 1: Lock ONLY the 100 BPM minimalist synth-percussion track; add no extra music or voiceover.

LABEL LOCK: Front matte cream label reads exactly "NOCTURNE 04" in crisp black serif uppercase above smaller "EAU DE PARFUM". Typography stays sharp, correctly curved across the bottle face, and free of spelling drift across every cut.

TIMELINE:
- [00.0–03.6s] Shot 1 | Medium-wide vertical frame | The capped bottle stands centered in shallow midnight-blue water; a slow low-angle push-in glides toward the base and stops cleanly at a medium close-up at 3.5s. | Hard cut on 3.6s drum hit.
- [03.6–07.2s] Shot 2 | Macro side profile | Camera tracks slowly right-to-left across the glass shoulder as a wide softbox from camera-left illuminates glowing amber refraction inside the liquid while black flags carve crisp dark glass edges. Camera settles centered on the brushed brass cap. | Hard cut on 7.2s beat.
- [07.2–10.8s] Shot 3 | Close-up top three-quarter | Brushed brass cap is off for this shot only, revealing the metallic atomizer nozzle; a single fine mist spray bursts upward and catches cool backlight, settling as mist clears at 10.6s. | Hard cut on 10.8s beat.
- [10.8–15.0s] Shot 4 | Hero low-angle vertical | Cap back on bottle; bottle sits centered at x 35% to 65% as a circular water ripple expands outward around its glass base. Slow steady pull-back ending cleanly centered with upper negative space at 15.0s.

PHYSICS: Liquid surface inside the bottle ripples subtly during Shot 1 and settles flat by 3.0s; expanding water rings reflect overhead speculars cleanly around the glass corners.

AUDIO: Use ONLY uploaded @Audio 1 as continuous musical bed across all 4 cuts without restarting. Foley: crisp metallic cap click at 7.3s, sharp pressurized mist hiss at 8.1s, gentle water ripple tap at 11.4s. Zero speech.

POSITIVE LOCKS: Bottle proportions and "NOCTURNE 04" label spelling remain identical to @Image 1–3 across all 4 shots; cap off ONLY in Shot 3; zero extra props or hands; zero unrequested subtitles.
```

---

## Example 3 — 10s `16:9` Start + End Frame Transition + Off-Screen Voiceover (`T1-F`)

### 1. 推荐生成配置
`模式: Start + End Frame` · `时长: 10s` · `画幅像素: 16:9 (1920×1080 @ 25fps)` · `Audio开关: ON` · `PE开关: OFF` · `参考槽位: Start Frame (窗边站立人物) + End Frame (空窗边)`

### 2. MAGI-2 生产级提示词
```text
FORMAT: 10s, 16:9, 1920x1080, 25fps, single continuous take bridging the uploaded Start Frame to the uploaded End Frame smoothly.

WHAT MOVES: From 0.0s to 2.5s, the seated traveler in the beige wool coat lifts a brass teacup slightly, inhales quietly, and sets it back onto the oak table. From 2.5s to 7.0s, he stands up unhurriedly, turns left, and walks completely out of the doorway on the far frame-left edge—providing a real physical exit before 7.5s so the room matches the empty End Frame without fading out. From 7.0s to 10.0s, lace curtains sway gently in the draft while dust motes drift across the sunbeam.
WHAT STAYS STILL: Oak table geometry, ceramic saucer placement, framed wall clock, bookshelf alignment, and golden afternoon window light angle remain 100% locked from Start Frame to End Frame.

CAMERA: Fixed tripod medium-wide framing matching the Start Frame and End Frame identically, holding steady until 10.0s.

AUDIO: Off-screen female voiceover speaks gently in measured cadence from 1.5s to 6.0s: "He never waited for the second bell." On-screen traveler keeps his lips completely closed throughout the entire clip. Foley: porcelain cup tap on wood at 2.1s, wooden chair scrape at 3.0s, soft footsteps receding to doorway click at 6.9s. Ambience: quiet afternoon room air and distant street sparrows. No music.

POSITIVE LOCKS: Traveler exits physically through the frame-left doorway by 7.0s (no ghostly dissolve); empty room from 7.5s to 10.0s matches the End Frame cleanly; zero camera shake, zero extra people, zero subtitles.
```
