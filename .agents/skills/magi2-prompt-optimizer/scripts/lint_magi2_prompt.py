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
    r"(?im)(?:^|\b)(?:FORMAT|格式|时长|duration)\s*[:：][^\n]*?(\d{1,3})\s*(?:s|sec|seconds|秒)(?=\b|$|[^\w])"
)
UNSUPPORTED_RES_FPS_RE = re.compile(
    r"(?i)\b(?:480p|720p|2k|4k|8k|12fps|24fps|30fps|60fps|120fps)\b"
)
IMAGE_REF_RE = re.compile(r"(?i)@(?:Image|图片)\s*(\d+)|\{\{Node\s+(i-[A-Za-z0-9]+)\}\}")
VIDEO_REF_RE = re.compile(r"(?i)@(?:Video|视频)\s*(\d+)|\{\{Node\s+(v-[A-Za-z0-9]+)\}\}")
AUDIO_REF_RE = re.compile(r"(?i)@(?:Audio|音频)\s*(\d+)|\{\{Node\s+(a-[A-Za-z0-9]+)\}\}")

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

DEFENSIVE_NEG_RE = re.compile(
    r"(?i)(?:严禁|绝不|切勿|不得|不要|禁止|\bnever\b|\bdo\s+not\b|\bdon't\b|\bno\s+[a-z0-9_-]+)"
)
ALLOWED_STANDARD_NEG_RE = re.compile(
    r"(?i)(?:no\s+music|no\s+background\s+music|no\s+subtitles|no\s+watermark|no\s+text\s+overlays?|lips?\s+(?:do\s+not|don't)\s+move|no\s+cuts|no\s+repeated\s+frames|无配乐|无水印|无字幕|无自动生成字幕|嘴唇[^\n]{0,12}不动|不越过|绝不越过|never\s+cross)"
)
TIMECODED_SHOT_RE = re.compile(
    r"(?m)^(?:-\s*)?\[?\s*(\d+(?:\.\d+)?)\s*[–-]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)[^\n]*"
)
TIMED_SPEECH_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*[–-]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)[^\"\n“”]*[\"“]([^\"”\n]+)[\"”]"
)
FLAT_LIGHT_WASH_RE = re.compile(
    r"(?i)(?:wraps?\s+evenly\s+across\s+faces|evenly\s+lit\s+faces|均匀平光|均匀照亮(?:面部|全脸))"
)
EXAGGERATED_MUGGING_RE = re.compile(
    r"(?i)(?:unmistakable[^\n]{0,20}grin|barely\s+contain|eyes\s+shine\s+wide|瞪大双眼|双眸骤睁|双眼骤睁|猛睁双眼|咧嘴大笑|掩饰不住的大笑)"
)
BILLBOARD_TEXT_RE = re.compile(
    r"(?i)(?:正面朝向镜头静止清晰显示|屏幕朝向镜头|screen\s+facing\s+camera\s+directly|giant\s+bold\s+text|大字显示)"
)
BLENDING_CUE_RE = re.compile(
    r"(?i)(?:light\s+wrap|contact\s+shadow|bounce|rim\s+light|轮廓光|勾边|接触阴影|环境反光|光影融合|阴影侧|阴面|冷暖反差)"
)
EYE_ACTING_RE = re.compile(
    r"(?i)(?:close-up|medium(?:-close)?|face|eyes|smirk|smile|近景|特写|表情|笑容)"
)
EYE_CATCHLIGHT_RE = re.compile(
    r"(?i)(?:catch-?lights?|corneal(?:\s+(?:catchlights?|reflections?))?|living\s+eyes|眼神光|眸光|眼底反光|角膜[^\n，。；]{0,8}反光|眼眸[^\n，。；]{0,16}反光|双眸[^\n，。；]{0,16}反光|双瞳[^\n，。；]{0,16}反光)"
)
EXPLICIT_CATCHLIGHT_TOKEN_RE = re.compile(
    r"(?i)(?:catch-?lights?|corneal\s+(?:catchlights?|reflections?)|眼神光|角膜[^\n，。；]{0,6}反光)"
)
OVERBLOWN_CATCHLIGHT_RE = re.compile(
    r"(?i)(?:(?:bright|crisp|glistening|brightening|glowing|shining)\s+(?:[a-z]+\s+){0,2}(?:catch-?lights?|corneal)|catch-?lights?\s+in\s+(?:both\s+)?pupils|眼神光[^\n，。；]{0,6}(?:锐利|明亮|清亮|闪亮|耀眼|璀璨)|(?:清亮|明亮|锐利|璀璨|闪亮)[^\n，。；]{0,4}眼神光|两粒[^\n，。；]{0,6}(?:红烛|烛火|灯火)?眼神光)"
)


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
    img_ids = {m[0] or m[1] for m in IMAGE_REF_RE.findall(stripped)}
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

    # 10. Defensive negative overload (WARNING >=10, ERROR >=18)
    cleaned_neg = ALLOWED_STANDARD_NEG_RE.sub("", stripped)
    neg_matches = DEFENSIVE_NEG_RE.findall(cleaned_neg)
    if len(neg_matches) >= 18:
        findings.append(
            LintFinding(
                severity="ERROR",
                code="M2-NEGATIVE-OVERLOAD",
                message=f"Severe defensive negative bloat ({len(neg_matches)} prohibitive tokens) dilutes attention and triggers pink-elephant artifacts.",
                evidence=", ".join(neg_matches[:8]),
                fix_hint="Replace '严禁/绝不/never' checklists with concise positive choreography and clean state-matched refs.",
            )
        )
    elif len(neg_matches) >= 10:
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-NEGATIVE-OVERLOAD",
                message=f"High defensive negative density ({len(neg_matches)} prohibitive tokens); MAGI-2 PE rules prefer positive visible states.",
                evidence=", ".join(neg_matches[:6]),
                fix_hint="Trim defensive prohibitions and rely on clean positive visual anchors.",
            )
        )

    # 11. Per-shot action overload (WARNING if <=5.0s shot packs >=7 action clauses or >260 ZH chars)
    for line in stripped.splitlines():
        m_shot = TIMECODED_SHOT_RE.match(line.strip())
        if m_shot:
            t_start, t_end = float(m_shot.group(1)), float(m_shot.group(2))
            dur = t_end - t_start
            if 0 < dur <= 5.0:
                parts = line.split("|")
                action_seg = parts[2] if len(parts) >= 3 else line
                zh_chars = len(re.findall(r"[\u4e00-\u9fff]", action_seg))
                clauses = [c for c in re.split(r"[，,；;]|(?<!\d)[.。](?!\d)", action_seg) if len(c.strip()) > 3]
                if len(clauses) >= 7 or zh_chars > 260:
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code="M2-SHOT-ACTION-OVERLOAD",
                            message=f"Short shot ({dur:.1f}s) packs {len(clauses)} clauses / {zh_chars} ZH chars; risk of rushed checklist motion.",
                            evidence=line.strip()[:110],
                            fix_hint="Limit <=5s shots to 1 primary continuous physical beat (or allocate >=5.5s).",
                        )
                    )

    # 11b. Timeline contiguity & declared duration compatibility check (M2-TIMELINE-MISMATCH)
    shot_windows = []
    for line in stripped.splitlines():
        m_shot = TIMECODED_SHOT_RE.match(line.strip())
        if m_shot:
            t_start, t_end = float(m_shot.group(1)), float(m_shot.group(2))
            dur = t_end - t_start
            shot_windows.append((t_start, t_end))
            if dur < 1.2:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code="M2-TIMELINE-MISMATCH",
                        message=f"Sub-shot ({t_start:.1f}-{t_end:.1f}s = {dur:.1f}s) is too brief (<1.2s) for stable motion or readable UI.",
                        evidence=line.strip()[:90],
                        fix_hint="Allocate >=1.5s for UI flash inserts and >=3.0s for physical action beats.",
                    )
                )
    if len(shot_windows) >= 2:
        for idx in range(1, len(shot_windows)):
            prev_end = shot_windows[idx - 1][1]
            cur_start = shot_windows[idx][0]
            if abs(prev_end - cur_start) > 0.15:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code="M2-TIMELINE-MISMATCH",
                        message=f"Timeline gap/overlap between sub-shot {idx} (ends {prev_end:.1f}s) and sub-shot {idx + 1} (starts {cur_start:.1f}s).",
                        fix_hint="Keep sub-shot timestamps contiguous from 0.0s to total duration.",
                    )
                )
        if dur_val is not None:
            last_end = shot_windows[-1][1]
            if abs(last_end - float(dur_val)) > 0.25:
                findings.append(
                    LintFinding(
                        severity="ERROR",
                        code="M2-TIMELINE-MISMATCH",
                        message=f"Sub-shots end at {last_end:.1f}s but declared duration is {dur_val}s.",
                        fix_hint="Update declared duration to match the sum of sub-shots, or rebalance sub-shot windows.",
                    )
                )

    # 11c. Speech-rate coarse-math check (M2-SPEECH-TOO-FAST)
    for m_sp in TIMED_SPEECH_RE.finditer(stripped):
        t_start, t_end = float(m_sp.group(1)), float(m_sp.group(2))
        dur = t_end - t_start
        quote = m_sp.group(3)
        if dur <= 0:
            continue
        zh_chars = len(re.findall(r"[\u4e00-\u9fff]", quote))
        en_words = len(re.findall(r"[A-Za-z0-9']+", quote))
        if zh_chars >= 6:
            rate = zh_chars / dur
            if rate > 7.5:
                findings.append(
                    LintFinding(
                        severity="ERROR",
                        code="M2-SPEECH-TOO-FAST",
                        message=f"Speech window physically impossible: {zh_chars} ZH chars in {dur:.1f}s ({rate:.1f} chars/s > 7.5 max); causes chipmunk slurring/clipping.",
                        evidence=quote[:60],
                        fix_hint="Extend the speech window and total clip duration (normal ~3.5-4.8, urgent bursts ~5.5-6.8 chars/s).",
                    )
                )
            elif rate > 5.5:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code="M2-SPEECH-TOO-FAST",
                        message=f"Fast pace ({zh_chars} ZH chars in {dur:.1f}s = {rate:.1f} chars/s) — valid if intentionally frantic/urgent; otherwise extend window for relaxed rhythm.",
                        evidence=quote[:60],
                        fix_hint="Keep if intentionally urgent/emotional, or widen window for unhurried cadence.",
                    )
                )
        elif en_words >= 4:
            rate = en_words / dur
            if rate > 5.0:
                findings.append(
                    LintFinding(
                        severity="ERROR",
                        code="M2-SPEECH-TOO-FAST",
                        message=f"Speech window physically impossible: {en_words} EN words in {dur:.1f}s ({rate:.1f} words/s > 5.0 max).",
                        evidence=quote[:60],
                        fix_hint="Extend shot window (normal ~2.2-2.6, urgent bursts ~3.5-4.2 words/s).",
                    )
                )
            elif rate > 3.8:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code="M2-SPEECH-TOO-FAST",
                        message=f"Fast pace ({en_words} EN words in {dur:.1f}s = {rate:.1f} words/s) — valid if intentionally frantic/urgent; otherwise extend window.",
                        evidence=quote[:60],
                        fix_hint="Keep if intentionally urgent, or widen window for natural breath.",
                    )
                )

    # 12. Billboard / shove-at-camera text risk (WARNING)
    for m in BILLBOARD_TEXT_RE.finditer(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-BILLBOARD-TEXT-RISK",
                message="Shove-at-camera / billboard screen directive detected; creates fake white-PPT prop look.",
                evidence=m.group(0),
                fix_hint="Attach an authentic mundane UI/document ref and film at a natural 30° chest-height reading angle.",
            )
        )

    # 13. Subject-environment blending hint (INFO)
    if len(img_ids) >= 2 and not BLENDING_CUE_RE.search(stripped):
        findings.append(
            LintFinding(
                severity="INFO",
                code="M2-BLENDING-HINT",
                message="Multiple image refs used without explicit subject-environment integration cues (light wrap, contact shadows, bounce).",
                fix_hint="Describe rim light wrap, shared shadow floor, and contact shadows to avoid cutout look.",
            )
        )

    # 14. Realistic eye catchlight hint (INFO) + overblown sci-fi eye guard (WARNING)
    if EYE_ACTING_RE.search(stripped) and not EYE_CATCHLIGHT_RE.search(stripped):
        findings.append(
            LintFinding(
                severity="INFO",
                code="M2-EYE-CATCHLIGHT-HINT",
                message="Close/medium character acting detected without a restrained global corneal reflection cue.",
                fix_hint="Add ONE global restrained cue (e.g., 'subtle off-center corneal reflection matching scene light')—never bright/crisp or repeated per shot.",
            )
        )
    catchlight_hits = EXPLICIT_CATCHLIGHT_TOKEN_RE.findall(stripped)
    m_over_eye = OVERBLOWN_CATCHLIGHT_RE.search(stripped)
    if len(catchlight_hits) >= 2 or m_over_eye:
        ev = m_over_eye.group(0) if m_over_eye else f"{len(catchlight_hits)}x: {', '.join(catchlight_hits[:4])}"
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-EYE-CATCHLIGHT-OVERDONE",
                message="Over-specified or repeated eye catchlight cue risks glowing sci-fi/android eyes (F-SCIFI-EYES).",
                evidence=ev,
                fix_hint="State subtle off-center corneal reflection ONCE in global lighting only; delete per-shot repeats, bilingual duplicates, and bright/crisp/清亮/明亮/pupils wording.",
            )
        )

    # 14b. Anti-degradation checks (flat light wash, exaggerated mugging, patch-accumulation bloat)
    m_flat = FLAT_LIGHT_WASH_RE.search(stripped)
    if m_flat:
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-FLAT-LIGHT-WASH",
                message="Flat even facial wash detected; strips cinematic contrast and skin texture.",
                evidence=m_flat.group(0),
                fix_hint="Use directional side/3-4 key light + rim separation + shadow-side depth.",
            )
        )
    m_mug = EXAGGERATED_MUGGING_RE.search(stripped)
    if m_mug:
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-EXAGGERATED-MUGGING",
                message="Superlative smile/eye-acting phrase risks theatrical AI mugging.",
                evidence=m_mug.group(0),
                fix_hint="Replace with restrained micro-cues (pressed lips, slight asymmetric mouth-corner lift).",
            )
        )
    zh_total = len(re.findall(r"[\u4e00-\u9fff]", stripped))
    if len(stripped) > 6200 or zh_total > 2200:
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-PATCH-BLOAT",
                message=f"Prompt size ({len(stripped)} chars / {zh_total} ZH) indicates patch-accumulation bloat; risks texture & acting degradation.",
                fix_hint="Refactor cleanly deleting obsolete constraints; keep 15-25s prompts lean (~900-1800 ZH / ~3500-5200 EN chars).",
            )
        )

    # 14b. Location reference missing anti-start-frame / exclude framing clause (F-REF-SCOPE)
    m_refs = re.search(
        r"(?im)^(?:ACTIVE\s+REFERENCES|【?参考素材(?:绑定)?】?|【?参考图绑定】?|【?素材映射】?)[^\n]*\n(.*?)(?=^(?:[A-Z][A-Z0-9 &/:-]{3,}|【[\u4e00-\u9fffA-Za-z0-9·\s]{2,18}】|[\u4e00-\u9fff]{2,10}\s*[:：])|\Z)",
        stripped,
        re.DOTALL,
    )
    if m_refs:
        for ref_line in m_refs.group(1).splitlines():
            if re.search(r"@loc_|location\s+reference|场景(?:参考|底图)", ref_line, re.I):
                if not re.search(r"(?i)do\s+not\s+use\s+as\s+(?:a\s+)?start(?:ing)?\s+frame|exclude.*(?:framing|angle)|禁止作为首帧|不作为首帧|排除[^\n]{0,30}(?:构图|机位)", ref_line):
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code="F-REF-SCOPE",
                            message="Location reference detected without explicit anti-start-frame / exclude framing clause.",
                            evidence=ref_line.strip()[:100],
                            fix_hint="Add '禁止作为首帧，不继承参考图机位构图' or 'DO NOT use as starting frame, exclude framing/angle'.",
                        )
                    )

    # 14c. Storyboard Chronology & X-Sheet A/V Sync Integrity Check
    tl_m = re.search(
        r"(?im)^(?:分镜时间轴|SHOTS|TIMELINE)\s*[:：]?\s*\n(.*?)(?=^(?:物理逻辑|音频|正向锁定|连续性约束|PHYSICS|AUDIO|POSITIVE)|\Z)",
        stripped,
        re.DOTALL,
    )
    if tl_m:
        shot_windows: list[tuple[float, float]] = []
        for sline in tl_m.group(1).splitlines():
            wm = re.match(r"^\s*[-*•]?\s*(?:\[\s*)?(\d+(?:\.\d+)?)\s*(?:s|秒)?\s*[-–—~]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)?", sline.strip(), re.I)
            if wm:
                shot_windows.append((float(wm.group(1)), float(wm.group(2))))
        if shot_windows:
            for idx, (st, en) in enumerate(shot_windows):
                if en <= st:
                    findings.append(LintFinding(severity="ERROR", code="M2-CHRONO-TIMELINE", message=f"Sub-shot {idx+1} has invalid window {st}s-{en}s (end <= start).", fix_hint="Fix sub-shot timestamps so end > start."))
                if idx > 0 and abs(st - shot_windows[idx - 1][1]) > 0.15:
                    findings.append(LintFinding(severity="ERROR", code="M2-CHRONO-TIMELINE", message=f"Sub-shot gap/overlap between {shot_windows[idx-1][1]}s and {st}s (>0.15s).", fix_hint="Make sub-shot windows strictly contiguous."))
            if dur_val is not None and abs(shot_windows[-1][1] - dur_val) > 0.5:
                findings.append(LintFinding(severity="ERROR", code="M2-CHRONO-TIMELINE", message=f"Final sub-shot ends at {shot_windows[-1][1]}s != declared duration {dur_val}s.", fix_hint="Align final sub-shot end time to declared clip duration."))

    au_m = re.search(
        r"(?im)^(?:音频|AUDIO)\s*[:：]?\s*\n(.*?)(?=^(?:正向锁定|连续性约束|POSITIVE)|\Z)",
        stripped,
        re.DOTALL,
    )
    if au_m:
        au_text = au_m.group(1)
        if dur_val is not None:
            for tm in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:s(?![A-Za-z])|秒)", au_text, re.I):
                tval = float(tm.group(1))
                if tval > dur_val + 0.5:
                    findings.append(LintFinding(severity="ERROR", code="M2-CHRONO-AUDIO-RANGE", message=f"Audio timestamp {tval}s exceeds declared duration {dur_val}s.", fix_hint="Clamp all audio timestamps within [0, T]."))
        for clause in re.split(r"[;；|\n]+", au_text):
            rm = re.match(r"^\s*[-*•]?\s*(?:[\u4e00-\u9fffA-Za-z：:\s]{0,12}?)(?<!\d)(\d+(?:\.\d+)?)\s*(?:s|秒)?\s*[-–—~]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)", clause.strip(), re.I)
            if rm:
                w_start, w_end = float(rm.group(1)), float(rm.group(2))
                rest = clause.strip()[rm.end():]
                for tm in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:s(?![A-Za-z])|秒)", rest, re.I):
                    tval = float(tm.group(1))
                    if tval < w_start - 0.1 or tval > w_end + 0.1:
                        findings.append(LintFinding(severity="WARNING", code="M2-CHRONO-AUDIO-RANGE", message=f"Timestamp {tval}s appears inside audio block {w_start}s-{w_end}s.", fix_hint="File every SFX/Foley timestamp inside its own owning audio window."))

    # 14d. 4-Layer Spatial-Geometry, Dual-Coordinate & Portal Continuity Checks
    shot_lines = [
        ln.strip()
        for ln in stripped.splitlines()
        if TIMECODED_SHOT_RE.match(ln.strip())
        or re.match(r"^\s*[-*•]?\s*(?:镜头\s*\d+|SHOT\s+[A-Z0-9]+|HARD\s+CUT)\b", ln.strip(), re.I)
    ]
    if len(shot_lines) >= 2:
        has_geo_hdr = bool(re.search(r"(?im)^(?:GEO\s+SPATIAL\s+LAYOUT|【?(?:纯)?空间(?:方位|地理|布局)[^\n]*】?)", stripped))
        if not has_geo_hdr:
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code="M2-GEO-MISSING-AXIS",
                    message="Multi-shot prompt lacks a dedicated GEO / 空间方位 block.",
                    fix_hint="Add a GEO / 空间方位与轴线锁定 block separating World-Space physical sides from Camera-Space screen sides.",
                )
            )
        if not re.search(r"180\s*[°度]", stripped):
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code="M2-GEO-MISSING-AXIS",
                    message="Multi-shot prompt lacks explicit 180° camera axis lock.",
                    fix_hint="Declare explicit 180° axis side (e.g., 严守180度轴线) to prevent L/R mirroring across cuts.",
                )
            )
        if not re.search(r"(?i)frame-(?:LEFT|RIGHT|CENTER)|画面(?:左侧|右侧|中左|中右|正中|中央|左方|右方|左前|右前|左边缘|右边缘)|屏幕(?:左侧|右侧)|(?<![A-Za-z])x\s*\d{1,2}%", stripped):
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code="M2-GEO-MISSING-AXIS",
                    message="Multi-shot prompt lacks camera-space screen coordinates (frame-LEFT/RIGHT, 画面左/右, or x %).",
                    fix_hint="Add explicit screen-side zones (画面左侧 x 10%–45% / 画面右侧 x 55%–90%) to anchor camera projection.",
                )
            )

    for sline in shot_lines:
        if (re.search(r"(?:左(?:前|后)?(?:车)?门外|车外左侧)", sline) and re.search(r"(?:跨入|坐入|进入|上到)右(?:前|后)?座", sline)) or (
            re.search(r"(?:右(?:前|后)?(?:车)?门外|车外右侧)", sline) and re.search(r"(?:跨入|坐入|进入|上到)左(?:前|后)?座", sline)
        ):
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code="M2-SPATIAL-SIDE-CONFLICT",
                    message="Exterior door/camera side contradicts boarding seat side within the same shot.",
                    evidence=sline[:110],
                    fix_hint="Align exterior camera/door side with the character's actual boarding seat side (e.g., 右后车门外 -> 跨入右后座).",
                )
            )
        m_hand_door = re.search(r"(?:左|右)手(?:前排|后排|主驾|副驾|侧)?车门|\b(?:left|right)[- ]hand\s+(?:front|rear|car)?\s*door\b", sline, re.I)
        if m_hand_door:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code="M2-SPATIAL-SIDE-CONFLICT",
                    message="Handedness ('左手/右手') conflated with vehicle door side.",
                    evidence=m_hand_door.group(0),
                    fix_hint="Replace with intrinsic vehicle side + screen side (e.g., 车辆右后门（画面右边缘）).",
                )
            )

    geo_ref_text = "\n".join(
        re.findall(r"(?im)^(?:参考素材|空间方位[^\n]*|GEO[^\n]*)\s*[:：]?[^\n]*(?:\n(?![A-Z\u4e00-\u9fff]{2,10}\s*[:：]).*)*", stripped)
    )
    declared_sides: dict[str, str] = {}
    for m_lm in re.finditer(r"(左|右)侧(?:紧贴|为|是|见|有)?[^\n，。；、（）()]{0,4}(泥草坡|草坡|山坡|暗渠|矮墙|石墙|民宿|悬崖|护栏)", geo_ref_text):
        clause_ctx = geo_ref_text[max(0, m_lm.start() - 12):m_lm.end()]
        if not re.search(r"画面|镜头", clause_ctx):
            declared_sides[m_lm.group(2)] = m_lm.group(1)
    for lm_name, dec_side in declared_sides.items():
        opp_side = "右" if dec_side == "左" else "左"
        for sline in shot_lines:
            for cl in re.split(r"[，,。；;|]+", sline):
                if re.search(rf"(?:向{opp_side}[^\n]{{0,8}}贴坡|{opp_side}侧[^\n]{{0,4}}{lm_name})", cl) and not re.search(r"画面|迎面|镜头左|镜头右|物理", cl):
                    findings.append(
                        LintFinding(
                            severity="ERROR",
                            code="M2-SPATIAL-SIDE-CONFLICT",
                            message=f"Landmark '{lm_name}' declared on {dec_side}侧 in GEO/Refs but acted on {opp_side}侧 in shot without camera-flip explanation.",
                            evidence=cl.strip()[:90],
                            fix_hint="Verify @loc_* plate ground truth and keep physical landmark side consistent across GEO and shots.",
                        )
                    )

    for side in ("左", "右"):
        if re.search(rf"{side}侧[^\n，。；|]{{0,6}}(?:泥草坡|草坡|山坡)", stripped) and re.search(rf"{side}侧[^\n，。；|]{{0,6}}(?:暗渠|水沟|深沟)", stripped):
            if not re.search(r"(?i)画面左|画面右|物理左侧|物理右侧|frame-LEFT|frame-RIGHT", stripped):
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code="M2-SPATIAL-SIDE-CONFLICT",
                        message=f"Both slope and ditch share bare '{side}侧' without World-vs-Camera coordinate mapping.",
                        fix_hint="Separate physical road side from camera screen side (画面左/右 + x %).",
                    )
                )

    for sline in shot_lines:
        for cl in re.split(r"[，,。；;|]+", sline):
            if re.search(r"(?:探出|伸出|趴在)车窗|\blean(?:s|ing)?\s+out\s+(?:of\s+)?(?:the\s+)?window\b", cl, re.I):
                if not re.search(r"(?i)左前|右前|左后|右后|左侧|右侧|主驾|副驾|driver|passenger|left|right", cl):
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code="M2-SPATIAL-PORTAL-VAGUE",
                            message="Vehicle window lean-out action lacks explicit physical window side & facing direction.",
                            evidence=cl.strip()[:90],
                            fix_hint="Pin exact physical window side + screen position + facing vector (e.g., 从车辆物理左侧主驾车窗探出，面朝画面右侧大G).",
                        )
                    )
            m_door = re.search(r"(?:拉开|推开|关上|甩关)(?:了)?车门", cl)
            if m_door:
                ctx_before = cl[:m_door.start()]
                if not re.search(r"左前|右前|左后|右后|左侧|右侧|主驾|副驾|尾门|驾驶", ctx_before):
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code="M2-SPATIAL-PORTAL-VAGUE",
                            message="Bare '车门' action lacks explicit physical door side or hinge direction.",
                            evidence=cl.strip()[:90],
                            fix_hint="Specify exact door side (e.g., 左前主驾门 / 右后车门 / 左铰链尾门).",
                        )
                    )

    if len(shot_lines) >= 3 and re.search(r"民宿|石墙|矮墙|面馆|牌坊|铁门|举升机|泥草坡|暗渠", stripped):
        for idx, sline in enumerate(shot_lines[1:], start=2):
            if re.search(r"持手机特写|看手机特写|手机特写|界面|弹窗|座舱内|车厢后排|车厢前排|后排侧视|后排阿哲|主驾位斜后|车内中景|主驾车门外后侧中近景", sline):
                continue
            has_bg_lm = bool(re.search(r"民宿|石墙|矮墙|山坡|泥草坡|暗渠|泥梁|谷侧|院墙|山谷|牧道|面馆|街道|背景|远景|后景", sline))
            has_screen_coord = bool(re.search(r"(?i)frame-(?:LEFT|RIGHT|CENTER)|画面(?:左|右|中左|中右)|(?<![A-Za-z])x\s*\d{1,2}%", sline))
            if not has_bg_lm and not has_screen_coord:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code="M2-SPATIAL-LANDMARK-DROP",
                        message=f"Exterior cut {idx} omits both background landmark depth layer and screen-side coordinates.",
                        evidence=sline[:100],
                        fix_hint="Re-anchor foreground screen zone (画面左/右) + background landmark depth layer (e.g., 背景右上方保留藏式民宿主楼).",
                    )
                )

    # S5: Cross-object / multi-vehicle relative scale anchor check (M2-SCALE-UNANCHORED)
    has_hero_veh = bool(re.search(r"大G|越野车|汽车|引擎盖", stripped))
    has_med_prop_or_animal = bool(re.search(r"大白菜|白菜|塑料桶|牦牛", stripped))
    has_second_veh = bool(re.search(r"五菱", stripped))
    if has_hero_veh and (has_med_prop_or_animal or has_second_veh):
        if not re.search(r"1/\d|比例|小于|窄于|高于|低于|齐平|大灯|肩高|窄约|小比例|宽约|高约|尺寸", stripped):
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code="M2-SCALE-UNANCHORED",
                    message="Co-frame vehicle + medium prop/animal/second vehicle lacks explicit relative-scale ratio anchor.",
                    fix_hint="Add visible-part relative ratio (e.g., 约与大灯直径相当，窄于引擎盖1/6 / 五菱比大G窄约四分之一).",
                )
            )

    # S6: 3-state trajectory direction vector check for projectiles / overtaking (M2-DIR-VECTOR-MISSING)
    traj_kw_re = re.compile(r"画面左|画面右|左上|右上|左下|右下|向画面|从画面|向左|向右|由左|由右|由后|向前|抛物线|斜坡|泥草坡")
    for sline in shot_lines:
        for cl in re.split(r"[，,。；;|]+", sline):
            m_act = re.search(r"(颠落|飞落|砸向|砸在|强超|超车)", cl)
            if m_act:
                ctx = sline[max(0, sline.find(cl) - 25):sline.find(cl) + len(cl)]
                if not traj_kw_re.search(ctx):
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code="M2-DIR-VECTOR-MISSING",
                            message=f"Motion/projectile action '{m_act.group(1)}' lacks explicit screen/trajectory direction vector.",
                            evidence=cl.strip()[:90],
                            fix_hint="State Initial -> Trajectory -> Final vector (e.g., 从画面左上方五菱后斗向画面右下方抛物线颠落).",
                        )
                    )

    # S7: -Z backward-looking LHD cabin left/right mirror check (M2-SPATIAL-CABIN-MIRROR)
    for sline in shot_lines:
        if re.search(r"(?:前风挡|车头|中控|由前向后)[^\n，。；|]{0,12}(?:回拍|向内拍|向后拍)|-Z[^\n，。；|]{0,12}(?:座舱|车内|回拍)", sline, re.I):
            if re.search(r"画面左(?:侧|前)?[^\n，。；|]{0,10}(?:主驾|方向盘)|画面右(?:侧|后)?[^\n，。；|]{0,8}右后", sline):
                findings.append(
                    LintFinding(
                        severity="ERROR",
                        code="M2-SPATIAL-CABIN-MIRROR",
                        message="-Z backward-looking cabin shot places LHD driver/wheel on screen-LEFT or rear-right seat on screen-RIGHT.",
                        evidence=sline[:110],
                        fix_hint="In -Z backward cabin shots, lock LHD driver & steering wheel on 画面右侧 and rear-right seat on 画面左侧.",
                    )
                )

    # S8: Rear-row close-up Z1/Z3 depth-occlusion check (M2-SPATIAL-ROW-COLLAPSE)
    for sline in shot_lines:
        if re.search(r"后排[^\n，。；|]{0,10}(?:特写|近景)", sline):
            if not re.search(r"前排(?:椅背|座椅|头枕)|前景[^\n，。；|]{0,12}虚化|后挡(?:风)?玻璃|尾门|D柱|C柱", sline):
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code="M2-SPATIAL-ROW-COLLAPSE",
                        message="Rear-row close-up lacks Z1 foreground front-seatback occlusion or Z3 rear glass boundary.",
                        evidence=sline[:100],
                        fix_hint="Specify Z1 blurred front headrest/seatback in foreground + Z3 rear tailgate glass directly behind.",
                    )
                )

    # S9: Conflicting-orientation exterior plates in 参考素材 (M2-SPATIAL-PLATE-CONFLICT)
    m_refs_s9 = re.search(
        r"(?im)^(?:参考素材|ACTIVE\s+REFERENCES)[^\n]*\n(.*?)(?=^(?:空间方位|光影|分镜|GEO|TIMELINE)|\Z)",
        stripped,
        re.DOTALL,
    )
    if m_refs_s9:
        ref_lines = m_refs_s9.group(1).splitlines()
        has_pos_slope = any(
            re.search(r"物理右侧[^\n]{0,16}(?:泥草坡|山坡)", rl) and not re.search(r"反向|迎面|山在左", rl)
            for rl in ref_lines
        )
        has_neg_plate = any(re.search(r"迎面[^\n]{0,16}(?:锚点|底板|构图)|山在左", rl) for rl in ref_lines)
        if has_pos_slope and has_neg_plate:
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code="M2-SPATIAL-PLATE-CONFLICT",
                    message="Reference list mixes +Z (mountain-RIGHT) and -Z (oncoming mountain-LEFT) exterior plates.",
                    fix_hint="Purge the opposite-facing @loc plate and bind ONLY a matching-orientation @loc_*_rev plate.",
                )
            )

    # S10: Spatial-constraint overload check (M2-SPATIAL-OVERLOAD)
    zh_total_s10 = len(re.findall(r"[\u4e00-\u9fff]", stripped))
    spatial_tokens = len(
        re.findall(
            r"画面左|画面右|画面中左|画面中右|物理左|物理右|左侧|右侧|中左|中右|(?<![A-Za-z])x\s*\d{1,2}%|Z1|Z2|Z3|-Z|\+Z|180\s*[°度]|轴线|投影",
            stripped,
        )
    )
    x_pct_count = len(re.findall(r"(?<![A-Za-z])x\s*\d{1,2}%", stripped))
    if spatial_tokens > 38 or x_pct_count > 6 or (len(shot_lines) >= 2 and zh_total_s10 > 1750 and len(stripped) > 2450):
        findings.append(
            LintFinding(
                severity="WARNING",
                code="M2-SPATIAL-OVERLOAD",
                message=(
                    f"Spatial/geometry constraint density (spatial_tokens={spatial_tokens}, x%={x_pct_count}, "
                    f"chars={len(stripped)}/{zh_total_s10} ZH) risks squeezing motion, physics, and acting tokens."
                ),
                fix_hint="State global GEO once and let orientation-matched refs carry geometry; cut repeated x%/Z1-Z3 tags from timeline/physics/locks so >=70% of tokens direct motion, physics, and acting.",
            )
        )

    # 15. Info summary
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
