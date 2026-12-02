# Worked Examples (100% original scenarios)

Each example lists its preflight flags on the `Lint flags:` line and passes the linter with zero errors and zero warnings.

---

## Example 1 — 24 s, 5-cut `omni_reference` live-action multi-shot (prose default)

Lint flags: `--mode omni_reference --duration 24 --resolution 720p --image-refs 4`

```text
SCENE CONTEXT
Location: a lighthouse keeper's kitchen at dusk, storm gathering outside. Present in frame: exactly two people, Odile and Tomas. Odile realizes the radio has gone silent and quietly asks Tomas to check the lamp room.

ACTIVE REFERENCES
@Image 1 — place reference only: kitchen geometry, stone walls, wooden table, window position, and light direction. It is not the rendering target; framing is set entirely by OPTICS and CAMERA. The plate shows a lit oil lamp on the table; in this sequence the lamp is out and the room is lit only by the window.
@Image 2 Odile: weathered adult, grey braid, mustard cardigan. 100% matches the reference.
@Image 3 Tomas: lean young-adult frame, navy wool cap, oilskin coat. 100% matches the reference.
@Image 4 Radio: matte green steel field radio, one brass dial. 100% matches the reference.

LOCATION MAP
Window at frame-left with grey storm light; wooden table at center with the radio; stove at frame-right, cold; doorway to the stairs at far back.

FIRST FRAME / BLOCKING
Both people are already in position: Odile seated at the table with her palm on the radio, Tomas standing at the stove with his back half turned.

FORMAT MODE
Timed multishot, five hard cuts, total 24 seconds, real time.
0.0s–4.0s — CUT 1
4.0s–9.0s — CUT 2
9.0s–14.0s — CUT 3
14.0s–19.5s — CUT 4
19.5s–24.0s — CUT 5
Hard cuts land only at the stated points.

OPTICS
CUT 1 — 63° wide-normal, no drift mid-segment.
CUT 2 — 12° extreme close-up on the brass dial, no drift mid-segment.
CUT 3 — 29° portrait of Odile, no drift mid-segment.
CUT 4 — 47° [50mm] two-shot, no drift mid-segment.
CUT 5 — 84° wide on the doorway, no drift mid-segment.

CAMERA
CUT 1: tripod at eye level 3 meters from the table, locked off.
CUT 2: tripod 0.4 meters from the dial, locked off.
CUT 3: shoulder height, slow 0.3-meter push-in as she speaks.
CUT 4: tripod at chest height, locked off, both faces on the thirds.
CUT 5: low at the stove, locked off, framing the stair doorway.

ACTION
CUT 1 (0.0s–4.0s): Odile's palm rests flat on the radio while she watches the window. Tomas turns his cap in both hands.
CUT 2 (4.0s–9.0s): The brass dial needle trembles, then drops to rest at zero. Odile's thumb presses the dial once.
CUT 3 (9.0s–14.0s): Odile lifts her eyes to Tomas and holds the beat before speaking. Her jaw tightens once.
CUT 4 (14.0s–19.5s): Tomas answers with a small nod and pulls his cap on. Odile folds her hands over the radio.
CUT 5 (19.5s–24.0s): Tomas climbs through the doorway into the dark stairwell, his boots ringing on stone. The door swings to a slow stop behind him.

PERFORMANCE
Odile is controlled and still; her eyes lead every reaction, with one slow blink before she speaks. Tomas avoids her gaze, then meets it once, briefly.

PHYSICS
The needle has real spring weight and settles with a small bounce. Wool and oilskin move a beat behind each body turn. Boots strike stone with audible weight.

LIGHTING
Grey storm light enters from the window at frame-left and falls across the table toward frame-right; camera sits on the shadow side. Exposure protects skin midtones while the stairwell falls into deep shadow. Cold blue-grey kitchen palette; the two worlds inside and outside never mix in one shot.

AUDIO
Wind against the shutters, a low stove tick, boots on stone.
CUT 3 (9.0s–14.0s), quiet and level:
ODILE: "Go and see if the lamp still turns."
Phonetic: "oh-DEEL" for her name when spoken — stress on the second syllable.
Diegetic sound only. No music. No subtitles.

STYLE
Photorealistic live-action, anamorphic character, 24fps, 180-degree shutter motion blur, fine film grain, soft highlight roll-off.

POSITIVE LOCKS
@Image 2 and @Image 3 stay identical to their references in every cut. Exactly two people appear. The oil lamp stays out. The radio is the only prop on the table.
```

---

## Example 2 — 15 s forward `video_extension` with `@video1` boundary contract

Lint flags: `--mode video_extension --extension-mode forward --duration 15 --resolution 480p --image-refs 1 --video-refs 1`

```text
SCENE CONTEXT
Location: a rooftop greenhouse at night. Present in frame: Odile, alone. She waters the last tray of seedlings and finds one that has bloomed overnight.

ACTIVE REFERENCES
@video1: this sequence begins on the exact final frame of the clip — Odile standing at the tray with the watering can raised, same cardigan, same blue night light, same framing. Pose, light, and framing continue with no jump.
@Image 1 Odile: weathered adult, grey braid, mustard cardigan. 100% matches the reference.

FORMAT MODE
One continuous 15-second shot, real time. The camera does not cut on its own.

OPTICS
29° portrait, shallow depth of field, no drift mid-shot.

CAMERA
Chest height, 2 meters from Odile, a slow 20-degree arc to the left across the whole shot, ending on her profile with the tray sharp in the foreground.

ACTION
0.0s–5.0s — Odile tips the can and water runs over the seedlings; her eyes follow the drops.
5.0s–10.0s — Her eyes stop on one tray cell. A single white bloom has opened. Her hand freezes mid-pour.
10.0s–15.0s — She sets the can down on the bench, bends to the bloom, and holds a small private smile.

PHYSICS
Water beads and rolls off the leaves; the can's weight shifts her wrist as it empties; condensation on the glass slides down in slow lines.

LIGHTING
Cold blue night light through the glass roof from frame-right; a warm practical bulb over the bench at frame-left gives a thin amber rim along her cheek. Camera on the shadow side.

AUDIO
Dripping water, glass ticking as it cools, one soft exhale.
Diegetic sound only. No music. No subtitles.

POSITIVE LOCKS
@Image 1 stays identical to the reference in every frame. Exactly one person appears. The greenhouse layout and the single bloom stay fixed.
```

---

## Example 3 — 15 s `omni_reference`, strict JSON dialect

Lint flags: `--mode omni_reference --format json --duration 15 --resolution 1080p --image-refs 2`

```text
{
  "scene_context": "A night-market fishmonger, Pavel, is counting the day's coins when a stranger leaves a sealed envelope on his counter and walks away. He weighs it in his palm and decides not to open it.",
  "output_settings": {
    "format": "vertical",
    "duration_seconds": 15,
    "take": "single continuous take, real time",
    "camera": "handheld at chest height, shoulder-mounted, subtle operator breathing, 47° [50mm] normal field of view",
    "speech": "no spoken dialogue",
    "graphics": "no subtitles, no on-screen text, no music"
  },
  "active_references": {
    "@Image 1 Pavel": "weathered adult, rolled sleeves, rubber apron; 100% matches the reference",
    "@Image 2 Market stall": "place reference only: stall geometry, string lights, crate layout; not the rendering target"
  },
  "first_frame_and_blocking": "Pavel stands behind the counter with a coin stack under his right hand; the envelope is not yet on the counter.",
  "action": [
    {"time": "0.0-4.0", "beat": "Pavel stacks coins, lips moving as he counts. A hand enters frame-left and sets the envelope down."},
    {"time": "4.0-9.0", "beat": "Pavel's eyes lift and track the departing figure; his thumb rests on the envelope."},
    {"time": "9.0-15.0", "beat": "He weighs the envelope in his palm, slides it under the coin tray, and goes back to counting."}
  ],
  "dialogue": [],
  "physics_and_light": "Coins ring against each other with real weight; string lights sway slightly in a draft; warm tungsten bulbs from above, camera on the shadow side.",
  "audio": "Crowd murmur, frying oil, coin clink. Diegetic sound only. No music.",
  "positive_constraints": [
    "Pavel stays identical to his reference in every frame",
    "exactly one person is in focus",
    "the envelope stays sealed"
  ]
}
```

---

## Example 4 — 10 s `video_edit` scoped order with Dreamina bracket audio

Lint flags: `--mode video_edit --audio-syntax dreamina --video-refs 1`

```text
MASTER
@video1 is the master: a kitchen scene where Odile pours tea. Its timeline, camera, and performance stay untouched.

SCOPE
The change applies only from 4.0s to 7.0s.

PRESERVE
Odile's face, hands, and cardigan; the camera move; the table and cups; the window light; all dialogue timing.

CHANGE
The wall behind her turns from white plaster to deep green tile, then returns to white plaster at 7.0s.

AUDIO
Music: (warm solo piano, low volume)
<kettle hiss, cup set on saucer>
{Language: English. "The tea is ready."}
No subtitles.
```
