# Worked Examples — All 3 Operating Modes (100% Original Non-IP Cases)

> Note: Every character, location, and story below is 100% original. All prompts follow the 20-Point Quality Gate (zero numeric ages, FOV-degree optics, Eye Life, `inherit`/`exclude` reference contracts, isolated `AUDIO`, and zero context leakage).

---

## Example 1 — Mode A (Guided Quick Mode / 小白极简直出): Rainy Convenience Store Breakup Message

**User Input (Beginner, Chinese)**:
> “帮我生成一个电影感 AI 视频提示词：雨夜里一个女孩站在便利店门口等人，低头看手机收到分手短信，强忍眼泪不哭出来。要光影真实、人物自然、像大银幕电影，顺便告诉我需要准备什么参考图。”

### 1.1 创作方案摘要
- **工作模式**：`Mode A (新手极简直出)` — 信息完整（夜雨环境+核心动作+情绪要求），无需反问直接交付全套方案。
- **目标模式与模型**：`Multi-Ref R2V`（适配 **Seedance 2.0/2.5** 或 **Kling Omni**；若用 Runway/Veo I2V，可用下面 P0 场景与人物图先合成首帧）。
- **镜头叙事功能**：在 10 秒一镜到底特写中，用“指尖骤停擦拭动作 + 眼睛先于表情反应 + 强压呼吸的微动作”让观众感受到“看清现实那一刻却强撑体面”的刺痛感，尾帧停在手机屏幕熄灭、人物独自留在雨夜霓虹边缘。

### 1.2 依赖参考素材评估表

| 优先级 | 资产 `@TAG` | 参考类型 | 必须继承 (`inherit`) | 严格排除 (`exclude`) |
|---|---|---|---|---|
| **P0** | `@char_su_wet` | 无头正面+背面+3/4大特写角色表（微湿雨夜状态） | 人物骨相、微湿黑短发、深灰连帽防风衣与帆布包状态 | 中性灰棚底、站立姿势、影棚平光 |
| **P0** | `@loc_storefront_rain` | 3/4 视角雨夜便利店檐下外景板 | 玻璃门框、冷白荧光灯箱招牌、湿润地砖反光与雨夜光向逻辑 | **禁止当首帧**、排除原构图、机位与固定裁切 |
| **P1** | `@prop_phone_dim` | 手机微距道具状态（防反光黑壳亮屏手机，无清晰文字） | 手机比例、握持磨损与冷蓝微光屏幕状态 | 桌面背景、具体清晰聊天文字（防文字乱码） |

### 1.3 可直接生图的参考资产提示词

#### `@char_su_wet` — 主角微湿雨夜状态角色三面板图
- **推荐模型**：`Soul 2.0` / `Flux` / `GPT Image 2` · **UI 参数**：`16:9` · `2k`
```text
Three studio reference photographs of the exact same lean young-adult East Asian woman arranged side by side on a flat, seamless neutral mid-grey studio backdrop, a film casting character sheet: on the left, a full-body front standing figure from collar to boots with the head cleanly omitted above the neckline; in the center, a full-body back view of the exact same standing pose from head to heels showing damp dark bobbed hair and rear jacket structure; on the right, a large head-and-shoulders portrait in a slight three-quarter angle. The same real person in all three panels, wardrobe consistent across all panels: a dark charcoal water-resistant windbreaker darkened slightly by light rain around the shoulders, worn dark jeans, waterproof ankle boots, and a plain black canvas crossbody strap. Soft even neutral studio lighting with gentle shadow falloff, zero heavy film grain, zero color grading, real skin texture with fine pores, faint freckles across the nose bridge, damp wisps of hair on the forehead, no beauty retouching, and crisp living catchlights in dark brown eyes. Photorealistic studio photography, ARRI Alexa Mini LF clean digital capture, 50mm normal lens.
```

#### `@loc_storefront_rain` — 雨夜便利店门廊 3/4 空间场景板
- **推荐模型**：`Soul Cinema` · **UI 参数**：`21:9` (or `16:9`) · `2k`
```text
Three-quarter wide exterior architectural shot looking diagonally along a narrow urban convenience store awning at night in steady rainfall, revealing the rain-streaked glass sliding door at left, a tiled concrete pillar at center-right, and wet asphalt street receding into rain haze on the right. Empty deserted storefront, still wet pavement, zero people. Single motivated primary lighting: cool pale-cyan fluorescent interior glow spilling outward through the glass door and overhead awning box from frame-left, casting crisp cool specular reflections across wet dark concrete toward frame-right, with one distant warm amber streetlight blurred far down the wet street. Restrained naturalistic palette of 60% deep wet slate grey, 30% cool cyan fluorescent spill, and 10% distant muted amber reflections. Cinematic live-action film still, authentic wet material textures, deep readable spatial geometry.
```

### 1.4 最终视频生成提示词 (`Multi-Ref R2V` — Copy-Ready)
```text
SCENE CONTEXT
EXACT 1 CHARACTER — NO DUPLICATES: @char_su_wet. Night rainfall under a convenience store awning; while waiting and absently wiping raindrops off her phone screen, she reads a short message that ends her relationship and forces herself to stay composed. One continuous 10-second shot, real time, no cuts.

ACTIVE REFERENCES
@char_su_wet: character reference — inherit identity, face, damp dark bobbed hair, charcoal windbreaker, and black crossbody strap; exclude neutral studio backdrop and standing sheet pose. 100% matches the reference.
@loc_storefront_rain: location reference — inherit ONLY the tiled pillar, rain-streaked glass door, wet concrete, and cool cyan interior spill; DO NOT use as a starting frame, DO NOT inherit reference framing, angle, or grade.

GEO SPATIAL LAYOUT (locked across every shot — pure spatial map):
- TILED PILLAR: concrete column supporting the awning at frame-RIGHT, 1.5 meters from the glass entrance.
- GLASS DOORWAY: rain-beaded convenience store entrance at frame-LEFT, glowing cool cyan from inside.
- RAIN CURTAIN: open wet street beyond the awning edge at far frame-RIGHT.
- 180° AXIS: camera stays on the street-curb shadow side facing the awning and never crosses inside the store.
- PRIMARY LIGHT: cool cyan fluorescent spill from frame-LEFT interior and awning overhead, plus a faint blue-white phone glow from below.

FIRST FRAME AND SPATIAL BLOCKING
First frame already contains @char_su_wet in position: back lightly resting against the tiled pillar at frame-RIGHT, body angled three-quarters toward frame-LEFT, both hands holding a smartphone at chest height, head tilted slightly down. No empty establishing frame, no delayed reveal.

FORMAT MODE
Single continuous take, 10 seconds, real time, no cuts, no speed ramps.

OPTICS
18° diagonal field of view, classic telephoto lens character, camera positioned 6 meters away on the wet street curb. Close medium-close framing achieved through lens reach, not physical proximity. Razor-thin focus isolates her eyes and fingers; the glass door and distant street lights dissolve into creamy soft bokeh, background compressed gently behind the pillar. No wide-angle coverage, no sudden lens widening.

CAMERA
Locked shoulder-supported telephoto hold at eye level, keeping @char_su_wet on the right third with negative space of blurred rain-streaked glass on the left two-thirds. Only subtle human breathing settle; no push-in, no zoom, no whip, settling completely still on her face at close.

ACTION TIMING
0.0–2.5s — @char_su_wet wipes raindrops off the phone screen with her right thumb while shifting weight casually onto her back heel; eyes scan the screen quickly with small natural saccades, mouth relaxed in faint waiting anticipation.
2.5–5.5s — Her right thumb STOPS dead on the glass mid-wipe as a faint blue screen glow brightens her chin; one quick DOUBLE-BLINK, upper eyelids widen slightly, then a sharp silent inhale catches high in her chest.
5.5–8.5s — Jaw muscles clench once and release; corners of her mouth pull into a tight, brief half-smile of disbelief that never reaches her eyes; she performs one HARD reset-blink to hold back tears, glistening catchlights brightening in wet dark eyes.
8.5–10.0s — She exhales slowly through her nose, taps the side button to turn the phone screen black, lowers the phone cleanly to her side, and lifts her eyes forward toward the rain curtain in quiet held tension.

PHYSICS
Real raindrops streak down the awning edge and splash off the wet pavement behind her; damp strands of hair cling with weight to her temple; her windbreaker fabric holds dark wet patches and shifts naturally with her chest breath. When the screen clicks dark, the cold blue under-light vanishes immediately off her chin and fingers.

LIGHTING
Camera positioned on the shadow side of the pillar. Motivated cool cyan fluorescent spill from the frame-LEFT glass door carves one cool rim along her cheekbone and damp shoulder while leaving the camera-facing cheek in soft natural shadow; subtle cold screen bounce illuminates her lower face from 2.5s to 8.5s. Exposure protects skin midtones; distant street drops into soft dark rain haze. No frontal key light, no beauty fill.

AUDIO
Diegetic SFX only — steady rainfall drumming on the metal awning, distant wet tire hiss passing on asphalt, faint interior store refrigerator hum behind glass, one quiet sharp nasal breath at 4.5s, soft click of the phone lock button at 8.8s. Character speaks zero words, lips remain closed throughout. No music. No subtitles.

CHARACTER ACTING
@char_su_wet wants to believe the message is only an excuse for being late, even as the text proves otherwise; hides her collapse behind proud everyday dignity. Play two truths simultaneously: her face tries to force an unbothered half-smile while her interrupted thumb and arrested chest breath betray the shock. Wet living eyes with crisp catchlights lead every reaction before her head ever moves.

LOOK & TECHNICAL CONTRACT
Photorealistic live-action cinema texture, natural organic film grain, 180-degree shutter motion blur, pore-level skin realism with fine damp hairs and natural subsurface tone, rule of thirds composition, smooth 24fps motion with no repeated frames.

POSITIVE CONSTRAINTS
Exactly 1 person under the awning, no reflections showing extra people, no passersby entering foreground. Smartphone screen stays off-angle so zero garbled text is readable. Phone stays in her hands for the full 10 seconds without disappearing.
```

---

## Example 2 — Mode B (Studio Multi-Shot Mode / 剧本拆镜与跨态动作): Flooding Bulkhead Pipe Burst

**User Input (Studio Script Excerpt)**:
> “剧本片段：潜艇维修舱走廊，潜水员海伦和技师阿哲正在抢修漏水阀门。突然高压蒸汽管在阿哲身后爆裂，海水涌入走廊。需要 2 镜连贯硬切：Shot A 广角建立空间和管道爆裂瞬间；Shot B 切回海伦近景反应，她浑身瞬间被水溅湿，咬牙拉下应急闸阀。”

### 2.1 资产库与状态拆分（Asset Bible Excerpt）
- `@char_helen_damp`（P0 变体前）：湿袖深蓝连体工装，短马尾，额角带油污，无头正面+背面+3/4脸。
- `@char_helen_soaked`（P0 变体后）：同身份，全头及工装彻底浸透滴水状态（仅通过局部外科修图 + 蒙版贴回原脸制作）。
- `@char_zhe_damp`（P0）：明黄防水工装背心，护目镜推在额头，左手持扳手。
- `@loc_bulkhead_corridor`（P0）：3/4 视角钢制狭窄走廊，左侧壁主红手轮阀，右侧壁高压钢管道与闪烁橙红警示灯。

### 2.2 共享纯空间地图 (`GEO SPATIAL LAYOUT`)
```text
GEO SPATIAL LAYOUT (locked across every shot — pure spatial map):
- VALVE WALL: ribbed dark steel bulkhead with a single large red handwheel valve mounted at frame-LEFT, waist height.
- HIGH-PRESSURE PIPE: riveted copper-and-steel conduit running horizontally along the frame-RIGHT bulkhead wall, 1.8m from the valve.
- CORRIDOR FLOOR: perforated steel grating with 5cm of sloshing water underfoot.
- 180° AXIS: camera stays on the aft end of the corridor facing forward and NEVER crosses past the red valve.
- PRIMARY LIGHT: single flickering amber bulkhead cage-lamp overhead at frame-RIGHT, paired with cool steel-blue worklight spill from an open hatch behind the camera.
```

### 2.3 受控双镜硬切视频提示词 (`Multi-Ref R2V` — Controlled Multi-Shot Sequence)
```text
SCENE CONTEXT
EXACT 2 CHARACTERS — NO DUPLICATES: @char_helen_damp, @char_zhe_soaked, @char_zhe_damp. Narrow flooding steel submarine corridor; as @char_zhe_damp braces a wrench on the overhead pipe and @char_helen_damp works the red valve, the pipe bursts behind @char_zhe_damp and slams pressurized seawater across the corridor, soaking @char_helen_damp as she forces the emergency lever down. Two-shot controlled sequence with one HARD CUT, real time.

ACTIVE REFERENCES
@char_helen_damp: character reference (Shot A & Shot B start) — inherit identity, dark ponytail, grease mark on temple, damp navy coveralls; exclude studio backdrop. 100% matches the reference.
@char_helen_soaked: character reference (Shot B after-burst) — inherit dripping wet hair and water-darkened soaked coveralls immediately after the spray hits; exclude studio backdrop. 100% matches the reference.
@char_zhe_damp: character reference — inherit identity, yellow waterproof vest, goggles pushed onto forehead, steel wrench in left hand; exclude studio backdrop. 100% matches the reference.
@loc_bulkhead_corridor: location reference — inherit ONLY narrow ribbed steel corridor, perforated floor grating, red handwheel at left, high-pressure pipe at right, and flickering amber cage-lamp; DO NOT use as start frame, DO NOT inherit framing or grade.

GEO SPATIAL LAYOUT (locked across every shot — pure spatial map):
- VALVE WALL: ribbed dark steel bulkhead with ONE red handwheel valve at frame-LEFT, waist height.
- HIGH-PRESSURE PIPE: riveted steel pipe along frame-RIGHT bulkhead, 1.8m from the red valve.
- CORRIDOR FLOOR: perforated steel grating with shallow sloshing water underfoot.
- 180° AXIS: camera stays on the aft end facing forward and never crosses past the red valve.
- PRIMARY LIGHT: flickering amber cage-lamp overhead at frame-RIGHT plus cool steel-blue spill from aft frame-LEFT.

FORMAT MODE
Controlled multi-shot sequence with ONE explicit HARD CUT at 4.5s. NO fade-to-black, NO crossfade, NO dissolve, NO transition effects. HARD CUTS only.

SHOT A (0.0–4.5s) — LENS LOCK SHOT A = 84°
FIRST FRAME & BLOCKING: First frame holds both workers already in position: @char_helen_damp at frame-LEFT, torso angled toward the red handwheel, both hands gripping its rim; @char_zhe_damp at frame-RIGHT, 1.5m away, torso angled right, already leaning his weight onto a wrench clamped to the riveted pipe.
OPTICS & CAMERA: 84° diagonal field of view, classic wide rectilinear lens, camera 1.2m back at chest height, deep edge-to-edge focus keeping both workers and pipe sharp, straight bulkhead ribs rectilinear with no fisheye bend. Shoulder-mounted handheld hold with subtle operator breathing; sharp kinetic recoil when the pipe blows.
ACTION TIMING:
0.0–2.0s — @char_helen_damp strains her shoulders downward on the red wheel while @char_zhe_damp locks his feet on the wet grating and pulls hard on the wrench; pressurized water hisses louder inside the pipe.
2.0–4.5s — At 2.2s the riveted pipe joint behind @char_zhe_damp ERUPTS in a violent sideways jet of white mist and pressurized seawater; @char_zhe_damp's torso slams sideways against the right bulkhead as heavy spray blasts diagonally across the corridor toward @char_helen_damp. LENS CHECK SHOT A: 84° maintained.

HARD CUT at 4.5s.

SHOT B (4.5–9.0s) — LENS LOCK SHOT B = 29°
FIRST FRAME & BLOCKING: Medium-close on @char_helen_damp at frame-LEFT third facing slightly frame-RIGHT, shoulders hunched as cold spray lashes her from frame-RIGHT; @char_zhe_damp remains blurred in the right background bracing against the right wall. Screen direction and amber-right / cool-left light preserved identically.
OPTICS & CAMERA: 29° diagonal field of view, short telephoto portrait lens character, camera positioned 4.5m back down the corridor. Subject pops sharply from softly compressed water-filled background bokeh; no wide-angle coverage. Tight handheld follow dropping 15cm as she forces the valve down.
ACTION TIMING:
4.5–6.5s — Heavy seawater sheets across her face, transforming her into @char_helen_soaked; she flinches half a second, blinks hard twice against stinging water, then locks wet determined eyes onto the red valve rim.
6.5–9.0s — Exhaling sharply through clenched teeth, she shifts her full body weight onto her front boot and drags the red valve rim a quarter-turn downward until it clanks shut against the stop, ending chest heaving in dripping soaked coveralls. LENS CHECK SHOT B: 29° maintained.

PHYSICS
Pressurized water jet carries real directional velocity and parabolic droplets splashing off steel ribs and floor grating; soaked hair strands plaster across foreheads and clothes darken instantly upon contact; the wrench and red handwheel carry heavy iron resistance and stop dead on mechanical lock.

LIGHTING
Flickering amber overhead cage-lamp at frame-RIGHT creates sharp wet specular highlights across soaked fabric and airborne water spray, leaving the camera-facing side of @char_helen_soaked in deep contrast shadowed against cool steel-blue aft bounce. Exposure protects face midtones and wet eye catchlights; dark corridor depths fall into shadow.

AUDIO
Diegetic SFX only — heavy metallic groan of wrench on pipe, booming hiss and explosive pressurized water roar at 2.2s, sloshing boots on steel grating, heavy metallic clank of the red valve locking at 8.5s. Both characters keep lips sealed against the spray; zero spoken dialogue. No music. No subtitles.

CHARACTER ACTING
@char_helen_damp / @char_helen_soaked wants to seal the bulkhead before the compartment floods completely; hides rising panic behind mechanical muscle memory. Eye life shifts from brief shock double-blink on impact to narrowed, unblinking focus on the handwheel.
@char_zhe_damp braces against the blast rather than retreating, shielding his eyes with one forearm.

LOOK & TECHNICAL CONTRACT
Photorealistic live-action cinema texture, subtle organic grain, 180-degree shutter motion blur on water spray, pore-level wet skin with specular droplets, rule of thirds composition, smooth 24fps motion with no repeated frames.

POSITIVE CONSTRAINTS
Exactly 2 people in the corridor, never duplicated. Exactly ONE red handwheel on the frame-LEFT bulkhead. @char_helen_soaked remains soaked from 5.0s through 9.0s without drying. No subtitles, no text overlays.
```

---

## Example 3 — Mode C (Prompt Doctor Mode / 提示词诊断与外科修复)

**User Input (Weak Draft Prompt)**:
> “帮我优化这个提示词，总是生成很假、人物瞬移还穿帮：
> `22-year-old hero looking super angry in a dark alley near a car, cinematic 8K, epic camera orbit and zoom in, he punches the villain and walks away, dramatic lighting, masterpiece, no bad hands, no ugly face`”

### 3.1 诊断报告（Diagnostic Audit）
运行 20 点门禁检查后，发现以下 **9 个致命问题**：
1. **`F-NSFW-FP`（审核与过滤风险）**：包含数字年龄 `"22-year-old"` 和敏感词 `"dark"`（易误触发安全审核或欠曝灰糊）。
2. **`F-ID-DRIFT`（缺资产依赖）**：没有任何参考图绑定与 `inherit/exclude` 声明，每生成一次换一张脸。
3. **`F-COUNT` & `F-SPATIAL-RESET`（空间与人数崩溃）**：只写 `"near a car"` 和 `"the villain"`，没写精确人数、车在画面哪侧、谁面朝谁，导致角色瞬移和站位混乱。
4. **`F-CAMERA-CONFLICT`（运镜冲突）**：同时要求 `"orbit and zoom in"`，还缺起止构图，模型无所适从直接乱飘。
5. **`F-LENS-DRIFT`（光学失控）**：没有 FOV 视场角与物理距离，默认滑向廉价平庸中景。
6. **`F-DEAD-EYES`（虚假表演）**：直接写 `"looking super angry"`，诱发夸张假鬼脸；且出拳没写“准备→发力→接触→反作用”因果链，导致“拳头没打实就瞬移走开”。
7. **`F-FLAT-LIGHT`（空洞光影词）**：`"dramatic lighting"` 没有光源方向和阴影侧机位，成片大概率平光塑料感。
8. **`F-DIALOGUE-LEAK`（无声音边界）**：未声明 `No music / SFX only`，模型会自动塞入廉价电音配乐。
9. **垃圾词与否定堆砌**：`"cinematic 8K, masterpiece, no bad hands, no ugly face"` 浪费注意力并反向召唤崩坏手脸。

### 3.2 必须补充的参考依赖建议
- **P0 `@char_hero_v1`** & **P0 `@char_rival_v1`**：各生成 1 张“无头正面+背面+3/4脸”中性灰底角色表。
- **P0 `@loc_alley_car`**：生成 1 张 3/4 视角巷道与停靠轿车空间基准图（注明禁止当首帧）。
*(按模板 Template A / B 即可一键生成，此处略去重复正文，完整交付时需一并附上)*

### 3.3 外科级重写对比 (Before → After)
```text
SCENE CONTEXT
EXACT 2 CHARACTERS — NO DUPLICATES: @char_hero_v1, @char_rival_v1. Narrow rain-slicked brick alley at night within 1 meter of a parked matte-black sedan; @char_hero_v1 confronts @char_rival_v1 over a stolen key, lands one clean right hook that drops @char_rival_v1 against the car fender, and turns away down the alley. One continuous 8-second take, real time, no cuts.

ACTIVE REFERENCES
@char_hero_v1: character reference — lean young-adult frame, torn dark denim jacket, raw knuckles; inherit identity and wardrobe, exclude studio backdrop. 100% matches the reference.
@char_rival_v1: character reference — broad-shouldered leather-coat figure; inherit identity and wardrobe, exclude studio backdrop. 100% matches the reference.
@loc_alley_car: location reference — inherit ONLY narrow brick alley, wet asphalt, parked dark sedan, and single overhead lamp; DO NOT use as starting frame, DO NOT inherit angle or grade.

GEO SPATIAL LAYOUT (locked across every shot — pure spatial map):
- PARKED SEDAN: matte-black sedan parked parallel along the frame-RIGHT brick wall, hood facing camera.
- BRICK WALL: damp graffiti-free brick wall on frame-LEFT, 3.5m across from the sedan.
- EXIT ALLEY: narrow fog-lit alley mouth receding into background CENTER.
- 180° AXIS: camera stays in front of the sedan's front bumper facing down the alley and NEVER crosses behind the two men.
- PRIMARY LIGHT: single low-key sodium wall-lamp mounted high on the frame-RIGHT wall above the sedan roof, casting crisp shadows toward frame-LEFT.

FIRST FRAME AND SPATIAL BLOCKING
First frame already holds both men within 0.8 meters of each other 0.3 meters off the sedan's front-left fender: @char_hero_v1 stands at CENTER-LEFT facing frame-RIGHT, right shoulder already coiled back; @char_rival_v1 stands at CENTER-RIGHT with his left hip 0.3 meters from the sedan fender, facing frame-LEFT. No empty opening frame.

FORMAT MODE
Single continuous take, 8 seconds, real time, no cuts.

OPTICS
47° diagonal field of view, standard normal cinema lens character, camera positioned 3.5 meters away at chest height. Natural human-eye proportions, comfortable depth of field keeping both men and the sedan fender sharp while the far alley exit softens naturally. No telephoto compression, no wide fisheye curve.

CAMERA
Shoulder-supported handheld at chest height holding the confrontation on center thirds; subtle human step-back recoil as the punch lands at 2.5s, then holds steady without chasing as @char_hero_v1 walks into deep background, settling on @char_rival_v1 slumped against the sedan fender. One primary stationary-recoil hold; no orbit, no zoom.

ACTION TIMING
0.0–2.5s — @char_hero_v1 locks unblinking eyes onto @char_rival_v1's jaw, inhales sharply once through his nose, shifts full weight onto his lead left boot, and drives a fast right hook across the 0.8m gap.
2.5–4.5s — Impact lands solidly on @char_rival_v1's left cheekbone: @char_rival_v1's head snaps hard toward frame-RIGHT, rain droplets fly off his coat collar, and his back slams into the sedan fender with a metallic dent-thud before sliding halfway down to one knee.
4.5–8.0s — @char_hero_v1 holds over him for one heavy half-second, shakes stinging tension out of his right fist, exhales visibly in cold night air, pivots cleanly left, and walks away down the center alley with heavy deliberate heel-to-toe stride.

PHYSICS
Punch carries real hip rotation and shoulder follow-through; impact transfers momentum visibly into @char_rival_v1's torso and rocks the sedan suspension slightly downward on its springs; wet asphalt shows true contact shadows under boots.

LIGHTING
Camera positioned on the shadow side of the overhead sodium wall-lamp at frame-RIGHT: warm low-key amber rim light carves the silhouettes, wet coat shoulders, and cheekbone edges of both men while camera-facing cheeks stay in grounded low-key shadow; faint red taillight bounce tints the wet asphalt along the right edge. No flat frontal key light, no beauty fill.

AUDIO
Diegetic SFX only — wet boot scuff on asphalt, sharp leather-and-bone punch impact at 2.5s, hollow steel thud against the sedan fender, heavy ragged breathing, receding wet footsteps down the alley. Zero spoken dialogue, lips remain closed. No music. No subtitles.

CHARACTER ACTING
@char_hero_v1 suppresses boiling fury beneath cold economical control—masseter jaw clenches once before the strike, eyes never dart away, and even while walking away his right hand stays half-curled from adrenaline rather than snapping relaxed.

LOOK & TECHNICAL CONTRACT
Photorealistic live-action cinema texture, natural film grain, 180-degree shutter motion blur on the punch arc, pore-level skin realism, rule of thirds composition, smooth 24fps motion with no repeated frames.

POSITIVE CONSTRAINTS
Exactly 2 men and 1 parked sedan in the alley, never duplicated. Both men keep believable human proportions and clean five-fingered hands throughout.
```
