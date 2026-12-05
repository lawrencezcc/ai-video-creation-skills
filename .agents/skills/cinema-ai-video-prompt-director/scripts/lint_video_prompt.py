#!/usr/bin/env python3
"""
Portable Preflight Linter for Cinema AI Video Prompts.

Zero external dependencies (Python 3 stdlib only). Delegates shared deterministic
timeline, shot-grammar, ref-scope, spatial, asset-manifest, and storyboard-sequence
checks to cinema_lint_core.py.

Usage:
    python3 lint_video_prompt.py --file path/to/prompt.txt
    python3 lint_video_prompt.py --file prompt.txt --manifest asset-manifest.json
    python3 lint_video_prompt.py --storyboard storyboard.md --manifest asset-manifest.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from cinema_lint_core import (  # noqa: E402
    SECTION_HEADER_PATTERNS,
    LintFinding,
    extract_section,
    extract_storyboard_prompts,
    lint_sequence,
    load_manifest,
    run_shared_checks,
)

NUMERIC_AGE_RE = re.compile(
    r"(?i)(?:\b\d{1,3}\s*(?:-|–)?\s*(?:yo|y/o|years?(?:\s+|-)old)\b|(?<!\d)\d{1,3}\s*岁)"
)
CONTEXT_LEAKAGE_PATTERNS = [
    (r"(?i)\b(?:same as before|from last shot|continues from|as above|previous scene)\b", "Cross-shot memory phrase"),
    (r"(?i)\bscene\s+\d+\b", "Scene number header leakage"),
    (r"上一镜同前|承接上镜|同上镜", "Chinese cross-shot memory phrase"),
]
SCENE_NUMBER_PATTERN = r"(?i)\bscene\s+\d+\b"
BOUNDARY_CONTINUITY_RE = re.compile(r"(?i)@video\s*\d*|\b(?:final|last|boundary)\s+frame\b")

UI_PARAM_CLUTTER_RE = re.compile(
    r"(?i)(?:--ar\s+\d+:\d+|--v\s+\d+|(?:^|[\s,(])(?:16:9|21:9|9:16|4:3|3:4|4K|8K|1080p|720p)(?:$|[\s,.)]))"
)
CONFLICTING_CAMERA_STATIC = re.compile(
    r"(?i)\b(?:locked\s+camera|static\s+camera|tripod\s+locked|camera\s+remains\s+still)\b"
)
CONFLICTING_CAMERA_MOVES = re.compile(
    r"(?i)\b(?:orbit(?:s|ing)?|whip\s*pan|dolly\s*in|zoom\s*in|tracking\s+shot|crane\s+up)\b"
)
VAGUE_PROXIMITY_RE = re.compile(
    r"(?i)\b(?:near\s+(?:the|a|an)\b|around\s+(?:the|a|an)\b|beside\s+(?:the|a|an)\b|somewhere\s+in\b|nearby)\b|附近|旁边"
)
RAW_EMOTION_RE = re.compile(
    r"(?i)\b(?:looking\s+(?:super|very|extremely)?\s*(?:sad|angry|mad|happy|shocked|scared|terrified|furious)|feels?\s+(?:sad|angry|scared|shocked))\b|看起来很(?:伤心|愤怒|生气|害怕|震惊)"
)
OPTICS_MM_RE = re.compile(r"(?i)\b(?:\d{2,3}\s*mm|f/\d(?:\.\d)?|iso\s*\d{3,5})\b")
FOV_DEGREE_RE = re.compile(
    r"(?i)\b(?:8|12|18|24|29|34|40|47|63|84|107|135)\s*(?:°|degrees?)|\bdiagonal\s+field\s+of\s+view\b"
)
FILTER_TRIGGER_RE = re.compile(
    r"(?i)\b(?:in\s+a\s+dark\s+(?:alley|room|hall|street|corridor)|dark\s+mood|jolting)\b"
)
NEGATIVE_PREFIX_CLAUSE_RE = re.compile(r"(?i)\bno\s+[a-z0-9_-]+(?:\s+[a-z0-9_-]+){0,3}")
TINY_PROP_RE = re.compile(r"(?i)(?:吊牌|hangtag|sticker|贴纸|badge)")
MACRO_DISPLAY_RE = re.compile(r"(?i)(?:微距|macro|特写|close-up|正面清晰|full[- ]frame)")


def lint_prompt(
    text: str,
    check_ui_clutter: bool = True,
    mode: str = "standalone",
    manifest: Optional[Dict[str, Any]] = None,
) -> List[LintFinding]:
    """Lint a single Cinema AI video prompt."""
    findings: List[LintFinding] = []
    stripped = text.strip()
    if not stripped:
        return [LintFinding(severity="ERROR", code="LINT-EMPTY", message="Prompt text is empty.")]

    # 1. Numeric age safety blocker (ERROR)
    for m in NUMERIC_AGE_RE.finditer(stripped):
        findings.append(
            LintFinding(
                severity="ERROR",
                code="F-NSFW-FP-AGE",
                message="Numeric age detected; triggers strict provider safety filters.",
                evidence=m.group(0),
                fix_hint="Replace with observable biological/biographical cues (e.g., 'lean young-adult frame', 'weathered adult').",
            )
        )

    # 2. Context leakage check (ERROR)
    extend_continuity = mode == "extend" and bool(BOUNDARY_CONTINUITY_RE.search(stripped))
    for pat, desc in CONTEXT_LEAKAGE_PATTERNS:
        if extend_continuity and pat != SCENE_NUMBER_PATTERN:
            continue
        m = re.search(pat, stripped)
        if m:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code="F-CONTEXT-LEAK",
                    message=f"{desc} detected; prompts must be sealed current-shot documents.",
                    evidence=m.group(0),
                    fix_hint="Remove backward reference and restate required facts explicitly in this shot.",
                )
            )

    # 3. Simultaneous camera conflict (ERROR)
    cam_block = extract_section(stripped, "CAMERA") or stripped
    if CONFLICTING_CAMERA_STATIC.search(cam_block) and CONFLICTING_CAMERA_MOVES.search(cam_block):
        cleaned_cam = re.sub(
            r"(?i)\bno\s+(?:orbit|whip(?:\s*pan)?|dolly(?:\s*in)?|zoom(?:\s*in)?|push(?:-in)?)\b",
            "",
            cam_block,
        )
        if CONFLICTING_CAMERA_STATIC.search(cleaned_cam) and CONFLICTING_CAMERA_MOVES.search(cleaned_cam):
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code="F-CAMERA-CONFLICT",
                    message="Conflicting static/locked camera and active camera movement in the same camera block.",
                    evidence=cam_block[:160],
                    fix_hint="Keep ONE primary camera state/move (or split into HARD CUT sub-shots).",
                )
            )
    if re.search(r"(?i)\borbit\s+and\s+(?:zoom|push|pan)\b", cam_block):
        findings.append(
            LintFinding(
                severity="ERROR",
                code="F-CAMERA-CONFLICT",
                message="Compound simultaneous camera movement ('orbit and zoom/push') causes motion collapse.",
                evidence=cam_block[:160],
                fix_hint="Select a single primary camera motion with explicit start and end framing.",
            )
        )

    # 4. Audio / music boundary check (ERROR)
    if not re.search(
        r"(?i)(?:\b(?:no\s+music|sfx\s+only|diegetic\s+sfx|no\s+background\s+music|music\s*:)\b|无配乐|无背景音乐|纯实景声|纯环境音|配乐\s*[:：])",
        stripped,
    ):
        findings.append(
            LintFinding(
                severity="ERROR",
                code="F-AUDIO-UNBOUNDED",
                message="Missing explicit audio/music boundary; video models frequently hallucinate unwanted BGM or captions.",
                fix_hint="Add an AUDIO section ending with 'Diegetic SFX only. No music. No subtitles.'",
            )
        )

    # 5. Bloated negative dump check (ERROR)
    neg_line_match = re.search(
        r"(?im)^(?:negative(?:\s+constraints)?\s*:?.*|.*,?\s*no\s+[^.\n]+(?:,\s*no\s+[^.\n]+){5,})$",
        stripped,
    )
    if neg_line_match:
        no_count = len(NEGATIVE_PREFIX_CLAUSE_RE.findall(neg_line_match.group(0)))
        if no_count >= 6:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code="F-NEGATIVE-BLOAT",
                    message=f"Bloated negative-only list ({no_count} 'no ...' clauses) dilutes attention and can summon unwanted concepts.",
                    evidence=neg_line_match.group(0)[:140],
                    fix_hint="State positive visual invariants first and keep only 1-2 targeted inline local locks.",
                )
            )

    # 6. UI parameter clutter check (WARNING)
    if check_ui_clutter:
        m = UI_PARAM_CLUTTER_RE.search(stripped)
        if m:
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code="W-UI-PARAM-IN-PROSE",
                    message="Platform UI parameter (aspect ratio / resolution / CLI flag) found inside prompt prose.",
                    evidence=m.group(0).strip(),
                    fix_hint="Set aspect ratio and resolution in the generator UI unless targeting a text-only wrapper.",
                )
            )

    # 7. Vague spatial proximity check (WARNING)
    for m in VAGUE_PROXIMITY_RE.finditer(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="F-SPATIAL-VAGUE",
                message="Vague spatial proximity word found; increases risk of teleporting or drifting blocking.",
                evidence=m.group(0),
                fix_hint="Replace with measurable meter distance or physical contact.",
            )
        )

    # 8. Raw emotion adjective check (WARNING)
    for m in RAW_EMOTION_RE.finditer(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="F-ACT-EMOTION-LABEL",
                message="Raw emotion adjective detected; triggers theatrical mugging instead of truthful acting.",
                evidence=m.group(0),
                fix_hint="Translate emotion into muscle tension, breath, Eye Life, and interrupted physical business.",
            )
        )

    # 9. Optics mm/f-stop without FOV degrees (WARNING)
    if OPTICS_MM_RE.search(stripped) and not FOV_DEGREE_RE.search(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="F-OPTICS-NO-FOV",
                message="Camera millimeter/f-stop metadata used without diagonal FOV degrees (8°-135°).",
                fix_hint="Specify diagonal FOV (e.g., '29° diagonal field of view') + physical distance.",
            )
        )

    # 10. Filter-trigger wording (WARNING)
    for m in FILTER_TRIGGER_RE.finditer(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="W-FILTER-TRIGGER",
                message="Phrase carries elevated content-filter or underexposure risk.",
                evidence=m.group(0),
                fix_hint="Prefer 'low key', 'deep shadow', or 'rapid motion' over standalone 'dark' or 'jolting'.",
            )
        )

    # 11. Tiny prop scale-risk check (WARNING)
    if TINY_PROP_RE.search(stripped) and MACRO_DISPLAY_RE.search(stripped) and not re.search(
        r"(?i)(?:3\.5\s*[×x]\s*6\.5|4\s*[×x]\s*7\.5|4\s*[×x]\s*8\.5|true[- ]scale|human[- ]scale|真实比例|小尺寸|微型)",
        stripped,
    ):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="F-PROP-SCALE-RISK",
                message="Small prop (<20cm) paired with macro/close-up wording without explicit real-world scale anchor.",
                fix_hint="Attach a true-scale-in-context reference sheet and state real physical dimensions relative to collar/hand.",
            )
        )

    # 12. Shared deterministic timeline, shot-grammar, ref-scope, spatial & manifest checks
    findings.extend(run_shared_checks(stripped, prefix="F", manifest=manifest, mode=mode))

    # 13. Structural coverage info
    present = [sec for sec, pat in SECTION_HEADER_PATTERNS.items() if re.search(rf"(?im)^{pat}\b", stripped)]
    findings.append(
        LintFinding(
            severity="INFO",
            code="COVERAGE",
            message=f"Matched {len(present)}/{len(SECTION_HEADER_PATTERNS)} optional director headers (prose & multi-shot shapes are valid without all headers).",
        )
    )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight linter for Cinema AI Video Prompts")
    parser.add_argument("--file", "-f", type=Path, help="Path to prompt file (reads stdin if omitted)")
    parser.add_argument("--storyboard", "-s", type=Path, help="Lint every ```text block in a storyboard markdown + cross-clip sequence")
    parser.add_argument("--manifest", "-m", type=Path, help="Optional pixel-verified Asset Manifest JSON path")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON")
    parser.add_argument(
        "--mode",
        choices=["standalone", "extend"],
        default="standalone",
        help="'extend' allows @video / boundary-frame continuity phrasing for video-extension prompts",
    )
    parser.add_argument("--allow-ui-params", action="store_true", help="Do not warn on aspect/resolution tokens in prose")
    args = parser.parse_args()

    try:
        manifest = load_manifest(args.manifest)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        err_f = LintFinding(
            severity="ERROR",
            code="F-MANIFEST-INVALID",
            message=f"Failed to load manifest '{args.manifest}': {exc}",
        )
        if args.json:
            print(json.dumps({"ok": False, "error_count": 1, "warning_count": 0, "findings": [asdict(err_f)]}, ensure_ascii=False, indent=2))
        else:
            print(f"[FAIL] {err_f.code}: {err_f.message}")
        return 1

    if args.storyboard:
        try:
            clips = extract_storyboard_prompts(args.storyboard)
        except (OSError, ValueError) as exc:
            err_f = LintFinding(
                severity="ERROR",
                code="F-STORYBOARD-PARSE",
                message=f"Failed to parse storyboard '{args.storyboard}': {exc}",
            )
            if args.json:
                print(json.dumps({"ok": False, "error_count": 1, "warning_count": 0, "clips": [], "sequence_findings": [asdict(err_f)]}, ensure_ascii=False, indent=2))
            else:
                print(f"[FAIL] {err_f.code}: {err_f.message}")
            return 1
        if not clips:
            err_f = LintFinding(
                severity="ERROR",
                code="F-EMPTY-STORYBOARD",
                message=f"No fenced prompt blocks (```text) found in storyboard '{args.storyboard}'.",
            )
            if args.json:
                print(json.dumps({"ok": False, "error_count": 1, "warning_count": 0, "clips": [], "sequence_findings": [asdict(err_f)]}, ensure_ascii=False, indent=2))
            else:
                print(f"[FAIL] {err_f.code}: {err_f.message}")
            return 1
        all_results = []
        total_err = 0
        total_warn = 0
        for label, ptext in clips:
            flist = lint_prompt(ptext, check_ui_clutter=not args.allow_ui_params, mode=args.mode, manifest=manifest)
            errs = [f for f in flist if f.severity == "ERROR"]
            warns = [f for f in flist if f.severity == "WARNING"]
            total_err += len(errs)
            total_warn += len(warns)
            all_results.append({"label": label, "findings": flist, "errors": len(errs), "warnings": len(warns)})
        seq_findings = lint_sequence(clips, manifest=manifest, prefix="F")
        total_err += sum(1 for f in seq_findings if f.severity == "ERROR")
        total_warn += sum(1 for f in seq_findings if f.severity == "WARNING")
        if args.json:
            print(
                json.dumps(
                    {
                        "ok": total_err == 0,
                        "error_count": total_err,
                        "warning_count": total_warn,
                        "clips": [
                            {
                                "label": r["label"],
                                "error_count": r["errors"],
                                "warning_count": r["warnings"],
                                "findings": [asdict(x) for x in r["findings"]],
                            }
                            for r in all_results
                        ],
                        "sequence_findings": [asdict(x) for x in seq_findings],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            status = "PASS" if total_err == 0 else "FAIL"
            print(f"[{status}] Storyboard Clips: {len(clips)} | Total Errors: {total_err} | Total Warnings: {total_warn}")
            for r in all_results:
                cstatus = "PASS" if r["errors"] == 0 else "FAIL"
                print(f"\n--- {r['label']} [{cstatus}] Errors: {r['errors']} | Warnings: {r['warnings']} ---")
                for f in r["findings"]:
                    if f.severity == "INFO":
                        continue
                    print(f"  [{f.severity}] {f.code}: {f.message}")
            if seq_findings:
                print("\n--- SEQUENCE CHECKS ---")
                for f in seq_findings:
                    print(f"  [{f.severity}] {f.code}: {f.message}")
        return 1 if total_err else 0

    text = args.file.read_text(encoding="utf-8") if args.file else sys.stdin.read()
    findings = lint_prompt(text, check_ui_clutter=not args.allow_ui_params, mode=args.mode, manifest=manifest)
    errors = [f for f in findings if f.severity == "ERROR"]
    warnings = [f for f in findings if f.severity == "WARNING"]

    if args.json:
        print(
            json.dumps(
                {
                    "ok": len(errors) == 0,
                    "error_count": len(errors),
                    "warning_count": len(warnings),
                    "findings": [asdict(f) for f in findings],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        status = "PASS" if not errors else "FAIL"
        print(f"[{status}] Errors: {len(errors)} | Warnings: {len(warnings)}")
        for f in findings:
            line = f"  [{f.severity}] {f.code}: {f.message}"
            if f.evidence:
                line += f" (evidence: {f.evidence!r})"
            print(line)
            if f.fix_hint:
                print(f"      -> Fix: {f.fix_hint}")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
