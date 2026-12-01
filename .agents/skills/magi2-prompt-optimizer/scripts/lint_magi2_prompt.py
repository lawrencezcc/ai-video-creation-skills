#!/usr/bin/env python3
"""
Portable Preflight Linter for Sand.ai MAGI-2 Prompts.

Zero external dependencies (Python 3 stdlib only). Checks MAGI-2 prompts against
hard specs (4-30s, 1080p@25fps, 20 Omni-Ref asset quota) and T1/T2/T3 quality rules.

Usage:
    python3 lint_magi2_prompt.py --file path/to/prompt.txt
    python3 lint_magi2_prompt.py --file prompt.txt --json
    cat prompt.txt | python3 lint_magi2_prompt.py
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


DURATION_HEADER_RE = re.compile(
    r"(?im)(?:^|\b)(?:FORMAT\s*:|时长\s*[:：]|duration\s*[:：])\s*[^\n]*?\b(\d{1,3})\s*(?:s|sec|seconds|秒)\b"
)
UNSUPPORTED_RES_FPS_RE = re.compile(
    r"(?i)\b(?:480p|720p|2k|4k|8k|12fps|24fps|30fps|60fps|120fps)\b"
)
IMAGE_REF_RE = re.compile(r"(?i)@(?:Image|图片)\s*(\d+)")
VIDEO_REF_RE = re.compile(r"(?i)@(?:Video|视频)\s*(\d+)")
AUDIO_REF_RE = re.compile(r"(?i)@(?:Audio|音频)\s*(\d+)")

AUDIO_SECTION_RE = re.compile(
    r"(?im)^(?:sound|audio|声音|音频)\s*[:：]?|\b(?:no\s+music|foley|ambience|voiceover|dialogue|zero\s+speech)\b|拟音|环境音|画外音|配乐"
)
PURE_SILENCE_TEXT_RE = re.compile(
    r"(?i)\b(?:complete\s+silence|completely\s+silent|no\s+sound\s+at\s+all|total\s+silence)\b|纯静音|完全静音"
)
AUDIO_SWITCH_NOTE_RE = re.compile(
    r"(?i)\b(?:generateAudio|settings\.audio|audio\s*[:=]\s*false|audio\s*开关|关闭音频)\b"
)

VOICEOVER_NEGATED_RE = re.compile(
    r"(?i)\b(?:no|zero|without)\s+(?:extra\s+)?(?:(?:music|speech|vocals)\s+(?:or|and)\s+)*voiceover\b|无(?:额外)?(?:配乐或)?(?:画外音|旁白)"
)
VOICEOVER_RE = re.compile(r"(?i)\bvoiceover\b|画外音|旁白")
LIPS_CLOSED_RE = re.compile(
    r"(?i)lips?\s+(?:do\s+not\s+move|(?:(?:keep|keeps|keeping|remain|remains|stay|stays)\s+)?(?:completely\s+|tightly\s+)?(?:closed|still))|嘴唇(?:保持)?(?:完全)?(?:不动|闭合|静止)"
)

NEGATIVE_PHRASES_RE = re.compile(
    r"(?i)\b(?:don'?t\s+shake|do\s+not\s+shake|no\s+shaking|don'?t\s+change\s+face|never\s+morph)\b|不要晃动|别晃|不要变脸|别变脸"
)
ULTRA_FAST_RE = re.compile(r"(?i)\bwhip\s*pan\b|急甩镜头|极高速(?:冲刺|运动)")
POSITIVE_LOCKS_RE = re.compile(r"(?im)^(?:POSITIVE\s+LOCKS|连续性约束)\b")
PRODUCT_LABEL_RE = re.compile(r"(?i)\b(?:perfume|bottle|packaging|label\s+text|brand\s+logo)\b|瓶身文字|品牌字样")
LABEL_LOCK_RE = re.compile(r"(?i)\bLABEL\s+LOCK\b")


def lint_magi2_prompt(text: str) -> List[LintFinding]:
    findings: List[LintFinding] = []
    stripped = text.strip()
    if not stripped:
        return [
            LintFinding(
                severity="ERROR",
                code="M2-EMPTY",
                message="Prompt text is empty.",
            )
        ]

    # 1. Duration bounds (4-30s integer seconds)
    dur_val = None
    m_dur = DURATION_HEADER_RE.search(stripped)
    if m_dur:
        dur_val = int(m_dur.group(1))
        if dur_val < 4 or dur_val > 30:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code="M2-DURATION-OUT-OF-RANGE",
                    message=f"Declared duration {dur_val}s is outside MAGI-2's supported 4–30s range.",
                    evidence=m_dur.group(0),
                    fix_hint="Set duration to an integer between 4 and 30 seconds (recommend 4–6s for initial tests).",
                )
            )

    # 2. Resolution / FPS mismatch (MAGI-2 is locked at 1080p @ 25fps)
    for m in UNSUPPORTED_RES_FPS_RE.finditer(stripped):
        findings.append(
            LintFinding(
                severity="ERROR",
                code="M2-RES-FPS-MISMATCH",
                message=f"Unsupported resolution/fps token '{m.group(0)}' — MAGI-2 only supports 1080p @ 25fps.",
                evidence=m.group(0),
                fix_hint="Remove unsupported resolution/fps or replace with 1080p / 25fps.",
            )
        )

    # 3. Omni-Reference quota check (<=10 images, <=5 videos, <=5 audio, <=20 total)
    img_ids = set(IMAGE_REF_RE.findall(stripped))
    vid_ids = set(VIDEO_REF_RE.findall(stripped))
    aud_ids = set(AUDIO_REF_RE.findall(stripped))
    total_refs = len(img_ids) + len(vid_ids) + len(aud_ids)
    if len(img_ids) > 10 or len(vid_ids) > 5 or len(aud_ids) > 5 or total_refs > 20:
        findings.append(
            LintFinding(
                severity="ERROR",
                code="M2-OMNI-QUOTA-EXCEEDED",
                message=(
                    f"Omni-Reference quota exceeded (images={len(img_ids)}/10, "
                    f"videos={len(vid_ids)}/5, audio={len(aud_ids)}/5, total={total_refs}/20)."
                ),
                fix_hint="Trim reference assets to <=10 images, <=5 videos, <=5 audio clips, and <=20 total.",
            )
        )

    # 4. Audio presence & silence switch check
    if not AUDIO_SECTION_RE.search(stripped):
        findings.append(
            LintFinding(
                severity="ERROR",
                code="M2-AUDIO-BLANK",
                message="No sound/audio specification found; leaving audio blank causes random BGM hallucinations.",
                fix_hint="Add explicit Sound/Audio cues (Dialogue / Foley / Ambience / Music or 'No music').",
            )
        )
    elif PURE_SILENCE_TEXT_RE.search(stripped) and not AUDIO_SWITCH_NOTE_RE.search(stripped):
        findings.append(
            LintFinding(
                severity="ERROR",
                code="M2-SILENCE-SWITCH-MISSING",
                message="Pure silence requested in text without disabling the generateAudio/settings.audio switch.",
                fix_hint="Remind user/caller to set generateAudio=false (audio=false); text alone cannot force true silence.",
            )
        )

    # 5. Voiceover requires explicit lips-closed lock
    vo_check_text = VOICEOVER_NEGATED_RE.sub("", stripped)
    if VOICEOVER_RE.search(vo_check_text) and not LIPS_CLOSED_RE.search(stripped):
        findings.append(
            LintFinding(
                severity="ERROR",
                code="M2-VOICEOVER-LIP-LOCK",
                message="Voiceover/narration mentioned without locking on-screen characters' lips still.",
                fix_hint="Add 'on-screen characters keep lips completely closed' / '画面中人物嘴唇不动'.",
            )
        )

    # 6. Negative wording anti-pattern (WARNING)
    for m in NEGATIVE_PHRASES_RE.finditer(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-NEGATIVE-PHRASE",
                message="Negative instruction found; MAGI-2 PE rules strongly prefer positive visible states.",
                evidence=m.group(0),
                fix_hint="Replace with positive lock (e.g., 'fixed tripod head' instead of 'don't shake').",
            )
        )

    # 7. Ultra-high-speed motion warning
    for m in ULTRA_FAST_RE.finditer(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-HIGH-SPEED-RISK",
                message="Ultra-fast motion/whip-pan risks trajectory fracture in MAGI-2.",
                evidence=m.group(0),
                fix_hint="Keep camera speed followable by a human operator or isolate impact inside a steady frame.",
            )
        )

    # 8. Product label without LABEL LOCK (WARNING)
    if PRODUCT_LABEL_RE.search(stripped) and not LABEL_LOCK_RE.search(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-MISSING-LABEL-LOCK",
                message="Commercial bottle/packaging text mentioned without a dedicated LABEL LOCK block.",
                fix_hint="Add LABEL LOCK spelling exact copy, font style, and perspective warp rules.",
            )
        )

    # 9. Missing POSITIVE LOCKS block (WARNING)
    if not POSITIVE_LOCKS_RE.search(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-MISSING-POSITIVE-LOCKS",
                message="Missing trailing POSITIVE LOCKS / 连续性约束 block to prevent cross-second drift.",
                fix_hint="Append POSITIVE LOCKS pinning immutable subjects, screen sides, and no subtitles.",
            )
        )

    # 10. Info summary
    findings.append(
        LintFinding(
            severity="INFO",
            code="M2-SUMMARY",
            message=(
                f"Chars={len(stripped)}, Duration={dur_val if dur_val is not None else 'unspecified'}s, "
                f"Refs=(img:{len(img_ids)}, vid:{len(vid_ids)}, aud:{len(aud_ids)})."
            ),
        )
    )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight linter for Sand.ai MAGI-2 prompts")
    parser.add_argument("--file", "-f", type=Path, help="Path to prompt file (reads stdin if omitted)")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    text = args.file.read_text(encoding="utf-8") if args.file else sys.stdin.read()
    findings = lint_magi2_prompt(text)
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
