# 05 — AI-VFX Pipeline & Troubleshooting

## 1. Images first, then video `[E3]`
A bad still cannot be rescued by the video prompt. Build assets once, reference them in every shot.

| Asset class | Model | Reason |
|---|---|---|
| Human character sheet, face match, small fixes | Nano Banana Pro / 2 | Strongest face match; holds inputs best for one-line edits |
| Creatures, atmospheric or stylized 3D plates | Seedream 5.0 Pro | Strong creatures and cinematic register |
| Clothing and wardrobe swaps | GPT Image 2.0 / 2.5 | Handles garments best |
| Live-action locations and cast | Soul Cinema / Location / Cast | Most cinematic; batch cheap, select by light |

- **Face-lock crop**: crop heads out of full-body panels so the close-up is the only face source.
- **Creature dual close-up**: full body + head closed + head open.
- **Size-ref frame**: pair image with human-height comparisons; save as its own asset; add `if scale is uncertain, render smaller`.
- **Single-frame retouch**: `SOURCE / EDIT / LOCKS`; one-line fixes; mask only the changed region back onto the untouched base.

## 2. Craft rules from public work `[E2]`
- **Stylized 3D**: one exaggerated feature per character; fidelity moves into cloth; lifted tinted shadows, no pure black; `NOT claymation and NOT stop motion`.
- **Constructive anatomy**: build a four-fingered hand digit by digit.
- **Mannequin framing** instead of "tear off / undress" vocabulary.
- **Whip-pan masking** for impossible state changes.
- **Plate-light override** and **active-ref contamination ban**.
- **Percentage color budgets** (`70% / 20% / 10%`).

## 3. Twelve-point Seedance 2.5 preflight
1. Mode matches intent. 2. Duration 4–30 s. 3. Resolution ≤1080p. 4. `extension_mode` only for extension. 5. Reference counts within caps. 6. Each reference has role + fidelity grade. 7. Place refs decoupled; plate light overridden if needed. 8. FOV degree per cut. 9. Cut timestamps cover the full duration. 10. Audio stance outside parentheses. 11. No numeric ages. 12. Positive locks last.

## 4. Error diagnosis
| Code | Symptom | Fix |
|---|---|---|
| `S25-4K-UNSUPPORTED` | 4K requested | Use ≤1080p or route to Seedance 2.0 |
| `S25-DURATION-RANGE` | <4 s or >30 s | Clamp to 4–30 s |
| `S25-EDIT-DURATION-IGNORED` | Expecting duration control in `video_edit` | Trim master first |
| `S25-EXT-MODE-REQUIRED` / `FORBIDDEN` | Wrong extension flag | Set only for `video_extension` |
| `S25-REF-BUDGET` / `REF-STABILITY` | Too many / zero refs | Merge, drop inactive refs |
| `S25-NO-MUSIC-IN-PARENS` | Unwanted music appears | Move suppression outside `()` |
| `S25-DREAMINA-BRACKET-SFX` | SFX in `()` | Move to `<>` |
| `S25-CONTEXT-LEAK` | "continues from" in standalone | Restate facts or use extension |
| `S25-AGE-SAFETY` | Numeric age | Observable cues |
| `S25-AUDIO-UNBOUNDED` | Missing audio stance | Add diegetic-only line |
| `S25-JSON-INVALID` | Broken JSON | Fix syntax |
| `S25-OPTICS-NO-FOV` | mm without degrees | Degree first |
| `S25-GENRE-HINT` | 2.0-only parameter | Put genre in the style clause |

## 5. Stop rules
- Same flaw twice → rewrite the responsible block.
- **Four-batch ceiling**: same defect in four batches → prompt or source fault.
- 10–15 attempts → the shot is overloaded; split by job.
