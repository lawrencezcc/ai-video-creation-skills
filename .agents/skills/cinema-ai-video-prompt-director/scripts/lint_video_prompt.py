#!/usr/bin/env python3
"""
Portable Preflight Linter for Cinema AI Video Prompts.

Zero external dependencies (Python 3 stdlib only). Checks video generation
prompts against the 20-Point Quality Gate derived from the Hell Grind
production methodology and cross-model video generation best practices.

Usage:
    python3 lint_video_prompt.py --file path/to/prompt.txt
    python3 lint_video_prompt.py --file prompt.txt --json
    cat prompt.txt | python3 lint_video_prompt.py
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List


@dataclass
class LintFinding:
    severity: str  # "ERROR" | "WARNING" | "INFO"
    code: str
    message: str
    evidence: str = ""
    fix_hint: str = ""


NUMERIC_AGE_RE = re.compile(
    r"(?i)(?:\b\d{1,3}\s*(?:-|–)?\s*(?:yo|y/o|years?(?:\s+|-)old)\b|\b\d{1,3}\s*岁)"
)

CONTEXT_LEAKAGE_PATTERNS = [
    (r"(?i)\b(?:same as before|from last shot|continues from|as above|previous scene)\b", "Cross-shot memory phrase"),
    (r"(?i)\bscene\s+\d+\b", "Scene number header leakage"),  # keep equal to SCENE_NUMBER_PATTERN
    (r"上一镜同前|承接上镜|同上镜", "Chinese cross-shot memory phrase"),
]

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

BOUNDARY_CONTINUITY_RE = re.compile(
    r"(?i)@video\s*\d*|\b(?:final|last|boundary)\s+frame\b"
)
SCENE_NUMBER_PATTERN = r"(?i)\bscene\s+\d+\b"

FILTER_TRIGGER_RE = re.compile(
    r"(?i)\b(?:in\s+a\s+dark\s+(?:alley|room|hall|street|corridor)|dark\s+mood|jolting)\b"
)

NEGATIVE_PREFIX_CLAUSE_RE = re.compile(r"(?i)\bno\s+[a-z0-9_-]+(?:\s+[a-z0-9_-]+){0,3}")

EXPECTED_SECTIONS = [
    "SCENE CONTEXT",
    "ACTIVE REFERENCES",
    "GEO SPATIAL LAYOUT",
    "FIRST FRAME",
    "FORMAT MODE",
    "OPTICS",
    "CAMERA",
    "ACTION TIMING",
    "PHYSICS",
    "LIGHTING",
    "AUDIO",
    "CHARACTER ACTING",
    "POSITIVE CONSTRAINTS",
]


def _extract_sections(text: str, header: str) -> List[str]:
    pattern = re.compile(
        rf"(?im)^{re.escape(header)}[^\n]*\n(.*?)(?=^(?:[A-Z][A-Z0-9 &/:-]{{3,}}|HARD CUT\b[^\n]*|SHOT\s+[A-Z0-9]+\b[^\n]*)$|\Z)",
        re.DOTALL,
    )
    return [m.group(1).strip() for m in pattern.finditer(text) if m.group(1).strip()]


def _extract_section(text: str, header: str) -> str:
    sections = _extract_sections(text, header)
    return "\n".join(sections)


def lint_prompt(
    text: str, check_ui_clutter: bool = True, mode: str = "standalone"
) -> List[LintFinding]:
    findings: List[LintFinding] = []
    stripped = text.strip()
    if not stripped:
        return [
            LintFinding(
                severity="ERROR",
                code="LINT-EMPTY",
                message="Prompt text is empty.",
            )
        ]

    # 1. Numeric age check (ERROR — content-filter safety blocker)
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
        # Extension mode legitimately anchors on the attached source clip's boundary frame;
        # scene-number header leakage stays banned in every mode.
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
    cam_block = _extract_section(stripped, "CAMERA") or stripped
    if CONFLICTING_CAMERA_STATIC.search(cam_block) and CONFLICTING_CAMERA_MOVES.search(cam_block):
        # Allow explicit "no push, no zoom, no whip" negations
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

    # Check compound unsplit camera moves like "orbit and zoom in"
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

    # 4. Audio / music boundary check (ERROR if missing explicit music/audio stance)
    if not re.search(r"(?i)\b(?:no\s+music|sfx\s+only|diegetic\s+sfx|no\s+background\s+music|music\s*:|配乐|纯环境音)\b", stripped):
        findings.append(
            LintFinding(
                severity="ERROR",
                code="F-AUDIO-UNBOUNDED",
                message="Missing explicit audio/music boundary; video models frequently hallucinate unwanted BGM or captions.",
                fix_hint="Add an AUDIO section ending with 'Diegetic SFX only. No music. No subtitles.'",
            )
        )

    # 5. Bloated negative dump check (ERROR if >6 'no X' clauses in trailing Negative line/block)
    neg_line_match = re.search(r"(?im)^(?:negative(?:\s+constraints)?\s*:?.*|.*,?\s*no\s+[^.\n]+(?:,\s*no\s+[^.\n]+){5,})$", stripped)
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
                fix_hint="Replace with measurable meter distance or physical contact (e.g., 'within 0.8 meters of', 'hand on fender').",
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
                fix_hint="Specify diagonal FOV (e.g., '29° diagonal field of view') + physical distance + observable bokeh/rectilinear outcomes.",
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

    # 11. Location reference missing anti-inheritance ban (WARNING)
    active_refs = _extract_section(stripped, "ACTIVE REFERENCES")
    if active_refs and re.search(r"@loc_|location\s+reference", active_refs, re.I):
        if not re.search(r"(?i)do\s+not\s+use\s+as\s+(?:a\s+)?start(?:ing)?\s+frame|exclude.*(?:framing|angle)", active_refs):
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code="F-REF-SCOPE",
                    message="Location reference detected without explicit anti-start-frame / exclude framing clause.",
                    fix_hint="Add 'DO NOT use as starting frame, DO NOT inherit framing, angle, or grade.'",
                )
            )

    # 12. Action Timing beat density check (WARNING if >4 sentences in one timecoded beat)
    for timing in _extract_sections(stripped, "ACTION TIMING"):
        beats = re.split(r"(?m)^(?=\d+(?:\.\d+)?\s*[–-]\s*\d+(?:\.\d+)?s)", timing)
        for beat in beats:
            b = beat.strip()
            if not b:
                continue
            # Strip trailing inline LENS CHECK marker before counting beat sentences
            b_clean = re.sub(r"\s*LENS CHECK\b[^\n]*$", "", b)
            sentences = [s for s in re.split(r"[.!?]+(?:\s|$)", b_clean) if s.strip()]
            if len(sentences) > 4:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code="F-ACTION-OVERLOAD",
                        message=f"Timecode beat has {len(sentences)} sentences (>3-4 max); risk of temporal smearing.",
                        evidence=b_clean[:100],
                        fix_hint="Trim to <=3 crisp sentences per beat or split into a second cut.",
                    )
                )

    # 13. Structural coverage info
    present = [sec for sec in EXPECTED_SECTIONS if re.search(rf"(?im)^{re.escape(sec)}\b", stripped)]
    findings.append(
        LintFinding(
            severity="INFO",
            code="COVERAGE",
            message=f"Matched {len(present)}/{len(EXPECTED_SECTIONS)} director sections: {', '.join(present) if present else 'none (prose mode)'}.",
        )
    )

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight linter for Cinema AI Video Prompts")
    parser.add_argument("--file", "-f", type=Path, help="Path to prompt file (reads stdin if omitted)")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON")
    parser.add_argument(
        "--mode",
        choices=["standalone", "extend"],
        default="standalone",
        help="'extend' allows @video / boundary-frame continuity phrasing for video-extension prompts",
    )
    parser.add_argument("--allow-ui-params", action="store_true", help="Do not warn on aspect/resolution tokens in prose")
    args = parser.parse_args()

    if args.file:
        text = args.file.read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    findings = lint_prompt(text, check_ui_clutter=not args.allow_ui_params, mode=args.mode)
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
