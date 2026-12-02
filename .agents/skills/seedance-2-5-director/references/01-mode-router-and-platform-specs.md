# 01 — Mode Router & Platform Specs

> Source tag: `[E1·官方平台/规格]` unless noted. Verify against the live platform before promising a limit.

## 1. Parameter surface (Higgsfield catalog)

| Parameter | Values | Notes |
|---|---|---|
| `mode` | `t2v` · `omni_reference` · `video_edit` · `video_extension` | default `t2v` |
| `duration` | 4–30 s | ignored in `video_edit` |
| `resolution` | `480p` · `720p` · `1080p` | no 4K |
| `generate_audio` | bool | default on |
| `bitrate_mode` | `standard` · `high` | |
| `extension_mode` | `forward` · `backward` | **required** for `video_extension`, not allowed otherwise |
| aspect ratio | `auto` · `21:9` · `16:9` · `4:3` · `1:1` · `3:4` · `9:16` | ignored in `video_edit`; follows the source in `video_extension` |
| media roles | `start_image` · `end_image` · image / video / audio references | `start_image` / `end_image` only in `omni_reference` |

## 2. Reference-count rules
- `t2v` takes **zero** references.
- `omni_reference` needs **at least one** (a start or end frame counts).
- Image references + start + end ≤ **30**; all materials ≤ **50**.
- Vendor figures: videos ≤ 10 (≤ 30 s total), audio ≤ 10 (≤ 30 s total).

## 3. Auto-locked parameters and billing traps
| Task | Aspect ratio | Duration |
|---|---|---|
| `video_edit` | locked to the input video | locked to about the input's length; **billed by master length** |
| first-frame / first+last-frame (`omni_reference`) | locked to the first image's ratio | settable |
| `video_extension` | locked to the input video | settable (the extension's own length) |

A 20-second master costs a 20-second render under `video_edit` no matter how small the edit.

## 4. Choosing 2.0 vs 2.5
| Need | Choose |
|---|---|
| 4K output or a genre hint | Seedance 2.0 |
| Clip longer than 15 s | Seedance 2.5 |
| More than a handful of references (up to 50) | Seedance 2.5 |
| Edit or extend an existing video | Seedance 2.5 |
| Fast single 8–12 s shot with a few references | Either; 2.0 is cheaper to iterate |

## 5. Dreamina-only features (not on the Higgsfield surface)
Ultra Long Video (180 s), mark-based video editing, and Clay Renderer exist in the Dreamina product but have no Higgsfield parameter. Never promise them on Higgsfield.

## 6. Hard limits not to over-promise
- Boundary frames connect **naturally, not pixel-identically**; review both sides of every seam.
- Extended-segment audio volume may differ slightly from the source.
- A source within 30 s extends by 4–30 s per operation; a single chain tops out near 60 s. Past that, re-anchor from the original references.
