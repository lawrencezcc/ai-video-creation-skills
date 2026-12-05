#!/usr/bin/env python3
"""
Preflight linter for Seedance 2.5 prompts and run parameters.

Zero external dependencies (Python 3 stdlib only). Checks a prompt file plus the
run parameters against the Seedance 2.5 platform surface: four modes, 4-30s
duration, 480p/720p/1080p, reference budgets, audio syntax traps, and shared
safety hygiene.

Usage:
    python3 lint_seedance25_prompt.py --file prompt.txt --mode omni_reference --duration 24
    python3 lint_seedance25_prompt.py --file ext.txt --mode video_extension --extension-mode forward
    python3 lint_seedance25_prompt.py --file prompt.json --format json --mode omni_reference
    python3 lint_seedance25_prompt.py --file edit.txt --mode video_edit --audio-syntax dreamina
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class Finding:
    severity: str  # "ERROR" | "WARNING" | "INFO"
    code: str
    message: str
    evidence: str = ""
    fix_hint: str = ""


MODES = ("t2v", "omni_reference", "video_edit", "video_extension")

NUMERIC_AGE_RE = re.compile(
    r"(?i)(?:\b\d{1,3}\s*(?:-|–)?\s*(?:yo|y/o|years?(?:\s+|-)old)\b|(?<!\d)\d{1,3}\s*岁)"
)

SCENE_NUMBER_RE = re.compile(r"(?i)\bscene\s+\d+\b")
CONTEXT_LEAK_RE = re.compile(
    r"(?i)\b(?:same as before|from last shot|continues from|as above|previous scene)\b|上一镜同前|承接上镜|同上镜"
)
BOUNDARY_RE = re.compile(r"(?i)@video\s*\d*|\b(?:final|last|boundary)\s+frame\b")

NO_MUSIC_IN_PARENS_RE = re.compile(r"(?i)\([^)]*\b(?:no|without|zero)\s+(?:background\s+)?music\b[^)]*\)")
PAREN_SFX_RE = re.compile(
    r"(?i)\([^)]*\b(?:sfx|sound\s+effects?|footsteps?|door\s+slam|rain|wind|engine|click|thud|siren)\b[^)]*\)"
)

AUDIO_BOUNDARY_RE = re.compile(
    r"(?i)\b(?:no\s+music|no\s+score|diegetic|sfx\s+only)\b|music\s*:|无配乐|纯环境音"
)

UI_PARAM_RE = re.compile(
    r"(?i)(?:--ar\s+\d+:\d+|(?:^|[\s,(\"])(?:16:9|21:9|9:16|4:3|3:4|4K|8K|1080p|720p|480p)(?:$|[\s,.)\"]))"
)

OPTICS_MM_RE = re.compile(r"(?i)\b(?:\d{2,3}\s*mm|f/\d(?:\.\d)?|iso\s*\d{3,5})\b")
FOV_RE = re.compile(
    r"(?i)\b(?:8|12|18|24|29|34|40|47|63|84|107|135)\s*(?:°|degrees?)|\bdiagonal\s+field\s+of\s+view\b"
)

GENRE_HINT_RE = re.compile(r"(?i)\bgenre\s*[=:]")

MIXED_SHOT_SCALE_PATTERNS = [
    re.compile(r"(?:中近景|中景|全景|远景|近景)[^\n|]{0,14}(?:接|转|闪过|切入|推至|拉至)[^\n|]{0,12}(?:手机微距|手机特写|屏幕特写|界面特写|微距)"),
    re.compile(r"(?:手机|屏幕)?(?:微距|特写)[^\n|]{0,12}(?:稳拉至|拉至|转至|转)[^\n|]{0,8}(?:中景|中近景|全景|近景)"),
    re.compile(r"(?i)(?:medium(?:-close)?|wide)[^\n|]{0,20}(?:zoom|pull|flash|cut)[^\n|]{0,15}(?:phone|screen)\s*(?:macro|close-up)"),
    re.compile(r"(?i)(?:phone|screen)\s*(?:macro|close-up)[^\n|]{0,20}(?:pull|zoom)\s*out\s*to\s*(?:medium|wide)"),
]
COORD_JARGON_RE = re.compile(r"(?<![A-Za-z0-9])[+-]Z(?![A-Za-z0-9])|\bZ[123]\b")


def lint(
    text: str,
    mode: str,
    extension_mode: Optional[str] = None,
    duration: Optional[float] = None,
    resolution: Optional[str] = None,
    image_refs: Optional[int] = None,
    video_refs: Optional[int] = None,
    audio_refs: Optional[int] = None,
    audio_syntax: str = "prose",
    fmt: str = "auto",
    check_ui_clutter: bool = True,
) -> List[Finding]:
    f: List[Finding] = []
    stripped = text.strip()
    if not stripped:
        return [Finding("ERROR", "S25-EMPTY", "Prompt text is empty.")]

    # --- JSON validity -----------------------------------------------------
    is_json = fmt == "json" or (fmt == "auto" and stripped.startswith("{"))
    if is_json:
        try:
            json.loads(stripped)
        except json.JSONDecodeError as exc:
            f.append(
                Finding(
                    "ERROR",
                    "S25-JSON-INVALID",
                    "Prompt is declared as JSON but does not parse.",
                    evidence=str(exc),
                    fix_hint="Fix quotes, commas, and brackets, or switch --format text.",
                )
            )

    # --- Run parameters ----------------------------------------------------
    if resolution and resolution.lower() == "4k":
        f.append(
            Finding(
                "ERROR",
                "S25-4K-UNSUPPORTED",
                "Seedance 2.5 on this platform tops out at 1080p; there is no 4K lane.",
                fix_hint="Use 480p / 720p / 1080p, or route the job to Seedance 2.0 if 4K is required.",
            )
        )
    if duration is not None:
        if duration < 4 or duration > 30:
            f.append(
                Finding(
                    "ERROR",
                    "S25-DURATION-RANGE",
                    f"Duration {duration:g}s is outside the 4-30s range.",
                    fix_hint="Set duration between 4 and 30 seconds.",
                )
            )
        if mode == "video_edit":
            f.append(
                Finding(
                    "WARNING",
                    "S25-EDIT-DURATION-IGNORED",
                    "video_edit ignores duration and aspect_ratio and bills by the master clip length.",
                    fix_hint="Do not rely on duration; trim the master first if cost matters.",
                )
            )
    if mode == "video_extension" and not extension_mode:
        f.append(
            Finding(
                "ERROR",
                "S25-EXT-MODE-REQUIRED",
                "video_extension requires --extension-mode forward|backward.",
                fix_hint="Add --extension-mode forward (after the source) or backward (before it).",
            )
        )
    if mode != "video_extension" and extension_mode:
        f.append(
            Finding(
                "ERROR",
                "S25-EXT-MODE-FORBIDDEN",
                "extension_mode is only allowed with video_extension.",
                fix_hint="Remove --extension-mode or switch --mode video_extension.",
            )
        )

    counts = [c for c in (image_refs, video_refs, audio_refs) if c is not None]
    if counts:
        img = image_refs or 0
        vid = video_refs or 0
        aud = audio_refs or 0
        total = img + vid + aud
        if mode == "t2v" and total > 0:
            f.append(
                Finding(
                    "ERROR",
                    "S25-REF-BUDGET",
                    "t2v accepts zero references.",
                    fix_hint="Use omni_reference when attaching any image, video, or audio.",
                )
            )
        if mode == "omni_reference" and total == 0:
            f.append(
                Finding(
                    "ERROR",
                    "S25-REF-BUDGET",
                    "omni_reference needs at least one reference.",
                    fix_hint="Attach a reference or switch to t2v.",
                )
            )
        if img > 30:
            f.append(Finding("ERROR", "S25-REF-BUDGET", f"{img} image references exceed the 30-image cap."))
        if total > 50:
            f.append(Finding("ERROR", "S25-REF-BUDGET", f"{total} references exceed the 50-material cap."))
        if img > 8 or vid > 5 or aud > 5:
            f.append(
                Finding(
                    "WARNING",
                    "S25-REF-STABILITY",
                    "Reference count is above the stable range (1-8 image subjects, 1-5 video/audio subjects).",
                    fix_hint="Merge or drop references that are not active in this generation.",
                )
            )

    # --- Audio syntax ------------------------------------------------------
    m = NO_MUSIC_IN_PARENS_RE.search(stripped)
    if m:
        f.append(
            Finding(
                "ERROR",
                "S25-NO-MUSIC-IN-PARENS",
                "A music suppression inside () reads as a music cue.",
                evidence=m.group(0),
                fix_hint="Write the suppression outside any parentheses: No music.",
            )
        )
    if audio_syntax == "dreamina":
        m = PAREN_SFX_RE.search(stripped)
        if m:
            f.append(
                Finding(
                    "WARNING",
                    "S25-DREAMINA-BRACKET-SFX",
                    "In Dreamina bracket syntax () is for music; sound effects belong in <>.",
                    evidence=m.group(0),
                    fix_hint="Move sound effects into <...> and keep () for music only.",
                )
            )
    if not AUDIO_BOUNDARY_RE.search(stripped):
        f.append(
            Finding(
                "ERROR",
                "S25-AUDIO-UNBOUNDED",
                "No explicit audio/music boundary found.",
                fix_hint="State the audio stance outside parentheses, e.g. 'Diegetic sound only. No music.'",
            )
        )

    # --- Hygiene -----------------------------------------------------------
    for m in NUMERIC_AGE_RE.finditer(stripped):
        f.append(
            Finding(
                "ERROR",
                "S25-AGE-SAFETY",
                "Numeric age detected; triggers strict provider safety filters.",
                evidence=m.group(0),
                fix_hint="Use observable cues (lean young-adult frame, weathered adult).",
            )
        )

    allow_boundary = mode == "video_extension" and bool(BOUNDARY_RE.search(stripped))
    m = SCENE_NUMBER_RE.search(stripped)
    if m:
        f.append(
            Finding(
                "ERROR",
                "S25-CONTEXT-LEAK",
                "Scene-number header leakage; prompts must be sealed current-generation documents.",
                evidence=m.group(0),
                fix_hint="Remove scene numbers.",
            )
        )
    m = CONTEXT_LEAK_RE.search(stripped)
    if m and not allow_boundary:
        f.append(
            Finding(
                "ERROR",
                "S25-CONTEXT-LEAK",
                "Cross-generation memory phrase detected.",
                evidence=m.group(0),
                fix_hint="Restate the facts, or use video_extension with an attached @video boundary anchor.",
            )
        )

    # --- Optics / params ---------------------------------------------------
    if OPTICS_MM_RE.search(stripped) and not FOV_RE.search(stripped):
        f.append(
            Finding(
                "WARNING",
                "S25-OPTICS-NO-FOV",
                "Focal length or f-stop used without a diagonal FOV in degrees.",
                fix_hint="Write the FOV degree first, e.g. '47° [50mm]'.",
            )
        )
    m = GENRE_HINT_RE.search(stripped)
    if m:
        f.append(
            Finding(
                "WARNING",
                "S25-GENRE-HINT",
                "A genre parameter exists on Seedance 2.0 only; Seedance 2.5 has no genre hint.",
                evidence=m.group(0),
                fix_hint="Put the genre in the visual-style clause of the prompt.",
            )
        )
    if check_ui_clutter:
        m = UI_PARAM_RE.search(stripped)
        if m:
            f.append(
                Finding(
                    "WARNING",
                    "S25-UI-PARAM-IN-PROSE",
                    "Resolution or aspect ratio found inside prompt prose.",
                    evidence=m.group(0).strip(),
                    fix_hint="Set resolution and aspect ratio as run parameters. 24fps and shutter angle are fine.",
                )
            )

    # --- Shot-grammar & anti-jargon ----------------------------------------
    _cut_boundary_re = re.compile(r"(?:(?:无|不|没|非|no\s+|without\s+|zero\s+)?(?:硬切|hard\s*cuts?))", re.I)
    _s25_norm = _cut_boundary_re.sub(
        lambda m: m.group(0) if re.match(r"(?i)^(?:无|不|没|非|no\s|without\s|zero\s)", m.group(0)) else " | ",
        stripped,
    )
    for pat in MIXED_SHOT_SCALE_PATTERNS:
        m_mix = pat.search(_s25_norm)
        if m_mix:
            f.append(
                Finding(
                    "ERROR",
                    "S25-MIXED-SHOT-SCALE",
                    f"Single cut mixes incompatible shot scales/UI macro ('{m_mix.group(0)}').",
                    evidence=m_mix.group(0),
                    fix_hint="Split into a dedicated 1.5-3.0s UI/macro hard-cut insert and a separate medium/portrait cut.",
                )
            )
            break

    jargon_hits = COORD_JARGON_RE.findall(stripped)
    if jargon_hits:
        f.append(
            Finding(
                "WARNING",
                "S25-COORD-JARGON-LEAK",
                f"Engineering coordinate jargon ({', '.join(sorted(set(jargon_hits)))}) leaked into prompt prose.",
                fix_hint="Keep +Z/-Z and Z1/Z2/Z3 inside X-Sheet & Asset Manifest; write plain visual direction in prose.",
            )
        )

    f.append(Finding("INFO", "MODE", f"Linted as mode={mode}, audio_syntax={audio_syntax}, json={is_json}."))
    return f


def main() -> int:
    ap = argparse.ArgumentParser(description="Seedance 2.5 preflight linter")
    ap.add_argument("--file", "-f", type=Path, help="Prompt file (stdin if omitted)")
    ap.add_argument("--mode", choices=MODES, default="omni_reference")
    ap.add_argument("--extension-mode", choices=("forward", "backward"))
    ap.add_argument("--duration", type=float)
    ap.add_argument("--resolution", choices=("480p", "720p", "1080p", "4k"))
    ap.add_argument("--image-refs", type=int)
    ap.add_argument("--video-refs", type=int)
    ap.add_argument("--audio-refs", type=int)
    ap.add_argument("--audio-syntax", choices=("prose", "dreamina"), default="prose")
    ap.add_argument("--format", dest="fmt", choices=("auto", "text", "json"), default="auto")
    ap.add_argument("--allow-ui-params", action="store_true")
    ap.add_argument("--json", action="store_true", help="Emit findings as JSON")
    args = ap.parse_args()

    text = args.file.read_text(encoding="utf-8") if args.file else sys.stdin.read()
    findings = lint(
        text,
        mode=args.mode,
        extension_mode=args.extension_mode,
        duration=args.duration,
        resolution=args.resolution,
        image_refs=args.image_refs,
        video_refs=args.video_refs,
        audio_refs=args.audio_refs,
        audio_syntax=args.audio_syntax,
        fmt=args.fmt,
        check_ui_clutter=not args.allow_ui_params,
    )
    errors = [x for x in findings if x.severity == "ERROR"]
    warnings = [x for x in findings if x.severity == "WARNING"]

    if args.json:
        print(
            json.dumps(
                {
                    "ok": not errors,
                    "error_count": len(errors),
                    "warning_count": len(warnings),
                    "findings": [asdict(x) for x in findings],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"[{'PASS' if not errors else 'FAIL'}] Errors: {len(errors)} | Warnings: {len(warnings)}")
        for x in findings:
            line = f"  [{x.severity}] {x.code}: {x.message}"
            if x.evidence:
                line += f" (evidence: {x.evidence!r})"
            print(line)
            if x.fix_hint:
                print(f"      -> Fix: {x.fix_hint}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
