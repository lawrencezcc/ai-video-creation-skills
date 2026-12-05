#!/usr/bin/env python3
"""
Portable Preflight Linter for Sand.ai MAGI-2 Prompts.

Zero external dependencies (Python 3 stdlib only). Checks MAGI-2 prompts against
hard specs (4-30s, 1080p@25fps, 20 Omni-Ref asset quota) and delegates shared
deterministic timeline, shot-grammar, ref-scope, spatial, manifest, and sequence
checks to cinema_lint_core.py.

Usage:
    python3 lint_magi2_prompt.py --file path/to/prompt.txt
    python3 lint_magi2_prompt.py --file prompt.txt --manifest asset-manifest.json
    python3 lint_magi2_prompt.py --storyboard storyboard.md --manifest asset-manifest.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

_CINEMA_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "cinema-ai-video-prompt-director" / "scripts"
if str(_CINEMA_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_CINEMA_SCRIPTS_DIR))

from cinema_lint_core import (  # noqa: E402
    AUDIO_REF_RE,
    IMAGE_REF_RE,
    VIDEO_REF_RE,
    LintFinding,
    _build_ref_alias_tables,
    extract_section,
    extract_storyboard_prompts,
    lint_sequence,
    load_manifest,
    parse_timeline_shots,
    run_shared_checks,
)

DURATION_HEADER_RE = re.compile(
    r"(?im)(?:^|\b)(?:FORMAT|格式|时长|duration)\s*[:：][^\n]*?(\d{1,3})\s*(?:s|sec|seconds|秒)(?=\b|$|[^\w])"
)
UNSUPPORTED_RES_FPS_RE = re.compile(
    r"(?i)\b(?:480p|720p|2k|4k|8k|12fps|24fps|30fps|60fps|120fps)\b"
)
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
POSITIVE_LOCKS_RE = re.compile(r"(?im)^(?:POSITIVE\s+LOCKS|连续性约束|正向锁定)\b")
PRODUCT_LABEL_RE = re.compile(r"(?i)\b(?:perfume|bottle|packaging|label\s+text|brand\s+logo)\b|瓶身文字|品牌字样")
LABEL_LOCK_RE = re.compile(r"(?i)\bLABEL\s+LOCK\b")


def lint_magi2_prompt(
    text: str,
    manifest: Optional[Dict[str, Any]] = None,
) -> List[LintFinding]:
    """Lint a single MAGI-2 prompt."""
    findings: List[LintFinding] = []
    stripped = text.strip()
    if not stripped:
        return [LintFinding(severity="ERROR", code="M2-EMPTY", message="Prompt text is empty.")]

    # 1. Duration bounds (4-30s integer seconds)
    dur_val: Optional[int] = None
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

    # 3. Omni-Reference quota check (<=10 images, <=5 videos, <=5 audio, <=20 total) — deduplicate aliases
    _, alias_map = _build_ref_alias_tables(extract_section(stripped, "ACTIVE REFERENCES") or "")
    raw_img_ids = {m[1] or f"@Image{m[0]}" for m in IMAGE_REF_RE.findall(stripped)}
    img_ids: set = set()
    for rid in raw_img_ids:
        comp = {rid} | alias_map.get(rid, set())
        canon = min(comp, key=lambda x: (0 if x.startswith("i-") else 1, x))
        img_ids.add(canon)
    vid_ids = {m[0] or m[1] for m in VIDEO_REF_RE.findall(stripped)}
    aud_ids = {m[0] or m[1] for m in AUDIO_REF_RE.findall(stripped)}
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

    # 10. Format spec hint on timed multi-shot headers (INFO)
    shots = parse_timeline_shots(stripped)
    if len(shots) >= 2 and not re.search(r"25\s*fps", stripped, re.I):
        findings.append(
            LintFinding(
                severity="INFO",
                code="M2-FORMAT-SPEC-HINT",
                message="Timed multi-shot header omits explicit '1920x1080, 25fps' baseline.",
                fix_hint="Include '16:9，1920x1080，25fps' in FORMAT/格式 header when matching MAGI-2's native cadence.",
            )
        )

    # 11. Shared deterministic timeline, shot-grammar, ref-scope, spatial & manifest checks
    findings.extend(run_shared_checks(stripped, prefix="M2", declared_dur=float(dur_val) if dur_val is not None else None, manifest=manifest))

    # 12. Info summary
    findings.append(
        LintFinding(
            severity="INFO",
            code="M2-SUMMARY",
            message=(
                f"Chars={len(stripped)}, Duration={dur_val or '?'}s, "
                f"Refs=img:{len(img_ids)}/vid:{len(vid_ids)}/aud:{len(aud_ids)} (total {total_refs}/20)."
            ),
        )
    )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight linter for Sand.ai MAGI-2 Prompts")
    parser.add_argument("--file", "-f", type=Path, help="Path to prompt file (reads stdin if omitted)")
    parser.add_argument("--storyboard", "-s", type=Path, help="Lint every ```text block in a storyboard markdown + cross-clip sequence")
    parser.add_argument("--manifest", "-m", type=Path, help="Optional pixel-verified Asset Manifest JSON path")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON")
    args = parser.parse_args()

    try:
        manifest = load_manifest(args.manifest)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        err_f = LintFinding(
            severity="ERROR",
            code="M2-MANIFEST-INVALID",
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
                code="M2-STORYBOARD-PARSE",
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
                code="M2-EMPTY-STORYBOARD",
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
            flist = lint_magi2_prompt(ptext, manifest=manifest)
            errs = [f for f in flist if f.severity == "ERROR"]
            warns = [f for f in flist if f.severity == "WARNING"]
            total_err += len(errs)
            total_warn += len(warns)
            all_results.append({"label": label, "findings": flist, "errors": len(errs), "warnings": len(warns)})
        seq_findings = lint_sequence(clips, manifest=manifest, prefix="M2")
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
            print(f"[{status}] MAGI-2 Storyboard Clips: {len(clips)} | Total Errors: {total_err} | Total Warnings: {total_warn}")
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
    findings = lint_magi2_prompt(text, manifest=manifest)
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
