# 01 — Reference Dependency Matrix & Asset Engineering

> **Core Principle**: A video prompt without verified reference engineering is a lottery. Before generating a single video frame, evaluate what reference assets the shot depends on, define each reference's `inherit` / `exclude` contract, and supply ready-to-use prompts to build any missing asset.

---

## 1. The 8-Type Reference Asset Taxonomy & Priority Matrix

Evaluate every shot against these 8 reference types and assign priority:
- **P0 (Must-Have)**: Without this asset, character/location/prop identity or shot geometry will reliably break.
- **P1 (Strongly Recommended)**: Dramatically cuts re-roll burn (from ~60:1 toward single-digit takes) and prevents cross-cut drift.
- **P2 (Optional)**: Useful for multi-episode standardization or signature style/camera motifs.

| # | Reference Type | Tag Pattern | When P0 (Mandatory) | When P1 / P2 | Target Aspect & Routing |
|---|---|---|---|---|---|
| 1 | **Character Identity Base** (Headless-Front 3-Panel Sheet) | `@char_<name>_v1` | Any character appearing in ≥2 shots or needing facial/costume consistency | P1 even for 1-shot hero close-ups | `16:9`, 2k · Soul 2.0 / AI Cast / Flux / GPT Image |
| 2 | **Character State Variant** (Wet / Bloodied / Injured / Outfit / Mid-Shot Transform) | `@char_<name>_wet`<br>`@char_<name>_before`<br>`@char_<name>_after` | Any costume change, injury, rain/wetness, or mid-shot transformation (attach BOTH `before` + `after`) | P1 if subtle dirt/sweat accumulates across scene | `16:9`, 2k–4k · Surgical Edit (`NBP` / `GPT Image 2`) + Mask onto Base |
| 3 | **Location 3/4 Spatial Plate** (+ Reverse Angle) | `@loc_<place>_main`<br>`@loc_<place>_rev` | Any recurring interior/exterior location, or any shot with moving camera / reverse angles | P1 for one-off establishing shots; split Day/Night/Rain as separate tags | `21:9` (scope) or `16:9`, 2k · Soul Cinema (main) + GPT Image 2 / NBP (reverse) |
| 4 | **Prop Multi-State Sheet** | `@prop_<item>_intact`<br>`@prop_<item>_damaged` | Any hero object held, inspected, broken, or glowing across ≥2 shots (e.g., weapon, key, device) | P2 for background set dressing | `1:1` or `3:4`, 2k–4k · NBP / GPT Image 2 (product context) |
| 5 | **Crowd Variety Lineup Sheet** | `@crowd_<group>` | Any shot with `>3` background people (prevents clone-army faces) | Skip if `≤3` total people | `16:9`, 2k · Soul 2.0 / GPT Image 2 |
| 6 | **First / Last Keyframe Still** | `@kf_start` / `@kf_end` | Pure I2V models (Runway, Veo I2V, Wan I2V), complex opening symmetry, or exact in-frame text/signage | P1 when opening pose is physically delicate | Match delivery aspect (`16:9` / `21:9` / `9:16`), 2k · Soul Cinema / NBP |
| 7 | **Motion / Camera Reference Clip** | `@vid_cam_<style>` | Repeatable signature camera moves (music video whip-pan, fight orbit) across ≥3 shots | P2 for standard narrative cuts | 3–10s clip · Video Ref slot |
| 8 | **Palette / Mood Board** | `@mood_<seq>` | Strict high-stylization grade (noir, neon-cyberpunk, period tint) across a whole sequence | P2 when Location Sheet already carries look | `16:9` / `21:9` · Style/Mood ref slot |

---

## 2. Character Sheet Engineering (Solving Identity Drift)

### 2.1 The Headless-Front 3-Panel Architecture
Never generate a character sheet with three full heads at different scales. Use:
1. **Left Panel — Headless Front Full-Body**: Stands straight facing camera, arms relaxed at sides, full figure head-to-feet—**with the head omitted/cropped above the collar** (or masked clean). *Why*: On wide/medium shots, video models mistakenly sample facial pixels from the tiny blurry full-body head instead of the close-up. Removing the front full-body head forces the model to pull face identity exclusively from Panel 3.
2. **Center Panel — Back Full-Body**: Same standing pose seen from behind (locks hair back-view, straps, coat vents, back wounds).
3. **Right Panel — Large 3/4 Face & Shoulders Portrait**: Turned slightly (~15–30° 3/4 view, NOT rigid passport straight-on), filling the right third cleanly.

### 2.2 The "Boring on Purpose" Rule & Catch-Lights
- **Neutral Backdrop & Even Soft Lighting**: Mid-grey (`#808080`–`#9A9A9A`) studio background, even soft non-dramatic light. Do **not** bake heavy film grain, extreme chiaroscuro, neon color washes, or anamorphic flares into the Identity Base—otherwise the character stops reacting to new scene lighting.
- **Living Eyes & Real Skin**: Require visible pores, asymmetric natural skin texture, zero beauty retouching, and **mandatory bright specular catch-lights in both pupils** (even on dark eyes). Dead eyes on the reference sheet cannot act in video.
- **Piano Test for Wardrobe**: Every extra button, layered scarf, complex print, or dangling jewelry piece consumes model rendering budget. Keep hero wardrobe to a clean, unmistakable silhouette + 1–2 signature identifiers.

### 2.3 Single-Pass Mask Rule & 10/10 Stress Test
- **Never run an identity base image through an AI editor twice in full.** Each full re-pass smooths skin pores into symmetrical plastic. Generate point changes (jacket swap, mud, scar, blood, prop-in-hand) via surgical edit (`NBP` first, `GPT Image 2` last resort), then **mask ONLY the changed region onto the untouched original sheet** in an image editor.
- **10/10 Stress Test Before Video Production**: Run 10 test generations across varied poses, scene lighting, and **co-actor two-shots** (many characters look stable alone and collapse next to another face). Only promote to `@approved` at 10/10 recognition.

### 2.4 State Splitting Protocol
Never mix states in one description or one asset. Create separate `@tags`:
- `@char_lin_v1` (dry coat) → `@char_lin_wet` (soaked coat, matted hair) → `@char_lin_injured` (bruised left cheek, torn sleeve).
- For **mid-shot transformations** (e.g., injury/mutation/suit-up happening inside one 10–15s video clip), attach **BOTH** `@char_before` and `@char_after` as separate reference slots and bind the transition point explicitly in `ACTION TIMING`.

---

## 3. Location, Reverse-Angle, Prop & Crowd Engineering

### 3.1 Location Spatial Plates (`3/4 View + Anchor + One Light Logic`)
- **Always shoot 3/4 perspective, never flat straight-on**: A flat front-on room looks like wallpaper and forces the model to hallucinate the room behind the camera. A 3/4 wide view teaches depth, ceiling/floor geometry, and corner exits.
- **Fixed Spatial Anchor**: Include at least one unmistakable landmark (pillar, hanging lamp, neon sign, workbench) so video prompts can anchor characters relative to it.
- **One Light Logic**: Establish one primary light source and consistent shadow direction. Split `Day` / `Night` / `Rain` / `Damaged` into separate location assets.
- **Two Proven Reverse-Angle Methods**:
  1. *Mirrored Surgical Edit (`GPT Image 2` or `NBP`)*: Explicitly spell out the mirrored object positions ("In the main view the sofa is on the right; in this reverse view from behind the counter, the sofa is on the LEFT and the entrance door is now ahead").
  2. *Empty-Walkthrough Video Capture*: Generate a 5–10s slow camera walk through the **empty** location from your 3/4 sheet → extract crisp screenshots of reverse angles → run a texture/lighting cleanup pass (`Seedream 4.5` / `NBP`) to build a complete 360° location pack.

### 3.2 Prop & Crowd Assets
- **Props**: Shoot on neutral concrete/grey studio surface (`NBP` or `GPT Image 2` for sharp material & readable typography). Split into intact / active / damaged / hidden states. Avoid brand logos (`plain unbranded matte surface`).
- **Crowd Lineup Sheet**: When a shot needs `>3` background extras, generate one horizontal lineup of 4–6 distinct silhouettes/ages/outfits on neutral grey and label it in-prompt as a `VARIETY reference` sampling pool (`do not clone one face`).

---

## 4. Mandatory `inherit` / `exclude` Reference Contract

Never write `"use image 1 as reference"`. Every attached reference must declare its exact scope inside `ACTIVE REFERENCES`:

| Asset Category | Standard `inherit` Clause | Standard `exclude` Clause |
|---|---|---|
| **Character Sheet** | `inherit ONLY character identity, facial bone structure, hair, build, and current wardrobe/state` | `exclude neutral grey backdrop, studio lighting, neutral standing pose, and panel layout` |
| **Location Plate** | `inherit ONLY architecture, spatial layout, surface materials, and primary light logic` | `DO NOT use as starting frame; exclude reference framing, camera angle, and color grade` |
| **Prop Sheet** | `inherit ONLY prop geometry, scale, material finish, and damage/glow state` | `exclude studio backdrop and overhead product angle` |
| **Crowd Variety** | `VARIETY REFERENCE ONLY — sample diverse silhouettes, outfits, and faces` | `exclude lineup standing pose, studio background, and cloning any single face` |
| **Start Frame (I2V)** | `frame-one exact composition, lighting, and initial pose` | *(none — drives frame 1 directly)* |

---

## 5. Ready-to-Use Reference Generation & Surgical-Edit Prompt Templates

Whenever a required `P0` or `P1` asset is missing, generate the exact prompt from these templates (set Aspect Ratio & Quality in platform UI, never inside prose):

### Template A — Headless-Front 3-Panel Character Identity Base (`Soul 2.0` / `Flux` / `GPT Image 2`)
*UI Params: `16:9`, `2k`, neutral studio*
```text
Three studio reference photographs of the exact same [observable build/type, NO numeric age] person arranged side by side on a flat, seamless neutral mid-grey studio backdrop, a film casting character sheet: on the left, a full-body front standing figure from collar to shoes with the head cleanly omitted above the neckline; in the center, a full-body back view of the exact same standing pose from head to heels showing back hair and rear garment structure; on the right, a large head-and-shoulders portrait in a slight three-quarter angle. The same real person in all three panels, identical body proportions and wardrobe consistent across all panels. Soft, even, neutral studio lighting with gentle natural shadow falloff, zero heavy film grain, zero color grading, real skin texture with visible pores, subtle asymmetries, no beauty retouching, and crisp bright catchlights in living eyes. [Subject physical descriptors: hair, facial structure, distinctive marks]. [Simple iconic wardrobe silhouette, minimal hardware, consistent in all panels]. Photorealistic studio photography, ARRI Alexa Mini LF clean digital capture, 50mm normal lens, crisp natural detail.
```

### Template B — 3/4 Location Spatial Plate (`Soul Cinema` / `Midjourney` / `Flux`)
*UI Params: `21:9` (or `16:9`), `2k`*
```text
High three-quarter wide architectural view looking diagonally across [location identity], camera positioned near a corner to reveal three walls, floor depth, ceiling height, and clear exit doorways. [Key spatial anchor object at specific side, e.g., worn steel workbench at left wall; tall rain-streaked window at far right]. [Empty deserted interior / street, still air, zero people if base plate]. Single motivated primary light source: [light source + exact direction + color temperature, e.g., cold overcast daylight from the right window casting soft directional shadows left]. Real weathered materials: [concrete, oxidized metal, damp wood, fabric finish]. Restrained naturalistic color palette of [60% dominant hue, 30% secondary hue, 10% practical accent]. Cinematic film still, grounded realistic textures, deep readable spatial geometry.
```

### Template C — Prop Multi-State Product Sheet (`NBP` / `GPT Image 2`)
*UI Params: `1:1` or `16:9` multi-angle, `2k–4k`*
```text
Photorealistic multi-angle studio product photographs of [prop name] arranged cleanly on a flat neutral mid-grey matte surface under soft even directional lighting: front view, side profile, three-quarter view, and material close-up. [Exact shape, dimensions relative to a human hand, core materials, surface wear, scratches, or active state details]. Plain unbranded surfaces with zero unintended text or logos [OR: exact quote in bold crisp lettering if story-critical]. Sharp focus front-to-back, 100mm macro photographic realism, true material speculars, clean isolated background with subtle natural contact shadows only.
```

### Template D — Crowd Variety Lineup Sheet (`Soul 2.0` / `GPT Image 2`)
*UI Params: `16:9`, `2k`*
```text
Horizontal lineup photograph of [5–6] visibly distinct ordinary people standing spaced apart on a neutral mid-grey studio backdrop, full-body front views. Deliberately varied heights, body builds, hairstyles, ages in appearance (from young adult to weathered senior, no numeric tags), and grounded everyday variations of [era/setting wardrobe]. Natural realistic skin, imperfect postures, flat neutral studio lighting, zero stylization, photographic casting pool.
```

### Template E — Surgical State Variant / Point Edit (`NBP` first, `GPT Image 2` fallback)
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

### Template F — Reverse-Angle Location Edit (`GPT Image 2` / `NBP`)
```text
Generate the reverse-angle view of the exact same room shown in the reference image, looking 180 degrees back toward the side behind the original camera.

MIRRORED SPATIAL LAYOUT:
- [Object A, previously on frame-RIGHT in the reference] now sits on frame-LEFT at the same distance from the wall.
- [Doorway/corridor previously behind the camera] is now centered/visible ahead in the background.
- Keep the exact same floor material, wall paint/wear, ceiling fixtures, and single motivated light source coming from the opposite consistent direction.

PRESERVE EXACTLY:
- Architectural proportions, material textures, color palette, atmospheric haze, and realistic film still aesthetic.
```
