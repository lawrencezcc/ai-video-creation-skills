# Seedance 2.5 Output Templates

Set resolution, aspect ratio, `duration`, and `bitrate_mode` as run parameters, not in prose.

---

## 1. Deliverable wrapper card
```text
Run parameters: mode=<t2v|omni_reference|video_edit|video_extension> · extension_mode=<forward|backward|—>
duration=<4–30>s · resolution=<480p|720p|1080p> · aspect=<ratio> · references=<N images / N videos / N audio>
Dialect: <prose | JSON | Dreamina brackets>
Preflight: python3 .agents/skills/seedance-2-5-director/scripts/lint_seedance25_prompt.py --file <path> --mode <mode> ...
```
Then: copy-ready prompt (one code block) → 2–3 risks with one-line fixes.

---

## 2. Multi-shot `omni_reference` (prose default)
```text
SCENE CONTEXT
Location: [place, time]. Present in frame: [exact people]. [One-sentence dramatic event.]

ACTIVE REFERENCES
@Image 1 — place reference only: [geometry, materials, light direction]. Not the rendering target; framing is set by OPTICS and CAMERA.
@Image 2 [Name]: [one visible marker]. 100% matches the reference.

LOCATION MAP
[Foreground / midground / background, light direction.]

FIRST FRAME / BLOCKING
[Frame-zero staging with every subject already in position.]

FORMAT MODE
Timed multishot, [N] hard cuts, total [T] seconds, real time.
0.0s–Xs — CUT 1
Xs–Ys — CUT 2
Hard cuts land only at the stated points.

OPTICS
CUT 1 — [FOV]° [shot type], no drift mid-segment.

CAMERA
CUT 1: [position, one move, end framing].

ACTION
CUT 1 (0.0s–Xs): [≤3 sentences, contact first, then motion.]

PERFORMANCE
[Observable behavior, eye life, micro-pauses.]

PHYSICS
[Weight, contact, cloth/liquid response.]

LIGHTING
[Single motivated source, direction, color temperature.]

AUDIO
[Per-cut sound and quoted lines.] Diegetic sound only. No music. No subtitles.

STYLE
[Look, grain, shutter, palette.]

POSITIVE LOCKS
[Identity, counts, continuity invariants.]
```

---

## 3. `video_extension` (`@video1` boundary contract)
```text
SCENE CONTEXT
[What happens next, who is present.]

ACTIVE REFERENCES
@video1: this sequence begins on the exact final frame of the clip — same pose, wardrobe, light, and framing continue with no jump.   (backward: ends on the exact first frame)
@Image 1 [Name]: 100% matches the reference.

FORMAT MODE
One continuous [T]-second shot, real time.

OPTICS / CAMERA / ACTION / AUDIO / POSITIVE LOCKS
[As in the multi-shot skeleton.]
```

---

## 4. `video_edit` scoped order  /  v2v transform
```text
MASTER
@video1 is the master. Its timeline, camera, and performance stay untouched.

SCOPE
Change applies only from [start]s to [end]s.   (or: for the whole clip)

PRESERVE
[Everything that must not change.]

CHANGE
[One scoped change.]
```
```text
v2v (omni_reference, duration = source length):
@video1 is the plate. Inherit its timing, camera, and body performance frame for frame; change only [identity/wardrobe/prop]. @Image 1 [Name] 100% matches the reference.
```

---

## 5. JSON template
```json
{
  "scene_context": "",
  "output_settings": {"format": "", "duration_seconds": 0, "take": "", "camera": "", "speech": "", "graphics": "no subtitles, no on-screen text, no music"},
  "active_references": {"@Ref": "role, fidelity"},
  "first_frame_and_blocking": "",
  "action": [{"time": "0.0-3.0", "beat": ""}],
  "dialogue": [{"speaker": "", "delivery": "", "line": ""}],
  "physics_and_light": "",
  "audio": "Diegetic sound only. No music.",
  "positive_constraints": []
}
```

---

## 6. Dreamina bracket add-on
```text
AUDIO
Music: (warm solo piano, low volume)
<kettle hiss, chair scrape>
{Language: English. "Exact quoted line."}
No subtitles.
```
Never write a music suppression inside `( )`.
