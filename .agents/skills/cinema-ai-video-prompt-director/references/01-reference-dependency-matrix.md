# 01 — Reference Dependency Matrix & Asset Engineering

> **Core Principle**: A video prompt without verified reference engineering is a lottery. Before generating a single video frame, evaluate what reference assets the shot depends on, define each reference's `inherit` / `exclude` contract, and supply ready-to-use prompts to build any missing asset.

---

## 1. The 8-Type Reference Asset Taxonomy & Priority Matrix

> **Consistency & Accuracy First — No Artificial Ref-Count Rationing**: Never drop a needed operational state, prop-scale, or UI-interaction reference just to "save slots". Build and attach every required reference image within the target model's native quota.

Evaluate every shot against these 8 reference types and assign priority:
- **P0 (Must-Have)**: Without this asset, character/location/prop identity or shot geometry will reliably break.
- **P1 (Strongly Recommended)**: Dramatically cuts re-roll burn (from ~60:1 toward single-digit takes) and prevents cross-cut drift.
- **P2 (Optional)**: Useful for multi-episode standardization or signature style/camera motifs.

| # | Reference Type | Tag Pattern | When P0 (Mandatory) | When P1 / P2 | Target Aspect & Routing |
|---|---|---|---|---|---|
| 1 | **Character Identity Base** (Headless-Front 3-Panel Sheet) | `@char_<name>_v1` | Any character appearing in ≥2 shots or needing facial/costume consistency | P1 even for 1-shot hero close-ups | `16:9`, 2k · **Seedream 5.5** (`doubao-seedream-5-5`, default) / `General image Pro` / `Soul 2.0` |
| 2 | **Character State Variant** (Wet / Bloodied / Injured / Outfit / Mid-Shot Transform) | `@char_<name>_wet`<br>`@char_<name>_before`<br>`@char_<name>_after` | Any costume change, injury, rain/wetness, or mid-shot transformation (attach BOTH `before` + `after`) | P1 if subtle dirt/sweat accumulates across scene | `16:9`, 2k–4k · **Seedream 5.5** (`doubao-seedream-5-5`, default) / Surgical Edit (`NBP` / `GPT Image 2`) onto Base |
| 3 | **Location 3/4 Spatial Plate** (+ Reverse Angle) | `@loc_<place>_main`<br>`@loc_<place>_rev` | Any recurring interior/exterior location, or any shot with moving camera / reverse angles | P1 for one-off establishing shots; split Day/Night/Rain as separate tags | `21:9` (scope) or `16:9`, 2k · **Seedream 5.5** (`doubao-seedream-5-5`, default) / `Soul Cinema` / `NBP` |
| 4 | **Prop Multi-State Sheet** | `@prop_<item>_intact`<br>`@prop_<item>_damaged` | Any hero object held, inspected, broken, or glowing across ≥2 shots (e.g., weapon, key, device) | P2 for background set dressing | `1:1` or `3:4`, 2k–4k · **Seedream 5.5** (`doubao-seedream-5-5`, default) / `NBP` / `GPT Image 2` |
| 5 | **Crowd Variety Lineup Sheet** | `@crowd_<group>` | Any shot with `>3` background people (prevents clone-army faces) | Skip if `≤3` total people | `16:9`, 2k · **Seedream 5.5** (`doubao-seedream-5-5`, default) / `Soul 2.0` / `GPT Image 2` |
| 6 | **First / Last Keyframe Still** | `@kf_start` / `@kf_end` | Pure I2V models (Runway, Veo I2V, Wan I2V), complex opening symmetry, or exact in-frame text/signage | P1 when opening pose is physically delicate | Match delivery aspect (`16:9` / `21:9` / `9:16`), 2k · **Seedream 5.5** (`doubao-seedream-5-5`, default) / `Soul Cinema` / `NBP` |
| 7 | **Motion / Camera Reference Clip** | `@vid_cam_<style>` | Repeatable signature camera moves (music video whip-pan, fight orbit) across ≥3 shots | P2 for standard narrative cuts | 3–10s clip · Video Ref slot |
| 8 | **Palette / Mood Board** | `@mood_<seq>` | Strict high-stylization grade (noir, neon-cyberpunk, period tint) across a whole sequence | P2 when Location Sheet already carries look | `16:9` / `21:9` · Style/Mood ref slot |
| 9 | **Character Voiceprint Audio** *(Voice-Design-First, Non-Blocking)* | `@audio_voice_<name>` | **Default P1** via **`音色生成 / Voice Design`** FIRST (`seed-audio-1.5` with `force_instrumental=0` on LibTV/Dreamina, or `Voice Design`) alongside Character Base Sheet (never preset TTS cards). **Skip without blocking** if user opts out or `@Audio` is unavailable (fall back to text `Voice Lock`). | P2 / Skip if user opts out or silent character | `5–10s` dry film-sync speech · `seed-audio-1.5` / `Voice Design` |

---

## 1.1 Mandatory 5-Step Production Order & 7-Column Script Breakdown (`服化道与 UI 状态机 100% 双向覆盖铁律`)

Never guess an Asset Bible from memory before breaking down shots, and never compile final video prompts before assets pass Stage 2.5. Enforce this exact **5-Step Breakdown-First Order** in Mode B:
1. **Story Outline & Director's Screenplay** → **Plot-Beat Coverage Check**: Map every outline beat, character secret/reveal, and Chekhov's gun explicitly to a `Shot ID` so zero story beats are silently dropped.
2. **Text Shotlist (No Node IDs yet)**: Break each scene into clean `10–20s` shot units specifying framing, physical action, vehicle doors/trunks, props, and UI interactions.
3. **7-Column Script Breakdown (`服化道顺场拆戏表`)**: Scan every shot in scope and extract all required assets into 7 columns:
   - `(1) Cast & Costume/Makeup States` (clean, wet, muddy, oxygen-tube, stripped-jacket)
   - `(2) Vehicles & Operational States` (closed 3-view, driver-door open, tailgate open & loaded, glovebox open, damaged/muddy)
   - `(3) Locations & `+Z/-Z` Plates` (exterior 3/4, mirrored `-Z` reverse, `+Z/-Z` cabin, tilted post-impact cabin)
   - `(4) True-Scale Physical Props` (`<20cm` hangtags, flasks, towels, snacks, ropes)
   - `(5) Screen UI State Machines`: Any phone read/tap/delete sequence MUST split into **`BEFORE` (reading) → `ACTION` (long-press/confirm modal) → `AFTER` (empty/updated screen)**—never omit intermediate operation states
   - `(6) Dense Print Documents & Signage` (multi-clause contracts with seals, invitations, road signs, QR stickers)
   - `(7) Active Speaker Voiceprints`
4. **Build Asset Bible + Stage 2.5 QA Gate (`F-ASSET-BREAKDOWN-GAP`, `F-ASSET-EMPTY-PROP`)**: Enforce **100% bidirectional coverage (`Shot ID ↔ @TAG`)** for all in-scope shots (list deferred future-episode scenes in an explicit queue), and reject sparse "4-line billboard" documents/UIs.
5. **Compile Final Video Prompts**: Wire verified `@TAG` / `{{Node ...}}` IDs back into each shot and run `lint_video_prompt.py`.

---

## 2. Character Sheet Engineering (Solving Identity Drift)

### 2.1 The Headless-Front 3-Panel Architecture
Never generate a character sheet with three full heads at different scales. Use:
1. **Left Panel — Headless Front Full-Body**: Stands straight facing camera, arms relaxed at sides, full figure collar-to-shoes—**with the head cleanly omitted above the neckline (ZERO head, chin, jaw, or floating hat/crown)**. *Why*: On wide/medium shots, video models mistakenly sample facial pixels from the tiny blurry full-body head instead of the close-up. Removing the front full-body head forces the model to pull face identity exclusively from Panel 3.
2. **Center Panel — Back Full-Body**: Same standing pose seen from behind (locks hair back-view, straps, coat vents, back wounds).
3. **Right Panel — Large 3/4 Face & Shoulders Portrait**: Turned slightly (~15–30° 3/4 view, NOT rigid passport straight-on), filling the right third cleanly.

#### 2.1.1 Panel-1 Headless Hard Gate (`F-ASSET-HEAD-ON-FRONT`) & Layer 3D Deterministic Neck-Down Crop Protocol
- **Hard Gate**: Every *new* `Template A` character sheet MUST be a landscape `16:9` 3-panel sheet whose Left Panel ends cleanly at the upper neck/collar (`0` heads, `0` chins/beards, `0` floating hats/crowns). Legacy single-panel vertical portraits (`3:4`) should be upgraded when rolling a new asset pipeline, **except never blindly overwrite already-proven, stable single character sheets mid-production without a single-clip controlled A/B test** (`F-ASSET-HEAD-ON-FRONT`).
- **Layer 3D Deterministic PIL Panel-1 Neck-Down Crop**: When an AI generation produces approved Panel 2 (back) and Panel 3 (approved 3/4 portrait) but still renders a head, chin, or floating hat on Panel 1, **do NOT risk face drift via blind full AI re-rolls**. Instead, run deterministic pixel-space PIL cropping on **Panel 1 ONLY (`0..x_split`)**:
  1. Detect the clean vertical background divider `x_split` near `W // 3` and leave Panel 2 & Panel 3 (`x >= x_split`) **100% bit-for-bit untouched**.
  2. Locate `y_neck` strictly below the chin/jawline (or below any floating hat) and right at/above the garment collar; crop `[0..x_split, y_neck..H]`, proportionally scale & horizontally center so the neck edge starts cleanly at `y = 0` (top frame border cuts cleanly across the upper neck, zero floating stump/hat) while shoes remain fully inside the bottom margin.
  3. Fill narrow left/right margins by matching Panel 1's own smooth neutral `#808080` vertical background profile so there are zero seams, then inspect at 100% native resolution via `read_file`.

### 2.2 The "Boring on Purpose" Rule & Catch-Lights
- **Neutral Backdrop & Even Soft Lighting**: Mid-grey (`#808080`–`#9A9A9A`) studio background, even soft non-dramatic light. Do **not** bake heavy film grain, extreme chiaroscuro, neon color washes, or anamorphic flares into the Identity Base—otherwise the character stops reacting to new scene lighting.
- **Living Eyes & Real Skin**: Require visible pores, asymmetric natural skin texture, zero beauty retouching, and **subtle natural off-center corneal reflections matching soft studio light** (never bright centered dots inside both pupils or studio ring-light glare). Dead eyes on the reference sheet cannot act in video.
- **Piano Test for Wardrobe**: Every extra button, layered scarf, complex print, or dangling jewelry piece consumes model rendering budget. Keep hero wardrobe to a clean, unmistakable silhouette + 1–2 signature identifiers.

### 2.2.1 Detachable-Prop Hygiene Law (Critical Anti-Clone Rule)
Never bake **toggleable, removable, or state-changing story props** into a character's base `@char_*_v1` sheet—such as sunglasses that go on and off, held smartphones or cups, action cameras whose LEDs switch on mid-shot, or tucked garment hangtags. If a base sheet shows sunglasses clipped to a chest pocket, the video model will frequently clone a *second* pair onto the chest even when the character is wearing sunglasses on their face (or vice versa). Keep base sheets strictly clean; put detachable props into dedicated `@prop_*` or `@char_*_wearing_X` state sheets.

### 2.3 Single-Pass Mask Rule & 10/10 Stress Test
- **Never run an identity base image through an AI editor twice in full.** Each full re-pass smooths skin pores into symmetrical plastic. Generate point changes (jacket swap, mud, scar, blood, prop-in-hand) via surgical edit (`NBP` first, `GPT Image 2` last resort), then **mask ONLY the changed region onto the untouched original sheet** in an image editor.
- **10/10 Stress Test Before Video Production**: Run 10 test generations across varied poses, scene lighting, and **co-actor two-shots** (many characters look stable alone and collapse next to another face). Only promote to `@approved` at 10/10 recognition.

### 2.4 State Splitting Protocol
Never mix states in one description or one asset. Create separate `@tags`:
- `@char_lin_v1` (dry coat) → `@char_lin_wet` (soaked coat, matted hair) → `@char_lin_injured` (bruised left cheek, torn sleeve).
- For **mid-shot transformations** (e.g., injury/mutation/suit-up happening inside one 10–15s video clip), attach **BOTH** `@char_before` and `@char_after` as separate reference slots and bind the transition point explicitly in `ACTION TIMING`.

---

## 2.5 Asset-Class Model Routing, Creature Sheets, Size-Ref Frames & Stylized 3D Rules

### Model routing per asset class (default first-choice: `Seedream 5.5` / `doubao-seedream-5-5`)
| Asset class | Default first-choice | Secondary fallback | Reason |
|---|---|---|---|
| **All image generation & multi-ref sheets** (characters, locations, props, scale lineups, keyframes, surgical edits) | **`Seedream 5.5` (`doubao-seedream-5-5`)** | See class fallbacks below | Default first-choice across all asset classes: crisp 2K–3K detail, strong multi-reference (`{{Node ...}}`) spatial/identity lock, and zero baked-text bleed when clean-sheet negatives are enforced |
| Human character sheets, face match, surgical fixes | `Seedream 5.5` (`doubao-seedream-5-5`) | `General image Pro` / `Nano Banana Pro` / `Nano Banana 2` | Fallback when ultra-tight one-line surgical face-lock is needed |
| Fantasy creatures; atmospheric or stylized 3D scene plates | `Seedream 5.5` (`doubao-seedream-5-5`) | `Seedream 5.0 Pro` | Fallback for stylized or creature-heavy plates |
| Wardrobe, wardrobe swaps, bulk plates, in-frame typography | `Seedream 5.5` (`doubao-seedream-5-5`) | `GPT Image 2.0` / `2.5` | Fallback when complex typography or wardrobe swaps need another roll |
| Live-action cinematic locations and cast | `Seedream 5.5` (`doubao-seedream-5-5`) | `Soul Cinema` / `Soul Location` / `Soul Cast` | Fallback for 21:9 atmospheric location lighting variations |

### Creature dual close-up sheet
Three panels: full body in action, head with mouth closed, head with mouth open (roar or speech). Two matching head angles pin both extremes so the jaw cannot reshape the skull mid-shot.

### Extreme size-ref frame
When two subjects have an extreme scale ratio and no shared body landmark (rider on a giant creature), build one reference image showing the pair together (wide side profile, three-quarter front, close-up of the contact point). Write the proportion in the image's own prompt using human-height comparisons, save it as a separate named asset, attach it to every shot containing both subjects, and add `if scale is uncertain, render smaller`. For props, build a prop-beside-human-hand scale sheet.

### Stylized 3D anti-Memoji law
- Give every character one exaggerated feature and build the rest around it; no two background characters share a face.
- Move fidelity out of the face and into heavy cloth: visible weave, stitch, fold behavior, soft wear at cuffs and hems.
- Hand-made surfaces (brush-direction paint, carved wood grain, thumb-marked clay); hair as a sculpted mass; shadows lifted and tinted with zero pure black.
- State the medium exclusion explicitly: `NOT claymation and NOT stop motion — smooth continuous CG feature animation.`

---

## 3. Location, Reverse-Angle, Prop & Crowd Engineering

### 3.0 Mandatory Project Global Visual Style, Period DNA & Material/Color DAG Law (`全局统一画风与时代制式锁`)
Never generate locations or props in a project as disconnected, random T2I rolls. Enforce these 4 mandatory pillars across every Mode B Asset Bible:
1. **Copy-Ready Global Style & Period DNA Prefix**: Define one exact camera/lens stock, `60:30:10` color hierarchy, matte surface patina, motivated light law, and **Period Anachronism Ban-List** in Asset Bible `§1.2`, and prepend it verbatim to **EVERY** `Template B / C / H / I / J` prompt.
2. **Style Master Anchor Chaining (`@style_anchor_day`, `@style_anchor_night`)**: Designate `1–2` approved cinema-grade master plates as project Style Anchors and attach them (`@image1`/`@image2`) to every new standalone location and in-situ prop (`inherit ONLY 35mm cinema still texture, color grade, aged material patina, and natural light falloff; exclude layout`), eliminating game-engine sky bloom, volumetric prison-beam glare, and mixed `#888` studio-table look-dev.
3. **Forensic Clue & Prop Material/Color Dependency DAG**: Whenever props form a physical/forensic evidence chain (e.g., *mud crumb on porcelain → mud residue in seal → intact clay mold → slashed clay mold → stamped forged document → hand-scale sheet*), wire an explicit directed DAG (`@image1`/`@image2`) from upstream clues so **substrate color, ink/stain absence or presence, and prop geometry** match 100% across every asset.
4. **Period & Cultural Anachronism Ban-List (`F-ASSET-ANACHRONISM`)**: Explicitly ban out-of-era or cross-cultural intrusions inside prompts and Stage 2.5 QA—for Chinese historical/period dramas, strictly ban: European upholstered oval-back chairs, glass-chimney kerosene lamps (`玻璃罩煤油灯`), Victorian hollow-barrel skeleton keys (`欧式骨架钥匙` — use traditional Chinese flat rectangular sliding-bolt spring-padlock keys `中式簧锁扁平铜钥匙/鱼钥`), Western white-wax pillar/taper candlesticks, modern concrete/sauna pine paneling, modern metric units (`米/厘米`), modern currency (`元/銀元`), simplified/traditional script mixing, and post-dynasty self-naming (`南宋/西汉`).

### 3.1 Location Spatial Plates (`3/4 View + Anchor + One Light Logic`)
- **Always shoot 3/4 perspective, never flat straight-on**: A flat front-on room looks like wallpaper and forces the model to hallucinate the room behind the camera. A 3/4 wide view teaches depth, ceiling/floor geometry, and corner exits.
- **Fixed Spatial Anchor**: Include at least one unmistakable landmark (pillar, hanging lamp, neon sign, workbench) so video prompts can anchor characters relative to it.
- **One Light Logic**: Establish one primary light source and consistent shadow direction. Split `Day` / `Night` / `Rain` / `Damaged` into separate location assets.
- **Two Proven Reverse-Angle Methods**:
  1. *Mirrored Surgical Edit (`GPT Image 2` or `NBP`)*: Explicitly spell out the mirrored object positions ("In the main view the sofa is on the right; in this reverse view from behind the counter, the sofa is on the LEFT and the entrance door is now ahead").
  2. *Empty-Walkthrough Video Capture*: Generate a 5–10s slow camera walk through the **empty** location from your 3/4 sheet → extract crisp screenshots of reverse angles → run a texture/lighting cleanup pass (`Seedream 4.5` / `NBP`) to build a complete 360° location pack.

### 3.2 Prop, Vehicle State, UI & Crowd Assets
- **In-Situ Photorealistic Prop & Vehicle Law (`反棚拍玩具感/模型感铁律 · F-ASSET-TOY-MINIATURE`)**: Reserve neutral grey studio cycloramas strictly for `Template A` (Character Base), `Template D` (Crowd Lineup), and `Template I2` (Telephoto Metric Height Lineup). For **hero vehicles, operational vehicle states (`Template H`), everyday/story props (`Template C` / `Template I`), documents/UIs (`Template J/J2`), and interior cabins**, ALWAYS shoot **in-situ real-world cinema stills**:
  1. *Real Diegetic Grounding Over Blank Cyclorama*: Shoot vehicles on actual story-matched outdoor surfaces (crushed gravel, weathered asphalt, dirt shoulder, courtyard stone) chained to `@loc` where available, with real sky/horizon/building reflections across glass & paint—ban `"orthographic"` and `"neutral white/light-grey studio floor"` on vehicle reference plates (which trigger 1:18 diecast toy priors). Shoot handheld/tabletop props on real diegetic surfaces (weathered timber, stone ledge, vehicle console/mat, active natural hand/garment seam)—ban empty grey photography tables with a disembodied mannequin palm laid flat.
  2. *Human Eye-Level Cinema Optics (`反俯拍与移轴微缩感`)*: Shoot vehicles at **human eye level (`1.3m–1.55m`) or slight low angle (`1.1m`)** with natural `35mm–50mm` perspective (ban `2.5m+` tabletop high-angle look-down and tilt-shift blur); shoot small/medium props with `35mm–50mm` natural close-up at realistic `f/4–f/5.6` depth of field (ban `100mm` macro tabletop blur that shrinks props into dollhouse miniatures).
  3. *Tactile Weight, Micro-Wear & Authentic Signage*: Vehicles must display tire sidewall dust, **subtle load-compression flattening at the ground contact patch**, realistic environment reflections, **authentic OEM badges & weathered regional license plates** (reject hallucinated badges like `G 455`/`V5` or 4S showroom model-name plates), and mud aligned to wheel-arch spray trajectories (never floating studio mud). Props must exhibit real-world micro-wear (fine brushed-steel scratches, woven terry loops & crease folds, subtle paper grain, realistic screen reflections)—zero sterile CG plastic uniformity.
  4. *3D Asymmetric Part-Orientation Lock (`F-ASSET-ORIENTATION-FLIP`)*: For `-Z` backward-looking vehicle cabin plates, explicitly lock that the **steering wheel front airbag pad & logo face AWAY from camera toward the driver seat backrest** (camera sees ONLY the matte-black rear hub shroud, stalks/paddle backs, and rim—never a 180°-reversed front logo staring into the windshield).
- **Crowd Lineup Sheet**: When a shot needs `>3` background extras, generate one horizontal lineup of 4–6 distinct silhouettes/ages/outfits on neutral grey and label it in-prompt as a `VARIETY reference` sampling pool (`do not clone one face`).

#### 3.2.1 Hero Vehicle & Container Operational State Matrix
Never expect a video model to hallucinate an open, packed interior from a closed exterior 3-view alone. Whenever a storyboard includes operational states of a hero vehicle, suitcase, trunk, or cabinet, build dedicated **in-situ** state plates:
- **Door-Open Exterior-to-Interior Threshold Plate**: Shows the exact vehicle on real story-matched ground with the target door swung open (~70–80°), bridging exterior paint/pillars directly to the interior steering wheel, seat bolster, door sill, and floor mats.
- **Trunk / Tailgate Open (Empty vs Loaded-Packed) Plate**: Shows the open tailgate/trunk bay packed with the exact story items (suitcases, camera bags, **regional specialty snacks/gift bags**, and partially hidden items under a spare-floor flap).
- **All-Doors & Tailgate Open Full-Access Plate (`@veh_*_all_open`)**: Recommended master spatial state when scenes span driver door, rear doors, and open trunk simultaneously in the real courtyard/location.
- **Interior Driving / Rear-Cabin Anchors**: Separate front-cockpit (`+Z` LHD/RHD explicit) and `-Z` backward-looking rear-cabin spatial plates, strictly locking the `-Z` rear-facing steering-wheel back-shell orientation (`F-ASSET-ORIENTATION-FLIP`).

#### 3.2.2 Full-Scale 3-Tier Relative Size & 4-Layer Deterministic Scale-Anchor Protocol (`全尺度相对比例与确定性锚点图规范`)
Diffusion models normalize multi-image inputs to equal grid resolution and inflate small objects when described in rich detail (*Salience Inflation*). **Visible-part relative fraction on `@image1` (`约与大G圆形前大灯直径相当，窄于引擎盖 1/6`) + explicit surrounding empty space (`周围留出大片空旷引擎盖金属面`) ALWAYS beats bare abstract `cm` alone.**

- **3-Tier Scale Taxonomy**:
  - **Tier A (`<20cm` Micro-Props)**: Anchor against human palm (`~8.5cm`), fingers, or garment collar (`<1/10` shoulder width). Never feed an isolated macro into video.
  - **Tier B (`20cm–1m` Medium Props on Parents)**: Anchor against visible parent components (`<1/6` hood width / `~1/2` trunk opening height) chained to parent `@image1`.
  - **Tier C (`1m–5m+` Multi-Cast, Animals & Multi-Vehicle)**: Anchor against vehicle beltline/door handle (`~1.05m`), roofline (`~1.95m`), or lead cast height (`银色五菱车身比大G窄约四分之一且更低矮`; `黑公牦牛肩高齐平大G车窗下沿`).
- **3 Standard Scale Anchor Image Types**:
  1. **Cast & Hero Scale Lineup Sheet (`@scale_hero_lineup`, P1)**: Telephoto `18°–29°` (`85–135mm`) flat orthographic elevation placing recurring cast, animals, and vehicles side-by-side on **ONE shared horizontal ground baseline** (zero depth stagger).
  2. **Co-Frame Contact Scale Plate (P0)**: Any small/medium prop resting on a human/vehicle/furniture parent MUST be chained onto parent `@image1`.
  3. **L2 `@kf_start` High-Risk Multi-Scale Spatial Anchor**: For steep-slope or overlapping multi-vehicle shots, lock initial scale and relative position in a static start-frame still first.
- **4-Layer Image-Gen Scale Guarantee (2-Roll Stop-Rule)**:
  - **L1 (Prompt Ratio + De-Hero Empty Space)**: Compare against visible parts on `@image1` + command wide empty parent surface around the small object.
  - **L2 (Orthographic Shared Baseline)**: Telephoto flat elevation on one horizontal ground line (zero 3/4 perspective cheating).
  - **L3 (Deterministic Pixel-Space Geometry — Mandatory if 2 prompt rolls fail or for strict multi-subject lineups)**:
    - `3A` **Metric-Scaled Rough Collage → Single-Pass Harmonize**: Scale individual approved asset cutouts in Python (`PIL`) to exact real-world meter height ratios on a shared baseline, then run one single-pass image-edit harmonize prompt locking original pixel heights/positions unchanged.
    - `3B` **Bounding-Box / Mask Inpainting**: Mask exact target fraction (e.g., `15%` hood width) on parent `@image1`.
    - `3C` **Optional Blender 1:1 White-Model Still**: For extreme 3D perspective/slope foreshortening.
  - **L4 (Stage 2.5 Quantitative Pixel-Ratio Gate)**: Measure actual pixel ratios (`w_prop / w_parent`, `h_A / h_B`) before signing off any scale anchor sheet.
- **Anti-Spoiler Composite Scale Sheet & Opening-State Match (`F-ASSET-SPOILER-LEAK`, `F-ASSET-STATE-CONFLICT`)**:
  - Never attach a multi-object scale sheet containing props from *later* clips—text `"scale only"` cannot prevent diffusion models from leaking depicted objects into the current scene.
  - Ensure every prop/container reference's `depicted_state` matches the shot's opening state (e.g., do not feed a loaded tray plate into an empty-tray opening shot, or a pinching-mud plate into a hover-only beat). Record `depicted_state`, `conflicts_with_text`, `contains_objects` (on `scale_sheet`), and `landmark_left`/`landmark_right` in `asset-manifest.json`.

#### 3.2.3 Observable Detail, Regional Snacks, UI Micro-Interactions & Timeline Hygiene
Whenever the viewer must notice a phone screen, printed document, or regional food/snack:
- **Authentic Everyday Phone UI (Reading State)**: Generate or composite a realistic, mundanely cluttered mobile UI (iOS/Android status bar, chat header with avatar, timestamp, normal-sized message bubbles, bottom input bar, subtle sky reflection on glass). **Strictly ban minimalist white-screen PPT / giant centered text placards.**
- **UI Micro-Interaction Operation States**: When a shot shows an action *inside* the screen (e.g., long-pressing a WeChat bubble to delete it, tapping a red `删除` confirmation popup, toggling recording, discarding a draft), build a dedicated reference anchor for that **exact operational UI state** (`@prop_ui_wechat_delete`), not only the static chat log.
- **Story-Timeline Information Hygiene**: Verify that every message, timestamp, and document line inside a reference image reflects ONLY what characters can plausibly know at that exact moment in the plot—never spoiling unhappened future events (e.g., a car breakdown before the car has broken down).
- **Dense Real-World Documents**: Use dense multi-column legal/contract layouts with small headers, fine print, and a subtle stamp—never oversized stage-prop typography.
- **Regional Snacks & Specialty Packaging**: Give local foods, snacks, and bags their own dedicated scale-and-material anchor alongside a human hand or luggage so they do not morph into generic boxes.

---

## 4. Mandatory `inherit` / `exclude` Reference Contract

Never write `"use image 1 as reference"`. Every attached reference must declare its exact scope inside `ACTIVE REFERENCES`:

| Asset Category | Standard `inherit` Clause | Standard `exclude` Clause |
|---|---|---|
| **Character Sheet** | `inherit ONLY character identity, facial bone structure, hair, build, and current wardrobe/state` | `exclude neutral grey backdrop, studio lighting, neutral standing pose, and panel layout` |
| **Location Plate** | `inherit ONLY architecture, spatial layout, surface materials, and primary light logic` | `DO NOT use as starting frame; exclude reference framing, camera angle, and color grade` |
| **Prop Sheet** | `inherit ONLY prop geometry, scale, material finish, and damage/glow state` | `exclude distracting background framing or unintended hands; preserve real-world tactile wear and scale` |
| **Crowd Variety** | `VARIETY REFERENCE ONLY — sample diverse silhouettes, outfits, and faces` | `exclude lineup standing pose, studio background, and cloning any single face` |
| **Start Frame (I2V)** | `frame-one exact composition, lighting, and initial pose` | *(none — drives frame 1 directly)* |
| **Voiceprint Audio** | `inherit ONLY vocal timbre, pitch register, chest/nasal resonance, and age-tier vocal texture` | `DO NOT copy sample transcript words, flat neutral reading emotion, or fixed tempo; zero BGM` |

### Extra reference-scope rules
- **Place-Ref Decoupling**: A location image supplies geometry only. State `place reference only — room geometry, materials, light direction; not the rendering target`, and let OPTICS and CAMERA set the framing.
- **Explicit Plate-Light Override**: If the supplied plate shows lighting that contradicts this shot (windows glowing when the scene is fully dark), name it and override it: `the plate shows lit windows; in this sequence every window is dark.`
- **Active-Ref Contamination Ban**: Never attach a prop or character reference that is not active in this exact shot; unneeded references leak into the frame. Shoot that element separately and cut it in.
- **Monochrome Storyboard Medium Exclusion**: When a storyboard grid is monochrome and the film is not, add `Do not render in pencil, ink, or monochrome — the board's drawing style is not the film's style.`

---

## 5. Ready-to-Use Reference Generation & Surgical-Edit Prompt Templates

> **Mode B Placement & Execution Rule**: In Mode B (Multi-Shot / Series Asset Bible), generate missing `P0`/`P1` assets into real verified images whenever generation tools or a canvas are available (never leave text-only placeholders when generation is available), present them in per-category ````carousel` galleries directly under compact registry tables, and store these `Template A–K1` prompts + Asset/Node IDs strictly in the **separate Companion Prompt-Bank file** (`*-prompt-bank.md` / `*-资产提示词库.md`)—never inline inside the main Asset Bible.

Whenever a required `P0` or `P1` asset is missing, generate the exact prompt from these templates (set Aspect Ratio & Quality in platform UI, never inside prose):

### Template A — Headless-Front 3-Panel Character Identity Base (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `Soul 2.0` / `Flux` / `GPT Image 2`)
*UI Params: `16:9`, `2k`, neutral studio*
```text
Three studio reference photographs of the exact same [observable build/type, NO numeric age] person arranged side by side on a flat, seamless neutral mid-grey studio backdrop, a film casting character sheet: on the left, a full-body front standing figure from collar to shoes with the head cleanly omitted above the neckline; in the center, a full-body back view of the exact same standing pose from head to heels showing back hair and rear garment structure; on the right, a large head-and-shoulders portrait in a slight three-quarter angle. The same real person in all three panels, identical body proportions and wardrobe consistent across all panels. Soft, even, neutral studio lighting with gentle natural shadow falloff, zero heavy film grain, zero color grading, real skin texture with visible pores, subtle asymmetries, no beauty retouching, and subtle natural off-center light reflections in living dark eyes (no bright centered pupil dots). [Subject physical descriptors: hair, facial structure, distinctive marks]. [Simple iconic wardrobe silhouette, minimal hardware, consistent in all panels]. Photorealistic studio photography, ARRI Alexa Mini LF clean digital capture, 50mm normal lens, crisp natural detail.
```

### Template B — 3/4 Location Spatial Plate (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `Soul Cinema` / `Midjourney` / `Flux`)
*UI Params: `21:9` (or `16:9`), `2k` · [PREPEND PROJECT GLOBAL STYLE & PERIOD DNA PREFIX; CHAIN `@style_anchor_day`/`@style_anchor_night` OR PARENT `@loc` AS `@image1`]*
```text
[PREPEND PROJECT GLOBAL STYLE & PERIOD DNA PREFIX; inherit 35mm cinema still texture, color grade, and patina from @style_anchor_*]. High three-quarter wide architectural view looking diagonally across [location identity], camera positioned near a corner to reveal three walls, floor depth, ceiling height, and clear exit doorways. [Key spatial anchor object at specific side, e.g., worn steel workbench at left wall; tall rain-streaked window at far right]. [Empty deserted interior / street, still air, zero people if base plate]. Single motivated primary light source: [light source + exact direction + color temperature, e.g., cold overcast daylight from the right window casting soft directional shadows left]. Real weathered materials: [concrete, oxidized metal, damp wood, fabric finish]. Restrained naturalistic color palette of [60% dominant hue, 30% secondary hue, 10% practical accent]. Cinematic film still, grounded realistic textures, deep readable spatial geometry, ZERO period anachronisms.
```

### Template C — Prop Multi-State In-Situ Cinema Sheet (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `NBP` / `GPT Image 2`)
*UI Params: `16:9`, `2k` · [PREPEND PROJECT GLOBAL STYLE & PERIOD DNA PREFIX; CHAIN `@style_anchor_*` OR UPSTREAM CLUE PARENT AS `@image1`]*
```text
[PREPEND PROJECT GLOBAL STYLE & PERIOD DNA PREFIX; inherit lighting, aged surface patina, and exact substrate/pigment color from @image1]. Authentic 35mm cinema still of [prop name] resting naturally on a real-world diegetic surface ([e.g., weathered timber desk / stone courtyard ledge / vehicle center console]) under motivated natural directional daylight at a natural human reading angle (35mm–50mm lens, realistic f/4–f/5.6 depth of field — NO sterile white/grey studio cyclorama, NO miniature tilt-shift blur, NO toy-like plastic uniformity). Show [exact shape, dimensions relative to a nearby human hand or everyday object, core materials, authentic tactile micro-wear such as fine brushed-steel scratches, woven fabric creases, subtle dust/fingerprints, or active state details]. Plain unbranded surfaces with zero unintended text or logos [OR: exact quote in crisp real-world print]. Grounded contact shadow and natural light wrap, ZERO period anachronisms.
```

### Template D — Crowd Variety Lineup Sheet (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `Soul 2.0` / `GPT Image 2`)
*UI Params: `16:9`, `2k`*
```text
Horizontal lineup photograph of [5–6] visibly distinct ordinary people standing spaced apart on a neutral mid-grey studio backdrop, full-body front views. Deliberately varied heights, body builds, hairstyles, ages in appearance (from young adult to weathered senior, no numeric tags), and grounded everyday variations of [era/setting wardrobe]. Natural realistic skin, imperfect postures, flat neutral studio lighting, zero stylization, photographic casting pool.
```

### Template E — Surgical State Variant / Point Edit (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `NBP` / `GPT Image 2` fallback)
*Use ONLY on an existing approved asset; mask only the edited zone back onto the original if preserving skin base.*
```text
Edit this image with one targeted modification: [one-line goal, e.g., add rain wetness and a torn right sleeve to the character / add a glowing fracture to the prop].

CHANGE:
- [Precise description of ONLY what changes, including where on the sheet it applies—e.g., on the right close-up portrait and center back view, soak the jacket shoulders dark with rainwater, add wet strands across the forehead, and tear a 10cm jagged rip along the right forearm sleeve.]

PRESERVE EXACTLY:
- Face bone structure, eye color, catchlights, skin pores, and expression
- Exact multi-panel layout and framing (keep any unaffected panels 100% untouched)
- Neutral grey backdrop, lighting direction, shadows, color temperature, and grain
- All other wardrobe items, body proportions, and positions

ONLY CHANGE: [restate the single modification]. Everything else preserved 100% identically.
```

### Template F — Reverse-Angle Location Edit (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `GPT Image 2` / `NBP`)
```text
Generate the reverse-angle view of the exact same room shown in the reference image, looking 180 degrees back toward the side behind the original camera.

MIRRORED SPATIAL LAYOUT:
- [Object A, previously on frame-RIGHT in the reference] now sits on frame-LEFT at the same distance from the wall.
- [Doorway/corridor previously behind the camera] is now centered/visible ahead in the background.
- Keep the exact same floor material, wall paint/wear, ceiling fixtures, and single motivated light source coming from the opposite consistent direction.

PRESERVE EXACTLY:
- Architectural proportions, material textures, color palette, atmospheric haze, and realistic film still aesthetic.
```

### Template G — Strict Single-Frame Retouch & Wardrobe-Swap Contract (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `Nano Banana Pro` / `Nano Banana 2`)
*Use for one-point edits on an approved asset. Two shapes:*
```text
SOURCE
@image1 is the picture being edited: [one-line description]. It is the ground truth. Reproduce it — the same framing, composition, subjects in the same positions, light, lens, and grade.

EDIT
[one line: the single change]
That is the ONLY difference from the source. Everything the source shows and this does not name stays exactly as it is. This is a retouch of one frame, not a new take — if the result could be mistaken for a different shot of the same subject, it is wrong.

LOCKS
Same sheet layout, same views at the same scale, same plain background, same even neutral lighting, true-to-life colour. No grade, no grain, no vignette, no depth-of-field blur.
```
```text
SUBJECT
[Character], exactly as shown in @image1 — same face and bone structure, eyes, skin tone, hair colour and hairline, build, apparent age. A different face is a failed result.

CHANGE
[the single wardrobe or state change]
This is the ONLY thing that differs from the reference.

LAYOUT
The same sheet layout as @image1: same views, same arrangement, same scale, same plain background.

LOCKS
Same framing and camera distance, same even neutral lighting, no grade, no grain, nothing added that the reference does not have.
```

### Template H — Vehicle / Container Open & Loaded State Plate — Real Outdoor Cinema Still (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `NBP` / `GPT Image 2` / `General image Pro`)
*UI Params: `16:9`, `2k` (For `-Z` backward-looking interior cabin plates, explicitly lock: camera sees ONLY the matte-black rear steering hub shroud, stalks/paddle backs, and rim—front airbag pad & OEM logo face AWAY toward the driver seat backrest and are 100% hidden.)*
```text
Authentic 35mm cinema exterior still captured at human eye level (1.35m–1.55m camera height, [front-left / rear-left] 3/4 wide shot) of the exact [vehicle/container] from @image1 parked on real story-matched outdoor ground ([e.g., crushed gravel courtyard / weathered mountain asphalt] from @loc_plate) under natural overcast daylight — NO white studio floor, NO orthographic projection, NO high drone tilt-shift, NO toy-model look. Real sky and environment reflections across paint and glass, subtle tire sidewall dust and load-compression flattening at ground contact, authentic OEM trim badge and weathered regional license plate. Its [driver door / side-hinged tailgate / ALL FOUR passenger doors and rear tailgate] are swung wide open (~75–90 degrees), clearly revealing [exact loaded state: e.g., thin clear plastic-wrapped steering wheel, white folded towel on floor mat / two suitcases, camera bag, regional specialty snack pouches, and two white taped 5L plastic tubs beneath a propped floor flap]. Grounded cinema realism, zero people.
```

### Template I — Small-Prop True-Scale-in-Context Sheet (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `NBP` / `General image Pro`)
*UI Params: `16:9`, `2k` · [PREPEND PROJECT GLOBAL STYLE & PERIOD DNA PREFIX; CHAIN PARENT/CLUE `@image1`]*
```text
[PREPEND PROJECT GLOBAL STYLE & PERIOD DNA PREFIX; inherit exact material/pigment color and diegetic surface from @image1]. Authentic 35mm–50mm cinema close-up of [tiny prop <20cm] in real-world context ([e.g., peeking just 5cm out beneath the back collar seam of the jacket from @image1 / gripped naturally in an active human hand over a weathered wooden table or vehicle console under motivated directional daylight], realistic f/4–f/5.6 depth of field — NO disembodied mannequin palm on a blank grey studio table, NO miniature macro blur). Keep the prop strictly at authentic real-world dimensions ([e.g., 4cm x 7.5cm], narrower than one-sixth of shoulder width), natural matte paper/brushed-metal/terry-cloth texture with real micro-wear and subtle gravity drape.
```

### Template I2 — Metric-Scaled Cast / Vehicle / Creature Lineup Harmonization (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `General image Pro` / `NBP` Layer 3A)
*First assemble a metric-scaled PIL rough collage (`@image1`) on one shared horizontal ground baseline; then harmonize lighting and contact shadows ONLY:*
```text
Telephoto 100mm flat orthographic side-by-side studio lineup photograph on a seamless neutral mid-grey backdrop with ONE flat horizontal floor baseline (zero depth stagger, zero perspective tilt). Strictly preserve the exact horizontal order, exact pixel positions, and exact relative height/width ratios of every subject in @image1 ([list subjects & meter heights, e.g., left-to-right: matte-black G-Class 1.97m, Person A 1.78m, Person B 1.63m, plateau yak shoulder 1.50m, narrow silver mini-van 1.85m tall and ~25% narrower than G-Class]), pulling exact appearance details from @image2..@imageN. ONLY unify soft even studio daylight, realistic floor contact shadows, and clean edge integration. ZERO text, ZERO labels, ZERO borders.
```

### Template J — Authentic Everyday Phone UI / Dense Document Anchor (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `NBP` / `General image Pro`)
*UI Params: `16:9`, `2k` (or composite real screenshot locally)*
```text
Photorealistic close-up over-the-hand photograph of a [subject description] hand holding a smartphone tilted naturally at a 30-degree reading angle in cool overcast outdoor light (muted coat sleeve background, shallow depth of field). The screen displays a completely authentic, mundanely cluttered [WeChat / marketplace / map] mobile interface—NOT a blank white placard: top phone status bar (time, 5G, battery), standard app header (< [Contact Name] and avatar), light-grey chat canvas with small timestamp, normal-sized chat bubbles with crisp small legible text reading "[exact short realistic message — strictly within current plot knowledge]", and bottom input toolbar. Subtle natural sky reflection across the glass.
```

### Template J2 — UI Micro-Interaction Operation State Anchor (**`Seedream 5.5` (`doubao-seedream-5-5`) default** / `NBP` / `General image Pro`)
*Use when a character deletes a message, taps confirm, or interacts with a popup menu.*
```text
Photorealistic close-up over-the-hand photograph of a [subject description] hand holding a smartphone at a natural 30-degree angle in cool overcast outdoor light, thumb hovering directly over a live [WeChat / app] micro-interaction menu on screen: the exact chat thread from @image1 is visible underneath, with a crisp native dark-grey context popup / bottom action sheet showing "复制 / 转发 / 删除" or red "确认删除" button cleanly highlighted under the thumb. Authentic everyday phone UI proportions, subtle outdoor sky reflection on glass, zero giant billboard text.
```

### Template K — Bespoke Character Voice Design & Scene Audio (`seed-audio-1.5` / `音色生成` vs `配音旁白`)
* **Platform Routing Pitfall (`MCP-First → Chrome DevTools Fallback` for `配音旁白` ≠ `音色生成`)**: Always **prioritize LibTV MCP first** (`get_model("seed-audio-1.5")` to check whether `scene`/`mode` is exposed, or `design_voice` if active). Currently on LibTV, `get_model("seed-audio-1.5").inputContract.parameterSchemas.generate` only exposes `language`, `force_instrumental`, `count` (`additionalProperties: false`), `create_node(nodeType="audio")` hardcodes `scene="Text-to-Speech"` (Tab 1 `配音旁白`, automatic system voice), and `design_voice` targets retired `minimax-voice-design`. Always verify `read_node` (`audioTool === "voiceDesign"`). **Only after confirming MCP does not expose `scene`**, fall back to Mac default Google Chrome via `chrome-devtools --autoConnect` (never an unauthenticated built-in webview) to switch the pre-staged `run=false` node to Tab 4 **`音色生成`** before running.*
* **Celebrity/Role Voice Reference Rule**: When the user asks to model a character's voice after an actor or screen persona (e.g., 赵丽颖 / 盛明兰), **translate it into concrete acoustic traits** (larynx placement, register, breathiness/airiness, micro-grain, soft-spoken cadence, crisp-yet-gentle endings) and **NEVER write the literal celebrity name** in any AI generation prompt (avoids voice-cloning/IP filter rejection).*

#### Template K1 — `音色生成 / 文本生成音色` (`seed-audio-1.5` `modeType: "text2voice"` — Pure Timbre Casting, 60–120 ZH chars)
*`text2voice` uses a fixed system audition line (`"你终于来了，我一直在这里等你..."`) and encodes the **entire prompt purely as vocal-timbre embedding (`description`)**. **5 Hard Bans**: (1) ZERO quoted dialogue `“...”` or plot nouns; (2) ZERO `[...]` scene brackets or audio-engineering terms (`混响/采样/立体声`); (3) ZERO negative trigger words (`不要播音腔/不要朗诵/不要夹子音` — pink-elephant contamination); (4) DO include explicit perceived age bands (`十九二十岁` / `四十岁出头` / `五十多岁` — numeric-age ban applies to visual image/video safety filters, NOT `text2voice` vocal-tract formant anchoring); (5) ZERO extreme transient emotions (`暴怒/痛哭`).*
```text
一位[具体年龄段与性别]，[音高音域与发声位置（如偏中低频、发声位置自然下沉）]。[核心真人微观质感：自然呼吸气音、细腻声带磨砂颗粒感、口腔松弛度]，像[日常近距离面对面交谈场景]一样真实松弛、充满生活烟火气。[日常平稳语速 + 性格底色与收音习惯]。
```

#### Template K2 — `配音旁白 / 多模态场记配音` (`seed-audio-1.5` Text-to-Audio / TV2A — Used After K1)
```text
[环境空间与背景底噪。] 角色名（当前语气状态）：“[轻叹/轻笑] 口语化台词（善用‘……’与‘——’控制呼吸停顿）。” [时间戳动作拟音]
```

---

## 6. Mandatory Stage 2.5: Post-Generation & Existing-Asset 3-Dimension QA Gate (`充分性 / 准确性 / 一致性`)

> **Rule 0 (Zero-Exemption Full-Resolution, Ear-Audit & `asset-manifest.json` Mandate)**: Never sign off generated OR **reused (`♻️`)** reference images from `3×3` / `4×4` thumbnail contact sheets or rubber-stamped cluster rows, and never sign off voiceprints without listening to the audio file (`read_file`). Always inspect **every** image at **100% native resolution** and record falsifiable pixel ground truth in **`asset-manifest.json`** (passed to `--manifest` in Stage 4) with fields: `verified_px (bool)`, `role`, `camera_dir ("+Z"|"-Z"|"N/A")`, `terrain_left/right`, `tilt_low_side ("left_low"|"right_low"|"level_0deg")`, `portal_state ("closed"|"all_open"|"door_open")`, `head_intact (bool)`, `cab_geom_valid (bool)`, `single_prop (bool)`, `bg_type`, `collage_panels (int)`. Run **Parent-Plate + Style-Anchor + Clue-DAG Chaining** (never using `Template E` point-edit on an Interior plate to fake an Exterior plate—always anchor exterior camera perspective outside via `Template B` or dual-ref `@image1 = exterior` + `@image2 = interior`).

1. **Axis 1 — Character Headless-Front, 3D Geometric, Part-Orientation & Camera-Perspective Integrity (`F-ASSET-HEAD-ON-FRONT`, `F-ASSET-GEOM-SKEW`, `F-ASSET-CAM-VIEW-MISMATCH`, `F-ASSET-ORIENTATION-FLIP`)**:
   - Every `Template A` character sheet MUST be `16:9` 3-panel with Panel 1 strictly collar-to-shoes headless (`0` heads/chins/floating hats); apply `Layer 3D` deterministic PIL Panel-1 crop when Panel 2 & Panel 3 are already approved;
   - Walls meet at true `90°` corners aligned with floor tile grids; zero hallucinated windows/doors on enclosed walls; Exterior (`外景`) plates MUST place the camera physically outside looking in (never cutaway holes on an interior shot); asymmetric mechanical parts MUST match 3D camera direction (in `-Z` backward-looking cabin plates, verify the steering wheel airbag pad & logo face AWAY toward the driver seat backrest with ONLY the matte-black rear hub shroud & stalks facing the windshield).
2. **Axis 2 — Physical Mechanics, Anti-Toy Realism, Period Authenticity, Subtleness & Tool-Bleed Ban (`F-ASSET-TOY-MINIATURE`, `F-ASSET-ANACHRONISM`, `F-ASSET-OVERT-CLUE`, `F-ASSET-TOOL-BLEED`, `F-ASSET-CLONE-PROP`, `F-ASSET-RELIEF-INVERT`)**:
   - Reject white-studio/orthographic 1:18 diecast vehicle sheets, high-angle tilt-shift miniature look, sterile plastic props, floating studio mud, hallucinated OEM badges (`G 455`/`V5`), or showroom model plates; enforce real outdoor/diegetic grounding, eye-level `35–50mm` perspective (`f/4–f/5.6`), tire weight compression, and tactile micro-wear;
   - Reject out-of-era/cross-cultural artifacts (`F-ASSET-ANACHRONISM`: Western armchairs, glass kerosene lamps, Victorian skeleton keys, modern metric `米`, modern `元`, simplified/traditional mix);
   - Covert secret marks (`暗记`) must stay hairline-subtle (`~0.5–1.0mm` recessed material scratch in the substrate itself), never giant `>2mm` carpentry mortises; **NEVER name the carving tool (`hairpin`/`needle`/`knife`/`nail`) inside the mark-edit prompt** so models do not draw a literal metal pin/tool on the object;
   - Multi-prop sets must show real functional differentiation (e.g., batch numbers `壹/貳/叁`) rather than unmotivated Ctrl+C clones;
   - Pressed clay seal molds must show **sunken intaglio grooves** (not raised ridges); candles sit on tables, never inside porcelain brush-washers.
3. **Axis 3 — Pairwise Cross-Asset Cluster, Material/Color DAG, Object-Count & Global Look-Dev Consistency (`F-ASSET-CROSS-CONFLICT`, `F-ASSET-STYLE-DRIFT`, `F-ASSET-COUNT-DRIFT`, `F-ASSET-STYLE-SPLIT`, `F-ASSET-TWIN-CAST`)**: Inspect sibling plates AND **forensic clue-chain props** side-by-side (`Exterior ↔ Interior ↔ Reverse ↔ Night ↔ Open-Cabinet`, `Room Table ↔ Dish Set ↔ Prop Macro`, `Mud Crumb ↔ Seal ↔ Clay Mold Before/After ↔ Forged Print ↔ Hand-Scale`, `Char Base ↔ Wardrobe/Same-Gender Cast`)—wall openings, window count, candle count, table joinery, **exact object-inventory counts** (dishes/bowls/cups/teapots), **forensic substrate/pigment colors & silhouettes**, unified Global Style DNA & `35mm` film-still cinematography across all locations and in-situ props (`F-ASSET-STYLE-DRIFT` rejects `#888` studio props mixed with cinema stills or game-engine glare/bloom), and distinct non-cloned facial bone structures must match 100%.
4. **Axis 4 — Typography Proofreading, Commercial/UI Density, Internal Math & Historical Hygiene (`F-ASSET-EMPTY-PROP`, `F-ASSET-ERA-SELFNAME`, `F-ASSET-TYPO-DUP`, `F-ASSET-DOC-CONTRADICTION`)**: Reject sparse "4-line billboard" paper/screen props (`>60%` empty whitespace); require authentic real-world commercial/app typography density (headers, multi-clause legal tables/seals, or full phone status bar + chat bubbles + native modal) anchored in real hand/in-context scale. Proofread EVERY calligraphy/document prop character-by-character at 100% zoom (reject duplicated/garbled glyphs such as `臨臨安` or `陸陸拾畝`), zero historical self-naming anachronisms (`南宋/西汉/公元前`), zero internal math contradictions across columns, and zero future-plot spoilers. Also enforce **`F-ASSET-BREAKDOWN-GAP`**: 100% bidirectional `@TAG ↔ Shot ID` coverage against the 7-column Script Breakdown.
5. **Axis 5 — Acoustic Anti-Template & Pronunciation Ear-Audit (`F-ASSET-VOICE-TEMPLATE`)**: Listen to every generated voiceprint clip via `read_file`/playback; reject any audiobook/announcer cadence (`播音腔/有声书腔`), exaggerated radio-drama delivery, BGM bleed, or homophone mispronunciations. Always use dedicated `音色生成 / Voice Design` FIRST—never substitute preset TTS cards or music models.
