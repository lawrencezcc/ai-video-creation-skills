#!/usr/bin/env python3
"""
Shared Deterministic Lint Core for Cinema AI Video Prompts & MAGI-2 Prompts.

Zero external dependencies (Python 3 stdlib only).
Provides:
  - Robust EN/ZH section & timecoded shot-row parsers (including 4-5 col pipe rows)
  - Shared deterministic timeline, shot-grammar, ref-scope, and spatial checks
  - Pixel-verified Asset-Manifest cross-checker (`--manifest`)
  - Multi-clip Storyboard sequence checker (`--storyboard`)
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


@dataclass
class LintFinding:
    severity: str  # "ERROR" | "WARNING" | "INFO"
    code: str
    message: str
    evidence: str = ""
    fix_hint: str = ""


@dataclass
class ParsedShot:
    index: int
    start: float
    end: float
    raw_line: str
    framing_seg: str
    action_seg: str
    cut_seg: str
    fov_deg: Optional[int]


SECTION_HEADER_PATTERNS = {
    "SCENE CONTEXT": r"(?:SCENE\s+CONTEXT|【?制式规格】?|【?场景上下文】?)",
    "ACTIVE REFERENCES": r"(?:ACTIVE\s+REFERENCES|【?参考素材(?:绑定)?】?|【?参考图绑定】?|【?素材映射】?)",
    "GEO SPATIAL LAYOUT": r"(?:GEO\s+SPATIAL\s+LAYOUT|LOCATION\s+MAP(?:\s*&\s*AXIS\s+LOCK)?|【?(?:纯)?空间(?:方位|地理|布局){1,2}(?:与轴线锁定)?】?)",
    "FIRST FRAME": r"(?:FIRST\s+FRAME(?:\s+AND\s+SPATIAL\s+BLOCKING)?|【?首帧(?:与空间调度)?】?)",
    "FORMAT MODE": r"(?:FORMAT(?:\s+MODE)?|【?格式(?:模式)?】?)",
    "OPTICS": r"(?:OPTICS|【?光学(?:镜头)?】?)",
    "CAMERA": r"(?:CAMERA|【?摄影机】?|【?机位】?)",
    "ACTION TIMING": r"(?:ACTION\s+TIMING|TIMELINE|SHOTS|【?时间码分镜(?:与物理表演)?】?|【?分镜时间轴】?|【?动作时间轴】?)",
    "PHYSICS": r"(?:PHYSICS|【?物理(?:规律|逻辑)?】?)",
    "LIGHTING": r"(?:LIGHTING|【?光影(?:融合(?:与抗抠图贴片)?|与质感融合)?】?)",
    "AUDIO": r"(?:AUDIO|SOUND|【?声音】?|【?音频】?)",
    "CHARACTER ACTING": r"(?:CHARACTER\s+ACTING|【?角色表演】?)",
    "POSITIVE CONSTRAINTS": r"(?:POSITIVE\s+(?:CONSTRAINTS|LOCKS)|【?连续性约束】?|【?正向锁定】?)",
}

TIMECODED_SHOT_RE = re.compile(
    r"^\s*(?:[-*•]\s*)?(?:(?:Shot|镜头)\s*\d+\s*[:：]\s*)?\[?\s*(\d+(?:\.\d+)?)\s*(?:s|秒)?\s*[–—~-]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)?(?=\]|\s|\||[:：]|$)",
    re.I,
)
_STRICT_TIMECODE_LINE_RE = re.compile(
    r"^\s*(?:[-*•]\s*)?(?:(?:Shot|镜头)\s*\d+\s*[:：]\s*)?(?:\[\s*\d+(?:\.\d+)?\s*(?:s|秒)?\s*[–—~-]\s*\d+(?:\.\d+)?\s*(?:s|秒)?\s*\]|\d+(?:\.\d+)?\s*(?:s(?![A-Za-z])|秒)?\s*[–—~-]\s*\d+(?:\.\d+)?\s*(?:s(?![A-Za-z])|秒|(?=\s*\||[:：])))",
    re.I,
)
TIMED_SPEECH_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*[–—~-]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)[^\"\n“”]*[\"“]([^\"”\n]+)[\"”]"
)
DECLARED_DUR_RE = re.compile(
    r"(?im)(?:^|\b)(?:FORMAT|格式|时长|duration)\s*[:：][^\n]*?(\d{1,3})\s*(?:s|sec|seconds|秒)(?=\b|$|[^\w])"
)

IMAGE_REF_RE = re.compile(r"(?i)@(?:Image|图片)\s*(\d+)|\{\{Node\s+(i-[A-Za-z0-9_-]+)\}\}")
VIDEO_REF_RE = re.compile(r"(?i)@(?:Video|视频)\s*(\d+)|\{\{Node\s+(v-[A-Za-z0-9_-]+)\}\}")
AUDIO_REF_RE = re.compile(r"(?i)@(?:Audio|音频)\s*(\d+)|\{\{Node\s+(a-[A-Za-z0-9_-]+)\}\}")
_ASSET_TAG_PREFIXES = r"(?:char|loc|int|veh|prop|kf|ui|scale|crowd|env|ref|sheet)"
TAG_REF_RE = re.compile(rf"(@{_ASSET_TAG_PREFIXES}_[A-Za-z0-9_-]+)")

FLAT_LIGHT_WASH_RE = re.compile(
    r"(?i)(?:wraps?\s+evenly\s+across\s+faces|evenly\s+lit\s+faces|均匀平光|均匀照亮(?:面部|全脸))"
)
EXAGGERATED_MUGGING_RE = re.compile(
    r"(?i)(?:unmistakable[^\n]{0,20}grin|barely\s+contain|eyes\s+shine\s+wide|瞪大双眼|双眸骤睁|双眼骤睁|猛睁双眼|咧嘴大笑|掩饰不住的大笑)"
)
BILLBOARD_PROP_RE = re.compile(
    r"(?i)(?:正面朝向镜头静止清晰显示|屏幕朝向镜头|screen\s+facing\s+camera\s+directly|giant\s+bold\s+text|大字显示)"
)
EXPLICIT_CATCHLIGHT_TOKEN_RE = re.compile(
    r"(?i)(?:catch-?lights?|corneal\s+(?:catchlights?|reflections?)|眼神光|角膜[^\n，。；]{0,6}反光)"
)
OVERBLOWN_CATCHLIGHT_RE = re.compile(
    r"(?i)(?:(?:bright|crisp|glistening|brightening|glowing|shining)\s+(?:[a-z]+\s+){0,2}(?:catch-?lights?|corneal)|catch-?lights?\s+in\s+(?:both\s+)?pupils|眼神光[^\n，。；]{0,6}(?:锐利|明亮|清亮|闪亮|耀眼|璀璨)|(?:清亮|明亮|锐利|璀璨|闪亮)[^\n，。；]{0,4}眼神光|两粒[^\n，。；]{0,6}(?:红烛|烛火|灯火)?眼神光)"
)
DEFENSIVE_NEG_RE = re.compile(
    r"(?i)(?:严禁|绝不|切勿|不得|不要|禁止|\bnever\b|\bdo\s+not\b|\bdon't\b|\bno\s+[a-z0-9_-]+)"
)
ALLOWED_STANDARD_NEG_RE = re.compile(
    r"(?i)(?:no\s+music|no\s+background\s+music|no\s+subtitles|no\s+watermark|no\s+text\s+overlays?|lips?\s+(?:do\s+not|don't)\s+move|no\s+cuts|no\s+speed\s+ramps|no\s+repeated\s+frames|no\s+delayed\s+reveal|no\s+empty\s+establishing|无配乐|无水印|无字幕|无自动生成字幕|嘴唇[^\n]{0,12}不动|绝不越过|不越过|never\s+cross(?:es)?\s+(?:the\s+)?180)"
)

MIXED_SHOT_SCALE_PATTERNS = [
    re.compile(
        r"(?:中近景|中景|全景|远景|近景)[^\n|]{0,14}(?:接|转|闪过|切入|推至|拉至)[^\n|]{0,12}(?:手机微距|手机特写|屏幕特写|界面特写|微距)"
    ),
    re.compile(
        r"(?:手机|屏幕)?(?:微距|特写)[^\n|]{0,12}(?:稳拉至|拉至|转至|转)[^\n|]{0,8}(?:中景|中近景|全景|近景)"
    ),
    re.compile(
        r"(?i)(?:medium(?:-close)?|wide)[^\n|]{0,20}(?:zoom|pull|flash|cut)[^\n|]{0,15}(?:phone|screen)\s*(?:macro|close-up)"
    ),
    re.compile(
        r"(?i)(?:phone|screen)\s*(?:macro|close-up)[^\n|]{0,20}(?:pull|zoom)\s*out\s*to\s*(?:medium|wide)"
    ),
]

ZH_NUM_MAP = {
    "双": 2,
    "两": 2,
    "二": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "seven": 7,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
}

COORD_JARGON_RE = re.compile(r"(?<![A-Za-z0-9])[+-]Z(?![A-Za-z0-9])|\bZ[123]\b")

BOILERPLATE_CLICHES = (
    r"边缘包光",
    r"接触阴影",
    r"偏心角膜微反光",
    r"严守180[°度]轴线",
    r"固定机位稳拍",
    r"其余未发言角色[^\n，。；]{0,12}闭合",
    r"对白与口型严格同步",
)

HANDHELD_PROP_CLASSES = (
    r"保温杯|水杯|杯子|flask|cup",
    r"浴巾|毛巾|towel",
    r"墨镜|眼镜|sunglasses|glasses",
    r"拖车绳|麻绳|tow\s*rope",
    r"香烟|烟盒|cigarette",
    r"打火机|lighter",
    r"手电|flashlight",
    r"POS机|\bpos\b",
    r"钥匙|key",
    r"请柬|invite",
    r"私印|印章|seal",
    r"阴模|印模",
    r"银簪|发簪|hairpin",
    r"折扇|扇子",
    r"玉佩|玉坠",
    r"草呈|公文|契约|地契|书信|scroll|letter",
    r"托盘|漆盘|tray",
    r"笔洗|茶盏|茶杯",
    r"灯笼|lantern",
    r"匕首|短刀|长剑|dagger|sword",
    r"手枪|pistol",
    r"芯片|U盘|门禁卡|keycard",
    r"药瓶|vial",
)

PROP_NOUN_LIST = (
    "保温杯",
    "浴巾",
    "毛巾",
    "墨镜",
    "拖车绳",
    "香烟",
    "烟盒",
    "吊牌",
    "氧气罐",
    "协议",
    "合同",
    "白菜",
    "手电",
    "请柬",
    "手机",
    "私印",
    "印章",
    "阴模",
    "银簪",
    "发簪",
    "折扇",
    "玉佩",
    "草呈",
    "契约",
    "托盘",
    "笔洗",
    "灯笼",
    "匕首",
    "手枪",
    "芯片",
    "门禁卡",
    "药瓶",
)


def _code(prefix: str, suffix: str) -> str:
    """Map canonical suffix to Cinema ('F') or MAGI-2 ('M2') finding code."""
    if prefix == "M2":
        overrides = {
            "CHRONO-GAP-OVERLAP": "M2-CHRONO-TIMELINE",
            "ACTION-OVERLOAD": "M2-SHOT-ACTION-OVERLOAD",
            "BILLBOARD-PROP": "M2-BILLBOARD-TEXT-RISK",
            "EYE-CATCHLIGHT-OVERDONE": "M2-EYE-CATCHLIGHT-OVERDONE",
            "REF-SCOPE": "F-REF-SCOPE",
        }
        return overrides.get(suffix, f"M2-{suffix}")
    if suffix == "EYE-CATCHLIGHT-OVERDONE":
        return "W-EYE-CATCHLIGHT-OVERDONE"
    return f"F-{suffix}"


_CANONICAL_HEADER_RES = [
    (
        key,
        re.compile(rf"^\s*{pat}(?:（[^）]*）|\([^)]*\))?(?:\s*[:：]\s*(?P<inline>.*))?$", re.I),
    )
    for key, pat in SECTION_HEADER_PATTERNS.items()
]
_ZH_NON_HEADER = r"(?!(?:对白|画外音|拟音|环境音|配乐|台词|音效|左侧|右侧|画面左|画面右)[\s:：])"
_GENERIC_HEADER_RE = re.compile(
    rf"^(?:(?-i:[A-Z][A-Z0-9 &/:-]{{3,}})(?:\s*[:：].*)?$|【[\u4e00-\u9fffA-Za-z0-9·\s]{{2,18}}】|{ _ZH_NON_HEADER }[\u4e00-\u9fff]{{2,10}}\s*[:：])"
)
_REF_ZH_BASE = r"(?:角色|人物|主角|配角|群众|群演|地点|场景|外景|内景|环境|底板|底图|背景|车辆|载具|车内|座舱|道具|物品|物体|服装|造型|首帧|起势帧|关键帧|尾帧|参考|素材|资产|音频|声纹|声线|配音|对白|界面|UI|屏幕|手机界面|特效|光影|风格)"
_REF_ZH_QUAL = r"(?:参考|底板|底图|锚点|素材|资产|三视图|三视角|立绘|形象|造型|外观|内饰|座舱|质感|声纹|声线|界面|样本|图|板|表|卡)"
_REF_ZH_STRICT_BASE = r"(?:角色|人物|主角|配角|群众|群演|地点|场景|外景|内景|环境|底板|底图|背景|车辆|载具|车内|座舱|道具|物品|物体|服装|造型|起势帧|关键帧|尾帧|参考图|参考视频|参考音频|素材|资产|音频|声纹|声线|配音|界面|UI|屏幕|手机界面)"
_REF_EN_BASE = r"(?:Hero|Character|Cast|Actor|Subject|Location|Scene|Environment|Setting|Background|Plate|Vehicle|Car|Interior|Cabin|Prop|Object|Wardrobe|Costume|Keyframe|Ref(?:erence)?|Asset|Image|Video|Audio|Voice|UI|Screen)"
_REF_EN_QUAL = r"(?:Ref(?:erence)?|Plate|Sheet|Asset|Image|Anchor|Voice|Audio|Video|Card|Look|Map|Board|Turnaround|Model)"
_REF_ROLE_LABEL = (
    rf"(?:"
    rf"{_REF_ZH_BASE}{_REF_ZH_QUAL}{{1,2}}(?:#?\d{{1,3}}|(?-i:[A-Z](?![a-z])))?"
    rf"|{_REF_ZH_STRICT_BASE}(?:#?\d{{1,3}}|(?-i:[A-Z](?![a-z])))?"
    rf"|(?:First[- ]?Frame|Start(?:ing)?\s*Frame|End\s*Frame|Style|Lighting)(?:\s+{_REF_EN_QUAL}){{1,2}}(?:\s*(?:#?\d{{1,3}}|(?-i:[A-Z](?![a-z]))))?"
    rf"|{_REF_EN_BASE}(?:\s+{_REF_EN_QUAL}){{0,2}}(?:\s*(?:#?\d{{1,3}}|(?-i:[A-Z](?![a-z]))))?"
    rf")"
)
_REF_DECL_PREFIX_RE = re.compile(
    rf"^(?:(?:[-*•]|\d+[.)]|\[\d+\])\s*)?(?:[*`]+\s*)?"
    rf"(?:{_REF_ROLE_LABEL}(?:\s*(?:（[^）\n]{{1,48}}）|\([^)\n]{{1,64}}\)))?(?:\s*[*`]+)?\s*[:：]\s*|[\[\【]{_REF_ROLE_LABEL}[\]\】]\s*)?"
    rf"(?:[*`]+\s*)?"
    rf"(?P<token>(?:"
    rf"\{{\{{Node\s+(?P<node_id>[iva]-[A-Za-z0-9_-]+)\}}\}}"
    rf"|@(?P<at_img>Image|图片)\s*(?P<at_img_num>\d+)"
    rf"|@(?P<at_aud>Audio|音频)\s*(?P<at_aud_num>\d*)"
    rf"|@(?P<at_vid>Video|视频)\s*(?P<at_vid_num>\d*)"
    rf"|(?P<at_tag>@{_ASSET_TAG_PREFIXES}_[A-Za-z0-9_-]+)"
    rf"|(?P<bare_img>Image|参考图)\s*(?P<bare_img_num>\d*)(?:\s*[:：]|(?=\s*(?:={{1,2}}|->|→|/|（|\()))"
    rf"|(?P<bare_aud>Audio|参考音频)\s*(?P<bare_aud_num>\d*)\s*[:：]"
    rf"|(?P<bare_vid>Video|参考视频)\s*(?P<bare_vid_num>\d*)\s*[:：]"
    rf"|(?P<at_other>@[A-Za-z_][A-Za-z0-9_-]*)"
    rf"))",
    re.I,
)
_REF_ITEM_START_RE = _REF_DECL_PREFIX_RE
_FORMAT_ATOM = (
    r"(?:[（(]?"
    r"(?:\d+(?:\.\d+)?\s*(?:fps\b|帧(?:\/秒|每秒)?)"
    r"|\d{3,4}[pPiI]\b|[248][kK]\b|\d{3,4}\s*[x×]\s*\d{3,4}\b|(?:UHD|FHD|QHD|HD|SD)\b"
    r"|(?:16:9|21:9|9:16|4:3|3:4|1:1|4:5|5:4|3:2|2:3|2\.3[59]:1|1\.85:1|1\.90:1)(?![\dA-Za-z:])"
    r"|\d+(?:\.\d+)?\s*(?:s\b|sec(?:onds?)?\b|秒)"
    r"|(?:single|one)\s+(?:continuous\s+)?(?:take|shot)\b"
    r"|controlled\s+(?:multi[- ]?shot|single[- ]?shot|cuts?|sequence|pacing)\b"
    r"|continuous\s+(?:take|shot)\b"
    r"|multi[- ]?shot(?:\s+(?:sequence|pacing|narrative|mode))?\b"
    r"|(?:two|three|four|five|six|\d+)\s+(?:shots|cuts|hard\s+cuts)\b"
    r"|no\s+(?:hard\s+)?cuts?\b"
    r"|(?:一镜到底|单镜头|双镜头|三镜头|四镜头|五镜头|六镜头|多镜头|精确硬切|硬切叙事|横屏|竖屏|宽银幕|无切镜))"
    r"[)）]?)"
)
_FORMAT_SEP = r"(?:\s*(?:[,;/|·•，、；／｜\-—+@]|\bat\b)\s*|\s+(?:(?:and|with|in|@|at)\s+)?)"
_FORMAT_SPEC_LINE_RE = re.compile(
    rf"^(?:[-*•]\s*)?(?:"
    rf"{_FORMAT_ATOM}(?:{_FORMAT_SEP}{_FORMAT_ATOM})*\s*[.。;；]?"
    rf"|(?:(?:aspect(?:\s+ratio)?|resolution|duration|frame\s*rate|fps|bitrate|codec|format|mode|pacing|shot\s+count)\s*[:：=]|(?:画幅|比例|分辨率|帧率|时长|格式|节奏|镜头数)\s*[:：])[^\n]{{1,60}}"
    rf")$",
    re.I,
)


def _parse_section_blocks(text: str) -> List[Tuple[str, int, int, str]]:
    """Line-by-line deterministic section state machine returning (header, start_line, end_line, body)."""
    lines = text.splitlines()
    blocks: List[Tuple[str, int, int, str]] = []
    cur_hdr: Optional[str] = None
    cur_start = 0
    buf: List[str] = []

    def _flush(end_idx: int) -> None:
        if cur_hdr is not None:
            body = "\n".join(buf).strip()
            if body:
                blocks.append((cur_hdr, cur_start, end_idx, body))

    for idx, raw in enumerate(lines):
        stripped_ln = raw.strip()
        matched_hdr: Optional[str] = None
        inline_text = ""
        for key, hre in _CANONICAL_HEADER_RES:
            m = hre.match(stripped_ln)
            if m:
                matched_hdr = key
                inline_text = (m.group("inline") or "").strip()
                break

        if matched_hdr is not None:
            _flush(idx)
            cur_hdr = matched_hdr
            cur_start = idx
            buf = [inline_text] if inline_text else []
            continue

        # Inside AUDIO, keep Shot N / Dialogue / Foley / Rain lines inside AUDIO; only canonical headers or 【...】 terminate it
        if cur_hdr == "AUDIO":
            if re.match(r"^【[\u4e00-\u9fffA-Za-z0-9·\s]{2,18}】", stripped_ln):
                _flush(idx)
                cur_hdr = None
                buf = []
                continue
            buf.append(raw)
            continue

        # Outside AUDIO, Shot N / 镜头N / strict timecoded line starts or stays in ACTION TIMING (HARD CUT stays inside current block, never starts a fresh ACTION TIMING mid-prose)
        is_subshot_marker = bool(
            re.match(r"^(?:[-*•]\s*)?(?:SHOT\s+\d+\b|镜头\s*\d+\b)", stripped_ln, re.I)
            or (cur_hdr == "ACTION TIMING" and re.match(r"^(?:[-*•]\s*)?HARD CUT\b", stripped_ln, re.I))
            or _STRICT_TIMECODE_LINE_RE.match(stripped_ln)
        )
        if is_subshot_marker:
            if cur_hdr != "ACTION TIMING":
                _flush(idx)
                cur_hdr = "ACTION TIMING"
                cur_start = idx
                buf = [raw]
            else:
                buf.append(raw)
            continue
        is_indented = raw.startswith((" ", "\t"))
        if cur_hdr == "ACTIVE REFERENCES":
            if is_indented or stripped_ln.startswith("#"):
                buf.append(raw)
                continue
            if stripped_ln:
                if _REF_ITEM_START_RE.match(stripped_ln):
                    buf.append(raw)
                    continue
                _flush(idx)
                cur_hdr = None
                buf = []
        if cur_hdr == "FORMAT MODE" and stripped_ln and not is_indented:
            if _FORMAT_SPEC_LINE_RE.match(stripped_ln):
                buf.append(raw)
                continue
            # If Format: already has its spec line (inline or 1st line), non-format prose ends FORMAT MODE
            if buf:
                _flush(idx)
                cur_hdr = None
                buf = []
        if cur_hdr is not None and not is_indented and _GENERIC_HEADER_RE.match(stripped_ln):
            _flush(idx)
            cur_hdr = None
            buf = []
            continue

        if cur_hdr is not None:
            buf.append(raw)

    _flush(len(lines))
    return blocks


def extract_sections(text: str, header: str) -> List[str]:
    return [body for h, _, _, body in _parse_section_blocks(text) if h == header]


def _strip_sections_by_span(text: str, headers: Sequence[str]) -> str:
    """Remove exact [start_line, end_line) spans of named sections without touching identical lines elsewhere."""
    target = set(headers)
    lines = text.splitlines()
    drop_ranges = [(st, en) for h, st, en, _ in _parse_section_blocks(text) if h in target]
    if not drop_ranges:
        return text
    kept: List[str] = []
    for idx, ln in enumerate(lines):
        if any(st <= idx < en for st, en in drop_ranges):
            continue
        kept.append(ln)
    return "\n".join(kept)


def extract_section(text: str, header: str) -> str:
    return "\n".join(extract_sections(text, header))


def extract_declared_duration(text: str) -> Optional[float]:
    m = DECLARED_DUR_RE.search(text)
    if m:
        return float(m.group(1))
    first_line = text.strip().splitlines()[0] if text.strip() else ""
    m2 = re.search(r"(\d+(?:\.\d+)?)\s*(?:秒|s\b)", first_line, re.I)
    return float(m2.group(1)) if m2 else None


def parse_timeline_shots(text: str) -> List[ParsedShot]:
    """Parse timecoded shot lines, accurately handling 3-to-5 column pipe layouts."""
    tl_sec = extract_section(text, "ACTION TIMING")
    has_tl_sec = bool(tl_sec)
    if has_tl_sec:
        tl_text = tl_sec
    else:
        # Strip exact AUDIO and ACTIVE REFERENCES spans so audio timecodes are not parsed as visual shots
        tl_text = _strip_sections_by_span(text, ("AUDIO", "ACTIVE REFERENCES"))
    shots: List[ParsedShot] = []
    for raw in tl_text.splitlines():
        s = raw.strip()
        m = TIMECODED_SHOT_RE.match(s)
        if not m:
            continue
        # Require closed [t0-t1] brackets, explicit unit (s/秒), or immediate pipe/colon delimiter after the timecode
        if not _STRICT_TIMECODE_LINE_RE.match(s):
            continue
        t_start, t_end = float(m.group(1)), float(m.group(2))
        parts = [p.strip() for p in s.split("|")]
        framing_seg = ""
        action_seg = s
        cut_seg = ""
        if len(parts) >= 4 and re.match(r"^(?:镜头\s*\d+|Shot\s*\d+)$", parts[1], re.I):
            # Format: [t0-t1] | 镜头1 | Framing | Action | Cut
            framing_seg = parts[2]
            action_seg = parts[3]
            cut_seg = parts[4] if len(parts) >= 5 else ""
        elif len(parts) >= 3:
            # Format: [t0-t1] Shot 1 | Framing | Action | Cut
            framing_seg = parts[1]
            action_seg = parts[2]
            cut_seg = parts[3] if len(parts) >= 4 else ""
        fov_m = re.search(r"\b(\d{1,3})\s*°", framing_seg or s)
        fov_deg = int(fov_m.group(1)) if fov_m else None
        shots.append(
            ParsedShot(
                index=len(shots) + 1,
                start=t_start,
                end=t_end,
                raw_line=s,
                framing_seg=framing_seg,
                action_seg=action_seg,
                cut_seg=cut_seg,
                fov_deg=fov_deg,
            )
        )
    return shots


def extract_storyboard_prompts(md_path: Path) -> List[Tuple[str, str]]:
    """Extract (heading_label, prompt_text) pairs from ```text fences in markdown."""
    content = md_path.read_text(encoding="utf-8")
    lines = content.splitlines()
    prompts: List[Tuple[str, str]] = []
    current_label = md_path.stem
    in_fence = False
    in_other_fence = False
    buf: List[str] = []
    for ln in lines:
        s = ln.strip()
        if in_fence:
            if s == "```":
                in_fence = False
                block = "\n".join(buf).strip()
                if not block:
                    raise ValueError(f"Empty ```text prompt block under '{current_label}' in storyboard '{md_path}'.")
                prompts.append((current_label, block))
            else:
                buf.append(ln)
        elif in_other_fence:
            if s == "```":
                in_other_fence = False
        else:
            hm = re.match(r"^#{2,4}\s+(.+)$", s)
            if hm:
                idm = re.search(r"(EP\d+-S\d+-C\d+)", hm.group(1))
                current_label = idm.group(1) if idm else hm.group(1).strip("`* ")
            elif re.match(r"^```(?:text)?\s*$", s, re.I):
                in_fence = True
                buf = []
            elif s.startswith("```"):
                in_other_fence = True
    if in_fence:
        raise ValueError(f"Unclosed ```text code fence in storyboard '{md_path}'.")
    return prompts


def extract_all_ref_ids(text: str, include_active_bare: bool = True) -> List[str]:
    """Return ordered unique image Node IDs or @tags referenced in prompt."""
    seen: List[str] = []
    for m in IMAGE_REF_RE.finditer(text):
        rid = m.group(2) or f"@Image{m.group(1)}"
        if rid not in seen:
            seen.append(rid)
    for m in TAG_REF_RE.finditer(text):
        rid = m.group(1)
        if rid not in seen:
            seen.append(rid)
    if include_active_bare and re.search(r"(?:Image|参考图)", text, re.I):
        active_refs = extract_section(text, "ACTIVE REFERENCES")
        if active_refs:
            for entry_txt in _group_active_ref_entries(active_refs):
                rkind, decl_ids = _parse_ref_declaration(entry_txt)
                if rkind == "visual":
                    for did in decl_ids:
                        if did not in seen:
                            seen.append(did)
    return seen


def _group_active_ref_entries(active_refs: str) -> List[str]:
    """Group each ACTIVE REFERENCES item with its indented continuation lines (without merging uniformly-indented ref items)."""
    entries: List[str] = []
    for raw in active_refs.splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if raw.startswith((" ", "\t")) and entries and not _REF_ITEM_START_RE.match(s):
            entries[-1] = f"{entries[-1]}\n{s}"
        else:
            entries.append(s)
    return entries


_REF_ALIAS_NEXT_RE = re.compile(
    r"^\s*(?:={1,2}|->|→|/|（|\()\s*(?:[^（）()\n]{1,40}[｜|/]\s*)?(?:"
    r"\{\{Node\s+(?P<node_id>[iva]-[A-Za-z0-9_-]+)\}\}"
    r"|@(?P<at_img>Image|图片)\s*(?P<at_img_num>\d+)"
    rf"|(?P<at_tag>@{_ASSET_TAG_PREFIXES}_[A-Za-z0-9_-]+)"
    r"|(?P<bare_img>Image|参考图)\s*(?P<bare_img_num>\d+)(?!\d)"
    r")\s*(?:）|\))?",
    re.I,
)


def _parse_ref_declaration(entry_txt: str) -> Tuple[str, List[str]]:
    """Return (kind, declared_ids) from the declaration prefix & explicit aliases of an ACTIVE REFERENCES entry."""
    head = entry_txt.splitlines()[0].strip() if entry_txt.strip() else ""
    m = _REF_DECL_PREFIX_RE.match(head)
    if not m:
        return ("unknown", [])
    kind = "visual"
    ids: List[str] = []
    nid = m.group("node_id")
    if nid:
        kind = "audio" if nid.startswith("a-") else ("video" if nid.startswith("v-") else "visual")
        ids.append(nid)
    elif m.group("at_img"):
        ids.append(f"@Image{m.group('at_img_num')}")
    elif m.group("at_aud") or m.group("bare_aud"):
        kind = "audio"
    elif m.group("at_vid") or m.group("bare_vid"):
        kind = "video"
    elif m.group("at_tag"):
        ids.append(m.group("at_tag"))
    elif m.group("bare_img"):
        num = m.group("bare_img_num")
        if num:
            ids.append(f"@Image{num}")

    pos = m.end()
    while pos < len(head):
        am = _REF_ALIAS_NEXT_RE.match(head[pos:])
        if not am:
            break
        aid: Optional[str] = None
        if am.group("node_id"):
            aid = am.group("node_id")
        elif am.group("at_img"):
            aid = f"@Image{am.group('at_img_num')}"
        elif am.group("at_tag"):
            aid = am.group("at_tag")
        elif am.group("bare_img"):
            aid = f"@Image{am.group('bare_img_num')}"
        if aid and aid not in ids:
            ids.append(aid)
        pos += am.end()
    return (kind, ids)


def _lookup_manifest_entry(manifest: Dict[str, Any], rid: str) -> Any:
    if rid in manifest:
        return manifest[rid]
    if rid.startswith("@"):
        bare = rid[1:]
        if bare in manifest:
            return manifest[bare]
    elif f"@{rid}" in manifest:
        return manifest[f"@{rid}"]
    if rid.startswith("@Image") and rid[6:].isdigit():
        num = rid[6:]
        for cand in (f"@Image {num}", f"Image {num}", f"Image{num}"):
            if cand in manifest:
                return manifest[cand]
    return None


def _extract_clause_ref_ids(txt: str) -> set:
    ids = set(extract_all_ref_ids(txt, include_active_bare=False))
    for m in re.finditer(r"(?i)(?:(?<![A-Za-z0-9_])Image|参考图)\s*(\d+)(?!\d)", txt):
        ids.add(f"@Image{m.group(1)}")
    return ids


def _build_ref_alias_tables(active_refs: str) -> Tuple[Dict[str, str], Dict[str, set]]:
    """Compute transitive alias equivalence classes and merged ref descriptions across aliases."""
    raw_adj: Dict[str, set] = {}
    raw_lines: Dict[str, List[str]] = {}
    for entry_txt in _group_active_ref_entries(active_refs):
        _, decl_ids = _parse_ref_declaration(entry_txt)
        for did in decl_ids:
            raw_lines.setdefault(did, []).append(entry_txt)
            raw_adj.setdefault(did, set()).update(d for d in decl_ids if d != did)

    alias_map: Dict[str, set] = {}
    for node in raw_adj:
        if node in alias_map:
            continue
        comp: set = set()
        stack = [node]
        while stack:
            cur = stack.pop()
            if cur in comp:
                continue
            comp.add(cur)
            stack.extend(raw_adj.get(cur, ()))
        for member in comp:
            alias_map[member] = comp - {member}

    ref_line_map: Dict[str, str] = {}
    for did in set(raw_lines) | set(alias_map):
        comp_ordered = [did] + sorted(alias_map.get(did, set()))
        merged: List[str] = []
        for m_id in comp_ordered:
            for e_txt in raw_lines.get(m_id, ()):
                if e_txt not in merged:
                    merged.append(e_txt)
        ref_line_map[did] = "\n".join(merged).strip()
    return ref_line_map, alias_map


_COOCCUR_UNIT = r"(?:\{\{Node\s+[iva]-[A-Za-z0-9_-]+\}\}|@[A-Za-z0-9_-]+|(?!\{\{Node\b|@[A-Za-z0-9_-])[^\n，,。；])"
_COOCCUR_CORE_PAT = (
    rf"(?:与|和|跟|对照(?![图片表])|对比(?![图片表])|区别于|不同于|相比)\s*"
    rf"(?:"
    rf"(?:同场|同框|对照(?![图片表])|对比(?![图片表])|区分)"
    rf"|{_COOCCUR_UNIT}{{1,36}}?(?:"
    rf"同场|同框|对照(?![图片表])|对比(?![图片表])|区分"
    rf"|不同(?!颜色|大小|款式|型号|材质|尺寸|形状|风格|角度|景别|机位|构图|位置|方向"
    rf"|(?:\s*的)?(?:(?!与|跟|对比|对照|相比|区别于|不同于|是|为|，|,|。|；)[^\n]){{0,18}}(?:同场|同框|对照(?![图片表])|对比(?![图片表])|区分))"
    rf")"
    rf")"
)
_COOCCUR_STRIP_RE = re.compile(
    rf"(?:(?:并|并且|而且|且|而)\s*)?(?:"
    rf"{_COOCCUR_CORE_PAT}(?:的)?"
    rf"|(?:并非|不是)(?:(?!而是|而(?:改|换|用|取|转|采|选|为)(?![^\n，,。；]*[，,]?\s*而是)|但是|但|不过|却){_COOCCUR_UNIT}){{1,24}}"
    rf")",
    re.I,
)
_REF_TOKEN_START_PAT = (
    r"(?:(?:对照(?![图片表])|对比(?![图片表])|相比|不同于|区别于|与|和|跟)\s*)?"
    rf"(?:\{{\{{Node\s+[iva]-[A-Za-z0-9_-]+\}}\}}|@(?:Image|图片)\s*\d+|@{_ASSET_TAG_PREFIXES}_[A-Za-z0-9_-]+|(?<![A-Za-z0-9_])(?:Image|参考图)\s*\d+)"
)
_CONJ_OPT = r"(?:(?:并且|以及|而且|但是|不过|同时|并|而|且|但|\b(?:and|but|while|whereas|vs\.?)\b)\s*)?"
_COOCCUR_CLAUSE_PAT = _COOCCUR_CORE_PAT
_SELF_DEICTIC_PAT = r"(?:本图|本底板|本物件|自身|\bthis\s+(?:image|plate|ref)\b)"
_HARD_CLAUSE_SPLIT_RE = re.compile(r"([，,、/／|｜]|而(?!且))")
_TRAILING_SUBJECT_ID_RE = re.compile(
    rf"(?:的)?是\s*(?:(?:本图|本底板|当前|此镜|该镜|所)?(?:采用|使用|绑定|对应|指向|选用|参照)?(?:的)?\s*)?((?:\{{\{{Node\s+[iva]-[A-Za-z0-9_-]+\}}\}}|@(?:Image|图片)\s*\d+|@{_ASSET_TAG_PREFIXES}_[A-Za-z0-9_-]+|(?<![A-Za-z0-9_])(?:Image|参考图)\s*\d+))\s*$",
    re.I,
)
_SHARED_LIST_PRED_RE = re.compile(r"(?:为特征|为特点|为布局|为构图|为基准|为主|构图|布局|设计|所示)(?:的)?是\s*")
_ROLE_NOUN_PRED_RE = re.compile(r"(?:底板|底图|机位|锚点|参考|素材|备选|备用|图|板)\s*(?:的)?是\s*")
_BACKUP_ROLE_PRED_RE = re.compile(r"(?:备用|备选|另(?:一|外)?|次选|对照|对比)[^\n，,。；]{0,8}(?:底板|底图|机位|锚点|参考|素材|图|板)\s*(?:的)?是\s*")
_TERRAIN_CONJ_RE = re.compile(r"(?:并且|而且|且|并)")
_HAS_FEAT_RE = re.compile(r"山坡|草坡|路肩|暗渠|水沟|深沟")
_DIR_TOKEN_RE = re.compile(r"(?:在|位于)?(?:画面)?(?:左右[两双]?[侧边岸]|左(?!右)|(?<!左)右)(?:侧|边|岸)?")
_HAS_DIR_RE = _DIR_TOKEN_RE


_DIR_GAZE_PREFIX_RE = re.compile(r"(?:指向|朝向|面向|对着|望向|转向|驶向|偏往|朝)\s*$")
_DIR_TERRAIN_TARGET_RE = re.compile(
    r"\s*(?:的\s*)?(?:(?!路牌|标牌|标志|牌子|箭头|车|人|旁|外|边)[^\s，,。；、/／|｜在是有与和及并而向着往]){0,10}(?:山坡|草坡|路肩|暗渠|水沟|深沟)"
)
_TIGHT_ATTR_BETWEEN_RE = re.compile(
    r"\s*(?:的\s*)?(?:[^\s，,。；、/／|｜左右是存在有为邻近靠对占映衬下中内上旁侧边和与及并且而向着往]){0,6}(?:的\s*)?"
)
_PREP_TERRAIN_NP_RE = re.compile(
    r"\s*(?:的\s*)?(?:[^\s，,。；、/／|｜是存在有为和与及并且而]){0,6}(?:山坡|草坡|路肩|暗渠|水沟|深沟)的"
)


def _extract_dir_tokens(seg: str) -> List[Tuple[int, int, str]]:
    out: List[Tuple[int, int, str]] = []
    seg_len = len(seg)
    for m in _DIR_TOKEN_RE.finditer(seg):
        st, en = m.start(), m.end()
        if _DIR_GAZE_PREFIX_RE.search(seg, max(0, st - 12), st) and not _DIR_TERRAIN_TARGET_RE.match(
            seg, en, min(seg_len, en + 24)
        ):
            continue
        tok = m.group(0)
        if "左" in tok and "右" in tok:
            out.append((st, en, "left"))
            out.append((st, en, "right"))
        else:
            out.append((st, en, "left" if "左" in tok else "right"))
    return out


def _parse_fenbie_terrain_bindings(seg: str) -> Optional[Dict[str, set]]:
    if "分别" not in seg:
        return None
    fb_pos = seg.find("分别")
    lhs_raw = seg[:fb_pos].strip()
    rhs_raw = seg[fb_pos + 2 :].strip()
    lhs_items = [x.strip() for x in re.split(r"[、/／和与及]+", lhs_raw) if x.strip()]
    rhs_items = [x.strip() for x in re.split(r"[、/／和与及]+", rhs_raw) if x.strip()]
    if len(lhs_items) < 2 or len(lhs_items) != len(rhs_items):
        return None
    lhs_dirs = [_extract_dir_tokens(x) for x in lhs_items]
    rhs_dirs = [_extract_dir_tokens(x) for x in rhs_items]
    lhs_feats = [_HAS_FEAT_RE.findall(x) for x in lhs_items]
    rhs_feats = [_HAS_FEAT_RE.findall(x) for x in rhs_items]

    out: Dict[str, set] = {}
    if all(rhs_dirs) and any(lhs_feats) and not any(lhs_dirs) and not any(rhs_feats):
        for f_list, d_list in zip(lhs_feats, rhs_dirs):
            for f_tok in f_list:
                f_cls = "slope" if re.search(r"山坡|草坡|路肩", f_tok) else "ditch"
                for _, _, d_dir in d_list:
                    out.setdefault(f_cls, set()).add(d_dir)
        return out
    if all(lhs_dirs) and any(rhs_feats) and not any(rhs_dirs) and not any(lhs_feats):
        for d_list, f_list in zip(lhs_dirs, rhs_feats):
            for f_tok in f_list:
                f_cls = "slope" if re.search(r"山坡|草坡|路肩", f_tok) else "ditch"
                for _, _, d_dir in d_list:
                    out.setdefault(f_cls, set()).add(d_dir)
        return out
    return None


def _extract_terrain_dir_bindings(cl: str) -> Dict[str, set]:
    """Pair terrain features ('slope'/'ditch') in a clause with optimal direction set {'left','right'}."""
    assigned: Dict[str, set] = {}
    fb_bindings = _parse_fenbie_terrain_bindings(cl)
    if fb_bindings is not None:
        return fb_bindings

    sub_parts: List[str] = []
    dir_conj_re = re.compile(r"(?:并且|而且|以及|且|并|和|与|及)")
    arrow_segs: List[str] = []
    arrow_matches = list(re.finditer(r"\s*(?:→|->)\s*", cl))
    a_start = 0
    for a_idx, am in enumerate(arrow_matches):
        left = cl[a_start : am.start()]
        next_end = arrow_matches[a_idx + 1].start() if a_idx + 1 < len(arrow_matches) else len(cl)
        imm_right = cl[am.end() : next_end]
        l_has_f = bool(_HAS_FEAT_RE.search(left))
        l_has_d = bool(_extract_dir_tokens(left))
        r_has_f = bool(_HAS_FEAT_RE.search(imm_right))
        r_has_d = bool(_extract_dir_tokens(imm_right))
        is_feat_dir_pair = (l_has_f and not l_has_d and r_has_d and not r_has_f) or (
            l_has_d and not l_has_f and r_has_f and not r_has_d
        )
        if not is_feat_dir_pair:
            if left.strip():
                arrow_segs.append(left.strip())
            a_start = am.end()
    if cl[a_start:].strip():
        arrow_segs.append(cl[a_start:].strip())
    if not arrow_segs:
        arrow_segs = [cl]

    for arrow_seg in arrow_segs:
        arrow_seg = arrow_seg.strip()
        if not arrow_seg:
            continue
        d_matches = list(dir_conj_re.finditer(arrow_seg))
        start = 0
        for idx, dm in enumerate(d_matches):
            left = arrow_seg[start : dm.start()]
            next_end = d_matches[idx + 1].start() if idx + 1 < len(d_matches) else len(arrow_seg)
            imm_right = arrow_seg[dm.end() : next_end]
            l_dirs = {d[2] for d in _extract_dir_tokens(left)}
            r_dirs = {d[2] for d in _extract_dir_tokens(imm_right)}
            if l_dirs and r_dirs and not (r_dirs <= l_dirs and not _HAS_FEAT_RE.search(imm_right)):
                if left.strip():
                    sub_parts.append(left.strip())
                start = dm.end()
        if arrow_seg[start:].strip():
            sub_parts.append(arrow_seg[start:].strip())
    if not sub_parts:
        sub_parts = [cl]

    for seg in sub_parts:
        dirs = _extract_dir_tokens(seg)
        feats = [
            (m.start(), m.end(), "slope" if re.search(r"山坡|草坡|路肩", m.group(0)) else "ditch")
            for m in re.finditer(r"山坡|草坡|路肩|暗渠|水沟|深沟", seg)
        ]
        if not dirs or not feats:
            continue
        uniq_dirs = {d for _, _, d in dirs}
        uniq_feats = {f_cls for _, _, f_cls in feats}
        if len(uniq_dirs) == 1:
            only_d = next(iter(uniq_dirs))
            for f_cls in uniq_feats:
                assigned.setdefault(f_cls, set()).add(only_d)
            continue
        if len(uniq_feats) == 1:
            only_f = next(iter(uniq_feats))
            for _, _, d_dir in dirs:
                assigned.setdefault(only_f, set()).add(d_dir)
            continue

        # Pass 1: tight immediate adjacent (dir, feat) modifiers before DP
        used_f: set = set()
        used_d: set = set()
        fi, di = 0, 0
        seg_len_p1 = len(seg)
        while fi < len(feats) and di < len(dirs):
            f_st, f_en, f_cls = feats[fi]
            d_st, d_en, d_dir = dirs[di]
            if d_en <= f_st:
                if di + 1 < len(dirs) and dirs[di + 1][0] < f_st:
                    di += 1
                    continue
                between = seg[d_en:f_st]
                d_tok = seg[d_st:d_en]
                is_prep_np = d_tok.startswith("在") and bool(
                    _PREP_TERRAIN_NP_RE.match(seg, d_en, min(seg_len_p1, d_en + 16))
                )
                if _TIGHT_ATTR_BETWEEN_RE.fullmatch(between) and (
                    not d_tok.startswith(("在", "位于")) or bool(re.search(r"的\s*$", between)) or is_prep_np
                ):
                    assigned.setdefault(f_cls, set()).add(d_dir)
                    used_f.add(fi)
                    used_d.add(di)
                    fi += 1
                    di += 1
                else:
                    di += 1
            elif f_en <= d_st:
                if fi + 1 < len(feats) and feats[fi + 1][0] < d_st:
                    fi += 1
                    continue
                between = seg[f_en:d_st]
                d_tok = seg[d_st:d_en]
                is_prep_np = d_tok.startswith("在") and bool(
                    _PREP_TERRAIN_NP_RE.match(seg, d_en, min(seg_len_p1, d_en + 16))
                )
                if (
                    re.fullmatch(r"\s*", between)
                    and d_tok.startswith(("在", "位于"))
                    and not re.match(r"^\s*的", seg[d_en:])
                    and not is_prep_np
                ):
                    assigned.setdefault(f_cls, set()).add(d_dir)
                    used_f.add(fi)
                    used_d.add(di)
                    fi += 1
                    di += 1
                else:
                    fi += 1
            else:
                if f_st <= d_st:
                    fi += 1
                else:
                    di += 1

        rem_feats = [feats[idx] for idx in range(len(feats)) if idx not in used_f]
        rem_dirs = [dirs[idx] for idx in range(len(dirs)) if idx not in used_d]
        if not rem_feats or not rem_dirs:
            continue
        uniq_dirs_rem = {d for _, _, d in rem_dirs}
        uniq_feats_rem = {f_cls for _, _, f_cls in rem_feats}
        if len(uniq_dirs_rem) == 1:
            only_d = next(iter(uniq_dirs_rem))
            for f_cls in uniq_feats_rem:
                assigned.setdefault(f_cls, set()).add(only_d)
            continue
        if len(uniq_feats_rem) == 1:
            only_f = next(iter(uniq_feats_rem))
            for _, _, d_dir in rem_dirs:
                assigned.setdefault(only_f, set()).add(d_dir)
            continue

        # Pass 2: O(L + N*M) prefix-sum cost matrix + monotone order-preserving DP
        seg_len = len(seg)
        conj_diff = [0] * (seg_len + 1)
        for cm in re.finditer(r"同时|且|并|而|和|与|及|→|->", seg):
            conj_diff[cm.start() + 1] += 1
        conj_pref = [0] * (seg_len + 1)
        for pos in range(1, seg_len + 1):
            conj_pref[pos] = conj_pref[pos - 1] + conj_diff[pos]

        feat_diff = [0] * (seg_len + 1)
        for rf_st, _, _ in rem_feats:
            feat_diff[rf_st + 1] += 1
        feat_pref = [0] * (seg_len + 1)
        for pos in range(1, seg_len + 1):
            feat_pref[pos] = feat_pref[pos - 1] + feat_diff[pos]

        n_f, n_d = len(rem_feats), len(rem_dirs)
        cost: List[List[int]] = []
        for f_st, f_en, _ in rem_feats:
            row: List[int] = []
            for d_st, d_en, _ in rem_dirs:
                if f_en <= d_st:
                    lo, hi = f_en, d_st
                elif d_en <= f_st:
                    lo, hi = d_en, f_st
                else:
                    lo, hi = 0, 0
                gap = hi - lo
                conj_pen = 200 if (conj_pref[hi] - conj_pref[lo]) > 0 else 0
                cross_pen = 5000 if (feat_pref[hi] - feat_pref[lo]) > 0 else 0
                row.append(gap + conj_pen + cross_pen)
            cost.append(row)

        inf = 10**12
        best_pairs: List[Tuple[int, int]] = []
        if n_f <= n_d:
            dp = [[inf] * (n_d + 1) for _ in range(n_f + 1)]
            take = [[False] * (n_d + 1) for _ in range(n_f + 1)]
            for j in range(n_d + 1):
                dp[0][j] = 0
            for i in range(1, n_f + 1):
                for j in range(i, n_d + 1):
                    skip = dp[i][j - 1]
                    use = dp[i - 1][j - 1] + cost[i - 1][j - 1]
                    if use <= skip:
                        dp[i][j] = use
                        take[i][j] = True
                    else:
                        dp[i][j] = skip
            i, j = n_f, n_d
            while i > 0 and j > 0:
                if take[i][j]:
                    best_pairs.append((i - 1, j - 1))
                    i -= 1
                    j -= 1
                else:
                    j -= 1
        else:
            dp = [[inf] * (n_f + 1) for _ in range(n_d + 1)]
            take = [[False] * (n_f + 1) for _ in range(n_d + 1)]
            for i in range(n_f + 1):
                dp[0][i] = 0
            for j in range(1, n_d + 1):
                for i in range(j, n_f + 1):
                    skip = dp[j][i - 1]
                    use = dp[j - 1][i - 1] + cost[i - 1][j - 1]
                    if use <= skip:
                        dp[j][i] = use
                        take[j][i] = True
                    else:
                        dp[j][i] = skip
            j, i = n_d, n_f
            while j > 0 and i > 0:
                if take[j][i]:
                    best_pairs.append((i - 1, j - 1))
                    j -= 1
                    i -= 1
                else:
                    i -= 1
        for f_idx, d_idx in best_pairs:
            assigned.setdefault(rem_feats[f_idx][2], set()).add(rem_dirs[d_idx][2])
    return assigned


def _split_compound_terrain(cl: str) -> List[str]:
    matches = list(_TERRAIN_CONJ_RE.finditer(cl))
    if not matches:
        return [cl]
    parts: List[str] = []
    start = 0
    for idx, m in enumerate(matches):
        left = cl[start : m.start()]
        next_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(cl)
        imm_right = cl[m.end() : next_end]
        full_right = cl[m.end() :]
        imm_has_feat = bool(_HAS_FEAT_RE.search(imm_right))
        imm_has_dir = bool(_HAS_DIR_RE.search(imm_right))
        left_classes = {k for k, r in (("slope", r"山坡|草坡|路肩"), ("ditch", r"暗渠|水沟|深沟")) if re.search(r, left)}
        imm_classes = {k for k, r in (("slope", r"山坡|草坡|路肩"), ("ditch", r"暗渠|水沟|深沟")) if re.search(r, imm_right)}
        if (
            _HAS_FEAT_RE.search(left)
            and _HAS_DIR_RE.search(left)
            and _HAS_FEAT_RE.search(full_right)
            and _HAS_DIR_RE.search(full_right)
            and ((imm_has_feat and imm_has_dir) or bool(imm_classes - left_classes))
        ):
            if left.strip():
                parts.append(left.strip())
            start = m.end()
    tail = cl[start:].strip()
    if tail:
        parts.append(tail)
    return parts or [cl]
_OWNER_SWITCH_SPLIT_RE = re.compile(
    rf"(?<=.)(?=(?:{_CONJ_OPT}(?:{_REF_TOKEN_START_PAT}|{_COOCCUR_CLAUSE_PAT}|{_SELF_DEICTIC_PAT})))",
    re.I,
)
_DANGLING_STUB_RE = re.compile(r"^(?:对照|对比|相比|不同于|区别于|与|和|跟|并|并且|而且|且|而|但|但是|以及|同时|[:：])+$")


def _is_fenbie_terrain_clause(seg: str) -> bool:
    return _parse_fenbie_terrain_bindings(seg) is not None


def _extract_self_clauses(
    block_text: str,
    self_ids: set,
    strip_decl_prefix: bool = False,
    strip_cooccur_notes: bool = False,
) -> List[str]:
    """Extract clauses belonging to self_ids, filtering parenthetical/clause foreign-ID contrasts."""
    cleaned_lines: List[str] = []
    for raw in block_text.splitlines():
        s = raw.strip()
        if not s:
            continue
        if strip_decl_prefix:
            m = _REF_DECL_PREFIX_RE.match(s)
            if m:
                label_part = m.group(0)[: m.start("token") - m.start()]
                label_parens = [p[0] or p[1] for p in re.findall(r"（([^）]+)）|\(([^)]+)\)", label_part) if (p[0] or p[1]).strip()]
                pos = m.end()
                while pos < len(s):
                    am = _REF_ALIAS_NEXT_RE.match(s[pos:])
                    if not am:
                        break
                    pos += am.end()
                body = re.sub(r"^[\s:：=]+", "", s[pos:]).strip()
                s = "，".join(label_parens + ([body] if body else [])).strip()
                if not s:
                    continue
        cleaned_lines.append(s)

    def _filter_clauses(chunk: str) -> List[str]:
        if strip_cooccur_notes:
            chunk = _COOCCUR_STRIP_RE.sub("", chunk)
        coarse_tokens = re.split(r"([，,|｜]|而(?!且))", chunk)
        p_pairs: List[Tuple[str, str]] = []
        for c_idx in range(0, len(coarse_tokens), 2):
            coarse_seg = coarse_tokens[c_idx].strip()
            coarse_delim = coarse_tokens[c_idx + 1] if c_idx + 1 < len(coarse_tokens) else ""
            if not coarse_seg:
                continue
            if _is_fenbie_terrain_clause(coarse_seg):
                if not _DANGLING_STUB_RE.fullmatch(coarse_seg):
                    p_pairs.append((coarse_seg, coarse_delim))
            else:
                fine_tokens = re.split(r"([、/／])", coarse_seg)
                fine_items: List[Tuple[str, str]] = []
                for f_idx in range(0, len(fine_tokens), 2):
                    sub_seg = fine_tokens[f_idx].strip()
                    sub_delim = fine_tokens[f_idx + 1] if f_idx + 1 < len(fine_tokens) else ""
                    if sub_seg and not _DANGLING_STUB_RE.fullmatch(sub_seg):
                        fine_items.append((sub_seg, sub_delim))
                if fine_items:
                    fine_items[-1] = (fine_items[-1][0], coarse_delim)
                    p_pairs.extend(fine_items)

        inherited_owner: Dict[int, set] = {}
        for idx, (seg, _) in enumerate(p_pairs):
            m_tr = _TRAILING_SUBJECT_ID_RE.search(seg)
            if m_tr and (
                _SHARED_LIST_PRED_RE.search(seg)
                or (not _ROLE_NOUN_PRED_RE.search(seg) and (_HAS_FEAT_RE.search(seg) or _HAS_DIR_RE.search(seg)))
            ):
                tr_ids = _extract_clause_ref_ids(m_tr.group(1))
                if tr_ids:
                    j = idx - 1
                    while j >= 0 and (
                        p_pairs[j][1] == "、"
                        or (_SHARED_LIST_PRED_RE.search(seg) and p_pairs[j][1] in ("/", "／", "|", "｜"))
                    ):
                        prev_seg = p_pairs[j][0]
                        if _extract_clause_ref_ids(prev_seg) or re.search(_SELF_DEICTIC_PAT, prev_seg, re.I):
                            break
                        if not _SHARED_LIST_PRED_RE.search(seg) and _HAS_FEAT_RE.search(prev_seg) and _HAS_DIR_RE.search(prev_seg):
                            break
                        inherited_owner[j] = tr_ids
                        if prev_seg.startswith("以") and "为" in seg:
                            break
                        j -= 1

        out: List[str] = []
        in_foreign = False
        for idx, (p_cl, _) in enumerate(p_pairs):
            if idx in inherited_owner:
                own = inherited_owner[idx]
                if own.isdisjoint(self_ids):
                    in_foreign = True
                    continue
                in_foreign = False
                out.append(p_cl)
                continue
            p_ids = _extract_clause_ref_ids(p_cl)
            m_tr_p = _TRAILING_SUBJECT_ID_RE.search(p_cl)
            if m_tr_p and _BACKUP_ROLE_PRED_RE.search(p_cl):
                role_conjs = list(re.finditer(r"(?:并且|而且|且|并)", p_cl[: m_tr_p.start()]))
                if role_conjs:
                    m_role_c = role_conjs[-1]
                    left_role = p_cl[: m_role_c.start()].strip()
                    after_conj = p_cl[m_role_c.end() : m_tr_p.start()]
                    if (
                        (
                            not (_HAS_FEAT_RE.search(after_conj) and _HAS_DIR_RE.search(after_conj))
                            or bool(re.search(r"拍摄|取景|特写|近景|中景|远景|全景|跟拍|俯拍|仰拍|用于|负责|提供|补充", after_conj))
                        )
                        and _HAS_FEAT_RE.search(left_role)
                        and _HAS_DIR_RE.search(left_role)
                        and not (_extract_clause_ref_ids(left_role) - self_ids)
                    ):
                        out.append(left_role)
                        p_cl = p_cl[m_role_c.end() :].strip()
                        p_ids = _extract_clause_ref_ids(p_cl)
                        m_tr_p = _TRAILING_SUBJECT_ID_RE.search(p_cl)
            prefix_before_tr = p_cl[: m_tr_p.start()] if m_tr_p else p_cl
            has_self_in_p = bool(p_ids & self_ids) or bool(re.search(_SELF_DEICTIC_PAT, prefix_before_tr, re.I))
            has_foreign_in_p = bool(p_ids - self_ids)
            if (
                m_tr_p
                and p_ids
                and p_ids.isdisjoint(self_ids)
                and not has_self_in_p
                and not re.match(r"^(?:对照(?![图片表])|对比(?![图片表])|相比|不同于|区别于|并与)", p_cl)
            ):
                in_foreign = True
                continue
            sub_clauses = _split_compound_terrain(p_cl) if (has_self_in_p and has_foreign_in_p) else [p_cl]
            for sc in sub_clauses:
                sc = sc.strip()
                if not sc or _DANGLING_STUB_RE.fullmatch(sc):
                    continue
                sc_ids = _extract_clause_ref_ids(sc)
                if sc_ids and sc_ids <= self_ids:
                    in_foreign = False
                cur_run: List[str] = []
                saw_sep_since_cur = False

                def _flush_run() -> None:
                    if cur_run:
                        joined = " ".join(cur_run).strip()
                        if joined:
                            out.append(joined)
                        cur_run.clear()

                for sub in _OWNER_SWITCH_SPLIT_RE.split(sc):
                    sub = sub.strip()
                    if not sub or _DANGLING_STUB_RE.fullmatch(sub):
                        if sub:
                            saw_sep_since_cur = True
                        continue
                    if strip_cooccur_notes:
                        sub = _COOCCUR_STRIP_RE.sub("", sub).strip()
                        if not sub or _DANGLING_STUB_RE.fullmatch(sub):
                            _flush_run()
                            saw_sep_since_cur = False
                            continue
                    cl_ids = _extract_clause_ref_ids(sub)
                    if cl_ids:
                        if cl_ids.isdisjoint(self_ids):
                            starts_with_contrast = saw_sep_since_cur or bool(
                                re.match(r"^(?:并|并且|而且|且|而|但|但是|同时|对照|对比|相比|不同于|区别于|与|和|跟)", sub)
                            )
                            cur_joined = " ".join(cur_run)
                            if (
                                starts_with_contrast
                                or re.search(_SELF_DEICTIC_PAT, cur_joined, re.I)
                                or bool(_extract_clause_ref_ids(cur_joined) & self_ids)
                            ):
                                _flush_run()
                            else:
                                cur_run.clear()
                            saw_sep_since_cur = False
                            in_foreign = True
                            continue
                        if cur_run:
                            cur_joined = " ".join(cur_run)
                            cur_complete = bool(re.search(r"山坡|草坡|路肩|暗渠|水沟|深沟", cur_joined)) and bool(re.search(r"左|右", cur_joined))
                            sub_complete = bool(re.search(r"山坡|草坡|路肩|暗渠|水沟|深沟", sub)) and bool(re.search(r"左|右", sub))
                            if cur_complete or sub_complete:
                                _flush_run()
                        in_foreign = False
                    elif in_foreign:
                        if re.search(_SELF_DEICTIC_PAT, sub, re.I):
                            in_foreign = False
                        else:
                            _flush_run()
                            saw_sep_since_cur = False
                            continue
                    cur_run.append(sub)
                    saw_sep_since_cur = False
                _flush_run()
        expanded: List[str] = []
        for item in out:
            expanded.extend(_split_compound_terrain(item))
        return expanded

    def _strip_paren(m_p: re.Match) -> str:
        inner = m_p.group(1)
        p_ids = _extract_clause_ref_ids(inner)
        has_foreign_or_contrast = (
            bool(p_ids - self_ids)
            or (bool(re.search(r"对照|对比|区别|不同", inner)) and not re.search(_SELF_DEICTIC_PAT, inner, re.I))
            or (strip_cooccur_notes and bool(_COOCCUR_STRIP_RE.search(inner)))
        )
        if not has_foreign_or_contrast:
            return m_p.group(0)
        kept = _filter_clauses(inner)
        return f" {'，'.join(kept)} " if kept else ""

    clauses: List[str] = []
    for sent in re.split(r"[。；;\n]+", "\n".join(cleaned_lines)):
        sent = re.sub(r"[（(]([^）)]*)[）)]", _strip_paren, sent).strip()
        if not sent:
            continue
        clauses.extend(_filter_clauses(sent))
    return clauses


def _expected_multishot_count(text: str) -> Tuple[bool, Optional[int]]:
    head = "\n".join(text.strip().splitlines()[:3])
    head_clean = re.sub(r"(?i)\bno\s+(?:hard\s+)?cuts?\b", "", head)
    if re.search(r"一镜到底|单镜头|\b(?:single|one)\s+(?:continuous\s+)?(?:take|shot)\b", head_clean, re.I):
        return False, None
    m_zh = re.search(r"([双两二三四五六]|\d+)\s*(?:个)?镜头", head_clean)
    if m_zh:
        tok = m_zh.group(1)
        cnt = int(tok) if tok.isdigit() else ZH_NUM_MAP.get(tok)
        if cnt is not None and cnt >= 2:
            return True, cnt
        return False, None
    # Plural space-separated 'two shots' / '13 shots' ALWAYS means N shots
    m_en_plural = re.search(r"\b(two|three|four|five|six|\d+)\s+shots\b", head_clean, re.I)
    if m_en_plural:
        tok = m_en_plural.group(1).lower()
        cnt = int(tok) if tok.isdigit() else ZH_NUM_MAP.get(tok)
        if cnt is not None and cnt >= 2:
            return True, cnt
    # Hyphenated 'two-shot' / '2-shot' means 2-person framing unless 'montage' / 'sequence'
    m_en_shots = re.search(r"\b(two|three|four|five|six|\d+)-shot\b", head_clean, re.I)
    if m_en_shots:
        tok = m_en_shots.group(1).lower()
        cnt = int(tok) if tok.isdigit() else ZH_NUM_MAP.get(tok)
        is_two_person_framing = tok in ("two", "2") and not re.search(r"montage|sequence", head_clean, re.I)
        if cnt is not None and cnt >= 2 and not is_two_person_framing:
            return True, cnt
    m_en_cuts = re.search(r"\b(one|two|three|four|five|six|\d+)[- ](?:hard[- ])?cuts?\b", head_clean, re.I)
    if m_en_cuts:
        tok = m_en_cuts.group(1).lower()
        cnt = 1 if tok == "one" else (int(tok) if tok.isdigit() else ZH_NUM_MAP.get(tok))
        if cnt is not None and cnt >= 1:
            return True, cnt + 1
    if re.search(r"(?i)\bmulti-shot\b|硬切叙事|精确硬切", head_clean):
        return True, None
    return False, None


def _shot_setting_family(framing: str) -> str:
    if re.search(r"座舱|车内|驾驶室|前排|后排|cabin|interior", framing, re.I):
        if re.search(r"后排|特写|过肩|反打|侧拍|OTS|close-up|profile", framing, re.I):
            return "interior_varied"
        return "interior_frontal"
    return "other"


def _is_static_cam(framing: str) -> bool:
    if re.search(r"跟拍|横摇|推|拉|摇|移|pan|dolly|track|orbit|tilt", framing, re.I):
        if not re.search(r"固定机位", framing):
            return False
    return bool(re.search(r"固定机位|稳拍|static|locked", framing, re.I)) or not re.search(
        r"跟拍|横摇|推|拉|摇|移|pan|dolly|track|orbit|tilt", framing, re.I
    )


def run_shared_checks(
    text: str,
    prefix: str = "F",
    declared_dur: Optional[float] = None,
    manifest: Optional[Dict[str, Any]] = None,
    mode: str = "standalone",
) -> List[LintFinding]:
    """Run unified deterministic checks shared by Cinema & MAGI-2 linters."""
    findings: List[LintFinding] = []
    stripped = text.strip()
    if not stripped:
        return findings

    if declared_dur is None:
        declared_dur = extract_declared_duration(stripped)

    shots = parse_timeline_shots(stripped)
    shot_lines = [s.raw_line for s in shots]
    if not shot_lines:
        shot_lines = [
            ln.strip()
            for ln in stripped.splitlines()
            if TIMECODED_SHOT_RE.match(ln.strip())
            or re.match(r"^\s*[-*•]?\s*(?:镜头\s*\d+|SHOT\s+[A-Z0-9]+|HARD\s+CUT)\b", ln.strip(), re.I)
        ]

    # 1. Multi-shot parse & declared count check
    visual_text = _strip_sections_by_span(stripped, ("AUDIO", "ACTIVE REFERENCES"))
    named_shot_lines = [
        ln.strip()
        for ln in visual_text.splitlines()
        if re.match(r"^\s*[-*•]?\s*(?:镜头\s*\d+|SHOT\s+[A-Z0-9]+)\b", ln.strip(), re.I)
    ]
    hard_cut_segments: List[str] = []
    if re.search(r"(?im)^\s*(?:[-*•]\s*)?HARD\s+CUT\b", visual_text):
        hc_src = extract_section(stripped, "ACTION TIMING") or _strip_sections_by_span(
            stripped,
            ("AUDIO", "ACTIVE REFERENCES", "FORMAT MODE", "SCENE CONTEXT", "GEO SPATIAL LAYOUT", "LIGHTING", "OPTICS", "CAMERA", "PHYSICS", "CHARACTER ACTING", "POSITIVE CONSTRAINTS"),
        )
        hard_cut_segments = [seg.strip() for seg in re.split(r"(?im)^\s*(?:[-*•]\s*)?HARD\s+CUT\b[^\n]*", hc_src) if seg.strip()]
    is_multi, exp_count = _expected_multishot_count(stripped)
    if is_multi:
        if shots:
            parsed_count = len(shots)
        elif named_shot_lines:
            parsed_count = len(named_shot_lines)
        elif len(hard_cut_segments) >= 2 or re.search(r"(?im)^\s*(?:[-*•]\s*)?HARD\s+CUT\b", visual_text):
            parsed_count = len(hard_cut_segments)
        else:
            parsed_count = 0
        if parsed_count < 2:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "MULTISHOT-PARSE"),
                    message=f"Header declares multi-shot sequence, but timeline parsed only {parsed_count} shot(s).",
                    fix_hint="Format each cut as '- [t0–t1s] | 镜头N | Framing | Action | Hard Cut' or '- 镜头N | ...'.",
                )
            )
        elif exp_count is not None and parsed_count != exp_count:
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code=_code(prefix, "MULTISHOT-PARSE"),
                    message=f"Header declares {exp_count} shots, but timeline parsed {parsed_count} shots.",
                    fix_hint="Align declared shot count with the actual timeline sub-shots.",
                )
            )

    # 2. Timeline contiguity & duration sum
    if shots:
        for s in shots:
            dur = s.end - s.start
            if s.end <= s.start:
                findings.append(
                    LintFinding(
                        severity="ERROR",
                        code=_code(prefix, "CHRONO-GAP-OVERLAP"),
                        message=f"Sub-shot {s.index} has invalid window {s.start}s-{s.end}s (end <= start).",
                        fix_hint="Fix sub-shot timestamps so end > start.",
                    )
                )
            elif dur < 1.2:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code=_code(prefix, "CHRONO-GAP-OVERLAP"),
                        message=f"Sub-shot {s.index} ({s.start:.1f}-{s.end:.1f}s = {dur:.1f}s) is too brief (<1.2s) for stable motion or readable UI.",
                        evidence=s.raw_line[:90],
                        fix_hint="Allocate >=1.5s for UI flash inserts and >=3.0s for physical action beats.",
                    )
                )
        if shots[0].start > 0.15:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "CHRONO-GAP-OVERLAP"),
                    message=f"First sub-shot starts at {shots[0].start:.1f}s instead of 0.0s.",
                    fix_hint="Keep sub-shot timestamps contiguous from 0.0s to total duration.",
                )
            )
        if len(shots) >= 2:
            for idx in range(1, len(shots)):
                prev_end = shots[idx - 1].end
                cur_start = shots[idx].start
                if abs(prev_end - cur_start) > 0.15:
                    findings.append(
                        LintFinding(
                            severity="ERROR",
                            code=_code(prefix, "CHRONO-GAP-OVERLAP"),
                            message=f"Sub-shot gap/overlap between {prev_end:.1f}s and {cur_start:.1f}s (>0.15s).",
                            fix_hint="Keep sub-shot timestamps contiguous from 0.0s to total duration.",
                        )
                    )
        if declared_dur is not None and abs(shots[-1].end - declared_dur) > 0.25:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "CHRONO-GAP-OVERLAP"),
                    message=f"Final sub-shot ends at {shots[-1].end:.1f}s != declared duration {declared_dur:g}s.",
                    fix_hint="Align final sub-shot end time to declared clip duration.",
                )
            )

    # 3. Audio timestamp range & A/V filing
    au_text = extract_section(stripped, "AUDIO")
    if au_text:
        if declared_dur is not None:
            for tm in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:s(?![A-Za-z])|秒)", au_text, re.I):
                tval = float(tm.group(1))
                if tval > declared_dur + 0.5:
                    findings.append(
                        LintFinding(
                            severity="ERROR",
                            code=_code(prefix, "CHRONO-AUDIO-RANGE"),
                            message=f"Audio timestamp {tval}s exceeds declared duration {declared_dur:g}s.",
                            fix_hint="Clamp all audio timestamps within [0, T].",
                        )
                    )
        for raw_clause in re.split(r"[;；|\n]+", au_text):
            for clause in re.split(r"(?:及|与|和|、)\s*(?=\d+(?:\.\d+)?\s*(?:s|秒)?\s*[–—~-])", raw_clause):
                rm = re.match(
                    r"^\s*[-*•]?\s*(?:[\u4e00-\u9fffA-Za-z：:\s]{0,12}?)(?<!\d)(\d+(?:\.\d+)?)\s*(?:s|秒)?\s*[–—~-]\s*(\d+(?:\.\d+)?)\s*(?:s|秒)",
                    clause.strip(),
                    re.I,
                )
                if rm:
                    w_start, w_end = float(rm.group(1)), float(rm.group(2))
                    rest = clause.strip()[rm.end():]
                    for tm in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:s(?![A-Za-z])|秒)", rest, re.I):
                        tval = float(tm.group(1))
                        if tval < w_start - 0.1 or tval > w_end + 0.1:
                            findings.append(
                                LintFinding(
                                    severity="WARNING",
                                    code=_code(prefix, "CHRONO-AV-SYNC" if prefix == "F" else "CHRONO-AUDIO-RANGE"),
                                    message=f"Timestamp {tval}s appears inside audio block {w_start}s-{w_end}s.",
                                    fix_hint="File every SFX/Foley timestamp inside its own owning audio window.",
                                )
                            )

    # 4. Speech-rate coarse-math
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
                        code=_code(prefix, "SPEECH-TOO-FAST"),
                        message=f"Speech window physically impossible: {zh_chars} ZH chars in {dur:.1f}s ({rate:.1f} chars/s > 7.5 max).",
                        evidence=quote[:60],
                        fix_hint="Extend speech window and total clip duration (normal ~3.5-4.8, urgent bursts ~5.5-6.8 chars/s).",
                    )
                )
            elif rate > 5.5:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code=_code(prefix, "SPEECH-TOO-FAST"),
                        message=f"Fast pace ({zh_chars} ZH chars in {dur:.1f}s = {rate:.1f} chars/s) — valid if urgent; otherwise widen window.",
                        evidence=quote[:60],
                        fix_hint="Keep if intentionally urgent, or widen window for unhurried cadence.",
                    )
                )
        elif en_words >= 4:
            rate = en_words / dur
            if rate > 5.0:
                findings.append(
                    LintFinding(
                        severity="ERROR",
                        code=_code(prefix, "SPEECH-TOO-FAST"),
                        message=f"Speech window physically impossible: {en_words} EN words in {dur:.1f}s ({rate:.1f} words/s > 5.0 max).",
                        evidence=quote[:60],
                        fix_hint="Extend shot window (normal ~2.2-2.6, urgent bursts ~3.5-4.2 words/s).",
                    )
                )
            elif rate > 3.8:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code=_code(prefix, "SPEECH-TOO-FAST"),
                        message=f"Fast pace ({en_words} EN words in {dur:.1f}s = {rate:.1f} words/s) — valid if urgent; otherwise widen.",
                        evidence=quote[:60],
                        fix_hint="Keep if intentionally urgent, or widen window for natural breath.",
                    )
                )

    # 5. One-Cut-One-Scale check (MIXED-SHOT-SCALE)
    _cut_boundary_re = re.compile(r"(?:(?:无|不|没|非|no\s+|without\s+|zero\s+)?(?:硬切|hard\s*cuts?))", re.I)

    def _first_mixed_scale_hit(chunk: str) -> Optional[str]:
        normalized = _cut_boundary_re.sub(
            lambda m: m.group(0) if re.match(r"(?i)^(?:无|不|没|非|no\s|without\s|zero\s)", m.group(0)) else " | ",
            chunk,
        )
        for pat in MIXED_SHOT_SCALE_PATTERNS:
            m_mix = pat.search(normalized)
            if m_mix:
                return m_mix.group(0)
        return None

    scale_lines = [s.raw_line for s in shots] if shots else shot_lines
    found_mixed_scale = False
    for idx_sl, sl_raw in enumerate(scale_lines, start=1):
        hit_m = _first_mixed_scale_hit(sl_raw)
        if hit_m:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "MIXED-SHOT-SCALE"),
                    message=f"Sub-shot {idx_sl} mixes incompatible shot scales/UI macro inside one cut ('{hit_m}'); model skips UI or chops framing.",
                    evidence=sl_raw[:110],
                    fix_hint="Split into a dedicated 1.5-3.0s UI/macro hard-cut insert and a separate medium/portrait cut.",
                )
            )
            found_mixed_scale = True
    if not found_mixed_scale:
        hit_m = _first_mixed_scale_hit(visual_text)
        if hit_m:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "MIXED-SHOT-SCALE"),
                    message=f"Visual shot/camera direction mixes incompatible shot scales/UI macro inside one cut ('{hit_m}'); model skips UI or chops framing.",
                    evidence=hit_m[:110],
                    fix_hint="Split into a dedicated 1.5-3.0s UI/macro hard-cut insert and a separate medium/portrait cut.",
                )
            )

    # 6. Duplicate static frontal cuts check (DUPLICATE-STATIC-CUT)
    if len(shots) >= 2:
        for idx in range(1, len(shots)):
            prev_s, cur_s = shots[idx - 1], shots[idx]
            fam_prev = _shot_setting_family(prev_s.framing_seg)
            fam_cur = _shot_setting_family(cur_s.framing_seg)
            if (
                fam_prev == "interior_frontal"
                and fam_cur == "interior_frontal"
                and prev_s.fov_deg == cur_s.fov_deg
                and _is_static_cam(prev_s.framing_seg)
                and _is_static_cam(cur_s.framing_seg)
            ):
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code=_code(prefix, "DUPLICATE-STATIC-CUT"),
                        message=f"Consecutive cuts {prev_s.index} and {cur_s.index} share identical static frontal interior framing; video model often merges them into 0 cuts.",
                        evidence=f"{prev_s.framing_seg[:45]} -> {cur_s.framing_seg[:45]}",
                        fix_hint="Vary angle/scale across cuts (e.g., OTS, side profile, rear-row cutaway) so the hard cut visibly registers.",
                    )
                )

    # 7. Per-shot action overload (using FIXED action_seg!)
    for s in shots:
        dur = s.end - s.start
        b_clean = re.sub(r"\s*LENS CHECK\b[^\n]*$", "", s.action_seg)
        sentences = [x for x in re.split(r"[.!?。！？]+(?:\s|$)", b_clean) if x.strip()]
        if len(sentences) > 4:
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code=_code(prefix, "ACTION-OVERLOAD"),
                    message=f"Sub-shot {s.index} has {len(sentences)} sentences (>4 max); risk of temporal smearing.",
                    evidence=b_clean[:100],
                    fix_hint="Trim to <=3 crisp sentences per beat or split into another cut.",
                )
            )
        if 0 < dur <= 5.0:
            zh_chars = len(re.findall(r"[\u4e00-\u9fff]", s.action_seg))
            clauses = [c for c in re.split(r"[，,；;]|(?<!\d)[.。](?!\d)", s.action_seg) if len(c.strip()) > 3]
            if len(clauses) >= 7 or zh_chars > 260:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code=_code(prefix, "ACTION-OVERLOAD"),
                        message=f"Short shot ({dur:.1f}s) packs {len(clauses)} clauses / {zh_chars} ZH chars; risk of rushed checklist motion.",
                        evidence=s.raw_line[:110],
                        fix_hint="Limit <=5s shots to 1 primary continuous physical beat (or give >=5.5s).",
                    )
                )

    # 8. Reference scope (per-line location & char/veh exclusions) & Multi-Prop Overload
    active_refs = extract_section(stripped, "ACTIVE REFERENCES")
    if active_refs:
        for rl in _group_active_ref_entries(active_refs):
            ref_kind, _ = _parse_ref_declaration(rl)
            if ref_kind == "audio":
                continue
            is_keyframe = bool(re.search(r"首帧|起势帧|start\s+frame|keyframe|锚点|@kf_", rl, re.I))
            is_loc = bool(
                re.search(r"@loc_|location\s+reference|场景(?:参考|底图|底板)|(?:外景|前院|泥路|盘山路|街道|房间|庭院|院落).*底板", rl, re.I)
            ) and not is_keyframe
            if is_loc:
                if not re.search(
                    r"(?i)do\s+not\s+use\s+as\s+(?:a\s+)?start(?:ing)?\s+frame|exclude.*(?:framing|angle)|禁止作为首帧|不作为首帧|不作首帧|排除[^\n]{0,30}(?:构图|机位)",
                    rl,
                ):
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code="F-REF-SCOPE",
                            message="Location reference lacks explicit anti-start-frame / exclude framing clause.",
                            evidence=rl[:100],
                            fix_hint="Add '不作为首帧且排除构图机位' or 'DO NOT use as starting frame, exclude framing/angle'.",
                        )
                    )
            elif re.search(r"@(?:char|veh)_|形象|角色|外观|三视角|三视图|三联(?:图|表|拼)|拼图|棚拍", rl, re.I):
                if not re.search(r"(?i)排除|仅继承|exclude|inherit", rl):
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code="F-REF-SCOPE",
                            message="Character/vehicle sheet or collage lacks '排除/仅继承/exclude' scope bounds (studio/ground/collage bleed risk).",
                            evidence=rl[:100],
                            fix_hint="Add concise scope bounds on sheet/collage refs (e.g., '排除棚拍灰底' / '排除棚拍地面').",
                        )
                    )

            # Multi-prop overload on dedicated prop/scale anchor lines
            if re.search(r"实物比例锚点|道具参考|prop\s+sheet|@prop_", rl, re.I):
                matched_classes = sum(1 for pat in HANDHELD_PROP_CLASSES if re.search(pat, rl, re.I))
                if matched_classes >= 2:
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code=_code(prefix, "MULTIPROP-OVERLOAD"),
                            message=f"Single prop reference packs {matched_classes} distinct handheld items on one ID; risks size/role confusion.",
                            evidence=rl[:100],
                            fix_hint="Split into one prop per reference image (1-Prop-1-Asset) for clean scale and hand-lock.",
                        )
                    )

    # 9. Domain-agnostic spatial hard rules (side conflict, cabin mirror, vague portal, plate conflict)
    for sline in shot_lines:
        if (re.search(r"(?:左(?:前|后)?(?:车)?门外|车外左侧)", sline) and re.search(r"(?:跨入|坐入|进入|上到)右(?:前|后)?座", sline)) or (
            re.search(r"(?:右(?:前|后)?(?:车)?门外|车外右侧)", sline) and re.search(r"(?:跨入|坐入|进入|上到)左(?:前|后)?座", sline)
        ):
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "SPATIAL-SIDE-CONFLICT"),
                    message="Exterior door/camera side contradicts boarding seat side within the same shot.",
                    evidence=sline[:110],
                    fix_hint="Align exterior door/camera side with the character's actual boarding seat side.",
                )
            )
        m_hand_door = re.search(
            r"(?:左|右)手(?:前排|后排|主驾|副驾|侧)?车门|\b(?:left|right)[- ]hand\s+(?:front|rear|car)?\s*door\b",
            sline,
            re.I,
        )
        if m_hand_door:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "SPATIAL-SIDE-CONFLICT"),
                    message="Handedness ('左手/右手') conflated with vehicle door side.",
                    evidence=m_hand_door.group(0),
                    fix_hint="Replace with intrinsic vehicle side + screen side (e.g., 车辆右后门).",
                )
            )
        # Cabin LHD backward-looking mirror check (works on natural prose OR -Z)
        if re.search(
            r"(?:前风挡|车头|中控|由前向后)[^\n，。；|]{0,14}(?:回拍|向内|向后)|(?:front\s+windshield|hood)\s+looking\s+back|-Z[^\n，。；|]{0,12}(?:座舱|车内|回拍)",
            sline,
            re.I,
        ):
            if re.search(r"画面左(?:侧|前)?[^\n，。；|]{0,10}(?:主驾|方向盘)|画面右(?:侧|后)?[^\n，。；|]{0,8}右后", sline):
                findings.append(
                    LintFinding(
                        severity="ERROR",
                        code=_code(prefix, "SPATIAL-CABIN-MIRROR"),
                        message="Backward-looking LHD cabin shot places driver/wheel on screen-LEFT or rear-right seat on screen-RIGHT.",
                        evidence=sline[:110],
                        fix_hint="In backward-looking LHD cabin shots, place driver & steering wheel on screen-RIGHT and rear-right seat on screen-LEFT.",
                    )
                )
        for cl in re.split(r"[，,。；;|]+", sline):
            if re.search(r"(?:探出|伸出|趴在)车窗|\blean(?:s|ing)?\s+out\s+(?:of\s+)?(?:the\s+)?window\b", cl, re.I):
                if not re.search(r"(?i)左前|右前|左后|右后|左侧|右侧|主驾|副驾|driver|passenger|left|right", cl):
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code=_code(prefix, "SPATIAL-PORTAL-VAGUE"),
                            message="Vehicle window lean-out action lacks explicit physical window side.",
                            evidence=cl.strip()[:90],
                            fix_hint="Pin exact physical window side & facing direction.",
                        )
                    )
            m_door = re.search(r"(?:拉开|推开|关上|甩关)(?:了)?车门", cl)
            if m_door and not re.search(r"左前|右前|左后|右后|左侧|右侧|主驾|副驾|尾门|驾驶", cl[:m_door.start()]):
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code=_code(prefix, "SPATIAL-PORTAL-VAGUE"),
                        message="Bare '车门' action lacks explicit physical door side.",
                        evidence=cl.strip()[:90],
                        fix_hint="Specify exact door side (e.g., 左前主驾门 / 左铰链尾门).",
                    )
                )

    # Landmark L/R inversion check (only allow flip if explicit camera-flip cue exists)
    geo_ref_text = "\n".join(
        re.findall(r"(?im)^(?:参考素材|空间方位[^\n]*|GEO[^\n]*|ACTIVE\s+REFERENCES[^\n]*)\s*[:：]?[^\n]*(?:\n(?![A-Z\u4e00-\u9fff]{2,10}\s*[:：]).*)*", stripped)
    )
    declared_sides: Dict[str, str] = {}
    for m_lm in re.finditer(
        r"(左|右)侧(?:紧贴|为|是|见|有)?[^\n，。；、（）()]{0,4}(泥草坡|草坡|山坡|暗渠|矮墙|石墙|民宿|悬崖|护栏|河岸|大门)",
        geo_ref_text,
    ):
        declared_sides[m_lm.group(2)] = m_lm.group(1)
    for lm_name, dec_side in declared_sides.items():
        opp_side = "右" if dec_side == "左" else "左"
        for sline in shot_lines:
            for cl in re.split(r"[，,。；;|]+", sline):
                if re.search(rf"(?:向{opp_side}[^\n]{{0,8}}贴坡|{opp_side}侧[^\n]{{0,4}}{lm_name})", cl) and not re.search(
                    r"迎面|反打|反向|180[°度]翻转|reverse\s+angle|oncoming", cl, re.I
                ):
                    findings.append(
                        LintFinding(
                            severity="ERROR",
                            code=_code(prefix, "SPATIAL-SIDE-CONFLICT"),
                            message=f"Landmark '{lm_name}' declared on {dec_side}侧 in GEO/Refs but acted on {opp_side}侧 in shot without camera-flip cue.",
                            evidence=cl.strip()[:90],
                            fix_hint="Verify plate ground truth and keep landmark side consistent.",
                        )
                    )

    if active_refs:
        ref_lines = _group_active_ref_entries(active_refs)
        has_pos_slope = any(
            re.search(r"物理右侧[^\n]{0,16}(?:坡|山|墙|建筑)", rl) and not re.search(r"反向|迎面|在左", rl)
            for rl in ref_lines
        )
        has_neg_plate = any(re.search(r"迎面[^\n]{0,16}(?:锚点|底板|构图)|山在左|坡在左", rl) for rl in ref_lines)
        if has_pos_slope and has_neg_plate:
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code=_code(prefix, "SPATIAL-PLATE-CONFLICT"),
                    message="Reference list mixes opposite-facing exterior plates.",
                    fix_hint="Purge the opposite-facing plate and bind only matching-orientation plates.",
                )
            )

    # 9b. Restored Rear-Row Occlusion & Trajectory Vector Checks (natural prose, zero jargon required)
    for sline in shot_lines:
        if re.search(r"后排[^\n，。；|]{0,10}(?:特写|近景)", sline) and re.search(
            r"车|座舱|驾驶|前排|后排座|座椅|头枕|尾门|副驾|cabin|seatback|headrest|rear\s+row", sline, re.I
        ):
            if not re.search(r"(?i)前排(?:椅背|座椅|头枕)|前景[^\n，。；|]{0,12}虚化|后挡(?:风)?玻璃|尾门|D柱|C柱|front\s+(?:headrest|seatback)|rear\s+glass", sline):
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code=_code(prefix, "SPATIAL-ROW-COLLAPSE"),
                        message="Rear-row close-up lacks foreground front-seatback occlusion or rear glass boundary.",
                        evidence=sline[:100],
                        fix_hint="Describe blurred front headrest/seatback in foreground and rear glass directly behind.",
                    )
                )
        for cl in re.split(r"[，,。；;|]+", sline):
            m_act = re.search(r"(颠落|飞落|砸向|砸在|强超|超车|加速超越)", cl)
            if m_act:
                ctx = sline[max(0, sline.find(cl) - 25):sline.find(cl) + len(cl)]
                if not re.search(r"画面左|画面右|左上|右上|左下|右下|向画面|从画面|向左|向右|由左|由右|由后|向前|抛物线|斜坡|自[东南西北]向[东南西北]|由[东南西北]向[东南西北]", ctx):
                    findings.append(
                        LintFinding(
                            severity="WARNING",
                            code=_code(prefix, "DIR-VECTOR-MISSING"),
                            message=f"Motion/projectile action '{m_act.group(1)}' lacks explicit screen/trajectory direction vector.",
                            evidence=cl.strip()[:90],
                            fix_hint="State Initial -> Trajectory -> Final direction vector in plain screen terms.",
                        )
                    )

    # 10. Anti-jargon & anti-boilerplate noise (Two-Layer Separation)
    jargon_hits = COORD_JARGON_RE.findall(stripped)
    if jargon_hits:
        findings.append(
            LintFinding(
                severity="WARNING",
                code=_code(prefix, "COORD-JARGON-LEAK"),
                message=f"Engineering coordinate jargon ({', '.join(sorted(set(jargon_hits)))}) leaked into generation prompt prose.",
                fix_hint="Keep +Z/-Z and Z1/Z2/Z3 inside X-Sheet & Asset Manifest; write plain visual direction in the final prompt.",
            )
        )

    cliche_hits = sum(1 for p in BOILERPLATE_CLICHES if re.search(p, stripped))
    tl_sec = extract_section(stripped, "ACTION TIMING") or stripped
    juzhong_parens = len(re.findall(r"（句中[^）]{2,}）|\(句中[^)]{2,}\)", tl_sec))
    x_pct_count = len(re.findall(r"(?<![A-Za-z])x\s*\d{1,2}%", stripped))
    if cliche_hits >= 5 or juzhong_parens >= 2 or x_pct_count > 6:
        findings.append(
            LintFinding(
                severity="WARNING",
                code=_code(prefix, "BOILERPLATE-NOISE"),
                message=f"Ritual boilerplate / parenthetical stuffing (cliches={cliche_hits}, mid-line_parens={juzhong_parens}, x%={x_pct_count}) dilutes real visual direction.",
                fix_hint="Remove pasted checklist clichés and mid-sentence parentheticals; write clean visual choreography.",
            )
        )

    # 11. Shared anti-degradation guards (flat wash, mugging, billboard, overdone eyes, neg overload, patch bloat)
    m_flat = FLAT_LIGHT_WASH_RE.search(stripped)
    if m_flat:
        findings.append(
            LintFinding(
                severity="WARNING",
                code=_code(prefix, "FLAT-LIGHT-WASH"),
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
                code=_code(prefix, "EXAGGERATED-MUGGING"),
                message="Superlative smile/eye-acting phrase risks theatrical AI mugging.",
                evidence=m_mug.group(0),
                fix_hint="Replace with restrained micro-cues (pressed lips, slight asymmetric corner lift).",
            )
        )
    for m_bb in BILLBOARD_PROP_RE.finditer(stripped):
        findings.append(
            LintFinding(
                severity="WARNING",
                code=_code(prefix, "BILLBOARD-PROP"),
                message="Billboard/shove-at-camera prop directive detected; breaks subtle visual storytelling.",
                evidence=m_bb.group(0),
                fix_hint="Film authentic UI/document at a natural 30-degree chest-height reading angle.",
            )
        )
    catchlight_hits = EXPLICIT_CATCHLIGHT_TOKEN_RE.findall(stripped)
    m_over_eye = OVERBLOWN_CATCHLIGHT_RE.search(stripped)
    if len(catchlight_hits) >= 2 or m_over_eye:
        ev = m_over_eye.group(0) if m_over_eye else f"{len(catchlight_hits)}x: {', '.join(catchlight_hits[:4])}"
        findings.append(
            LintFinding(
                severity="WARNING",
                code=_code(prefix, "EYE-CATCHLIGHT-OVERDONE"),
                message="Over-specified or repeated eye catchlight cue risks glowing sci-fi/android eyes.",
                evidence=ev,
                fix_hint="State subtle off-center reflection ONCE globally or omit in overcast/backlit scenes.",
            )
        )

    cleaned_for_neg = ALLOWED_STANDARD_NEG_RE.sub("", stripped)
    neg_matches = DEFENSIVE_NEG_RE.findall(cleaned_for_neg)
    if len(neg_matches) >= 18:
        findings.append(
            LintFinding(
                severity="ERROR",
                code=_code(prefix, "NEGATIVE-OVERLOAD"),
                message=f"Severe defensive negative bloat ({len(neg_matches)} prohibitive tokens) triggers pink-elephant artifacts.",
                evidence=", ".join(neg_matches[:8]),
                fix_hint="Replace '严禁/绝不/never' checklists with concise positive choreography.",
            )
        )
    elif len(neg_matches) >= 10:
        findings.append(
            LintFinding(
                severity="WARNING",
                code=_code(prefix, "NEGATIVE-OVERLOAD"),
                message=f"High defensive negative density ({len(neg_matches)} prohibitive tokens); prefer positive state descriptions.",
                evidence=", ".join(neg_matches[:6]),
                fix_hint="Trim defensive prohibitions and use clean positive visual anchors.",
            )
        )

    zh_total = len(re.findall(r"[\u4e00-\u9fff]", stripped))
    shot_cnt = len(shots) or len(shot_lines)
    is_complex_long = shot_cnt >= 4 or (declared_dur is not None and declared_dur > 18)
    char_cap = 7200 if is_complex_long else 6200
    zh_cap = 3000 if is_complex_long else 2200
    if len(stripped) > char_cap or zh_total > zh_cap:
        findings.append(
            LintFinding(
                severity="WARNING",
                code=_code(prefix, "PATCH-BLOAT"),
                message=f"Prompt size ({len(stripped)} chars / {zh_total} ZH) exceeds advisory threshold ({char_cap}/{zh_cap}) and indicates patch-accumulation bloat.",
                fix_hint="Refactor cleanly deleting obsolete clichés/boilerplate (never delete physical hand-transfer pivots).",
            )
        )

    # 11a. Micro-timecode spam check (advisory WARNING for dense in-shot micro-timestamps)
    tc_src = extract_section(stripped, "ACTION TIMING") or visual_text
    tc_cleaned = re.sub(r"(?m)^\s*[-*•]?\s*(?:(?:Shot|镜头)\s*\d+\s*[:：]\s*)?\[?\s*\d+(?:\.\d+)?\s*(?:s|秒)?\s*[–—~-]\s*\d+(?:\.\d+)?\s*(?:s|秒)?\]?", "", tc_src)
    tc_cleaned = re.sub(r"(?:持续|滞后|停顿|约|长达|保持|留出|hold(?:\s+for)?)\s*\d+(?:\.\d+)?\s*(?:s(?![A-Za-z])|秒)", "", tc_cleaned, flags=re.I)
    inline_tc_hits = re.findall(r"\d+(?:\.\d+)?\s*(?:[–—~-]\s*\d+(?:\.\d+)?)?\s*(?:s(?![A-Za-z])|秒)", tc_cleaned, re.I)
    if (declared_dur is None or declared_dur <= 30) and len(inline_tc_hits) >= 16:
        findings.append(
            LintFinding(
                severity="WARNING",
                code=_code(prefix, "MICRO-TIMECODE-SPAM"),
                message=f"Dense inline micro-timestamps ({len(inline_tc_hits)} tokens in <=30s clip) can fragment acting cadence.",
                fix_hint="Keep exact second budgets in Stage 3.5 X-Sheet; use no_tc shot-order + physical causality in prompt prose, reserving inline timestamps for hard audio/lip-sync cues.",
            )
        )

    # 11b. Optional INFO hints for subject-environment integration & restrained eye catchlight (non-blocking)
    uniq_img_refs = {m[0] or m[1] for m in IMAGE_REF_RE.findall(stripped)}
    has_multi_or_char_ref = bool(re.search(r"(?i)(?:@char_|@loc_|\{\{Node\s+i-)", stripped)) or len(uniq_img_refs) >= 2
    if has_multi_or_char_ref and not re.search(
        r"(?i)(?:light\s+wrap|contact\s+shadow|bounce|rim\s+light|silhouette\s+rim|轮廓光|勾边|接触阴影|环境反光|光影融合|阴影侧|阴面|冷暖反差)",
        stripped,
    ):
        findings.append(
            LintFinding(
                severity="INFO",
                code="W-INTEGRATION-CUE" if prefix == "F" else "M2-BLENDING-HINT",
                message="Subject/location refs used without explicit lighting integration cues (rim light, shadow floor, or side contrast).",
                fix_hint="Describe natural directional light and ground shadows (avoid boilerplate).",
            )
        )
    if re.search(r"(?i)(?:close-up|medium(?:-close)?|face|eyes|smirk|smile|近景|特写|表情|笑容)", stripped) and not re.search(
        r"(?i)(?:catch-?lights?|corneal(?:\s+(?:catchlights?|reflections?))?|living\s+eyes|眼神光|眸光|眼底反光|角膜[^\n，。；]{0,8}反光|眼眸[^\n，。；]{0,16}反光)",
        stripped,
    ):
        findings.append(
            LintFinding(
                severity="INFO",
                code="W-EYE-CATCHLIGHT-HINT" if prefix == "F" else "M2-EYE-CATCHLIGHT-HINT",
                message="Close/medium character acting detected without a restrained global eye reflection cue.",
                fix_hint="Add ONE subtle off-center corneal reflection cue in global lighting if light conditions warrant.",
            )
        )

    # 12. Optional pixel-verified Asset-Manifest checks
    if manifest is not None:
        findings.extend(lint_with_manifest(stripped, manifest, prefix=prefix))

    return findings


def _extract_first_shot_block(text: str) -> str:
    """Return full text of Shot 1 (header + timecode + framing + action) stopping at Shot 2 or standalone HARD CUT."""
    tl_text = extract_section(text, "ACTION TIMING") or _strip_sections_by_span(
        text,
        ("AUDIO", "ACTIVE REFERENCES", "FORMAT MODE", "SCENE CONTEXT", "GEO SPATIAL LAYOUT", "LIGHTING", "OPTICS", "CAMERA", "PHYSICS", "CHARACTER ACTING", "POSITIVE CONSTRAINTS"),
    )
    named_shot_re = re.compile(r"^(?:[-*•]\s*)?(?:Shot\s+\d+\b|镜头\s*\d+\b)", re.I)
    hard_cut_re = re.compile(r"^(?:[-*•]\s*)?HARD CUT\b", re.I)
    pre_cut: List[str] = []
    collected: List[str] = []
    started = False
    seen_shot1_tc = False
    for raw in tl_text.splitlines():
        s = raw.strip()
        if hard_cut_re.match(s):
            if started:
                break
            return "\n".join(pre_cut).strip() or "__EMPTY_SHOT1__"
        is_named = bool(named_shot_re.match(s))
        is_tc = bool(_STRICT_TIMECODE_LINE_RE.match(s))
        if is_named or is_tc:
            if not started:
                started = True
                if is_tc:
                    seen_shot1_tc = True
                collected.append(raw)
            elif is_tc and not is_named and not seen_shot1_tc:
                # Merge the first timecode line belonging to a named 'Shot 1: ...' header (even across blank lines/framing text)
                seen_shot1_tc = True
                collected.append(raw)
            else:
                break
        elif started:
            collected.append(raw)
        elif s:
            pre_cut.append(raw)
    return "\n".join(collected).strip() if collected else tl_text


def lint_with_manifest(
    text: str,
    manifest: Dict[str, Any],
    prefix: str = "F",
) -> List[LintFinding]:
    """Cross-verify prompt references & spatial claims against pixel-signed Asset Manifest."""
    findings: List[LintFinding] = []
    ref_ids = extract_all_ref_ids(text)
    if not ref_ids:
        return findings

    active_refs = extract_section(text, "ACTIVE REFERENCES") or ""
    ref_line_map, alias_map = _build_ref_alias_tables(active_refs)

    ext_dirs: List[Tuple[str, str]] = []
    for rid in ref_ids:
        entry = _lookup_manifest_entry(manifest, rid)
        if entry is None and any(_lookup_manifest_entry(manifest, a) is not None for a in alias_map.get(rid, ())):
            continue
        if not isinstance(entry, dict) or entry.get("verified_px") is not True:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "ASSET-UNVERIFIED"),
                    message=f"Reference '{rid}' is missing from Asset Manifest or lacks verified_px=true sign-off.",
                    evidence=rid,
                    fix_hint="Inspect full-res image via read_file and record falsifiable pixel fields in asset-manifest.json.",
                )
            )
            continue

        # Defect flags
        if entry.get("head_intact") is False:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "ASSET-DEFECTIVE"),
                    message=f"Asset '{rid}' failed Stage 2.5 pixel QA (head_intact=false — cropped/decapitated face).",
                    evidence=rid,
                    fix_hint="Regenerate or PIL-repair the character sheet so head/eyes are intact where required.",
                )
            )
        if entry.get("cab_geom_valid") is False:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "ASSET-DEFECTIVE"),
                    message=f"Asset '{rid}' failed Stage 2.5 pixel QA (cab_geom_valid=false — broken interior 3D geometry).",
                    evidence=rid,
                    fix_hint="Regenerate the interior cab plate with aligned windshield, dash, and steering column.",
                )
            )
        if entry.get("tilt_low_side") == "level_0deg" and re.search(r"倾斜|左倾|右倾|tilted|canted", text, re.I):
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "ASSET-DEFECTIVE"),
                    message=f"Asset '{rid}' is 0° level (tilt_low_side='level_0deg') despite prompt requiring a tilted cabin.",
                    evidence=rid,
                    fix_hint="Regenerate tilted keyframe with ~20° canted exterior horizon vs roof beam.",
                )
            )

        # Single-prop check
        if entry.get("single_prop") is False:
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code=_code(prefix, "MULTIPROP-OVERLOAD"),
                    message=f"Manifest marks prop asset '{rid}' as single_prop=false (multi-prop collage).",
                    evidence=rid,
                    fix_hint="Split into 1-Prop-1-Asset references.",
                )
            )

        # Background / collage exclude check
        bg_type = entry.get("bg_type", "")
        panels = entry.get("collage_panels", 1)
        if bg_type in ("studio_grey", "studio_white", "mismatch_scene") or (isinstance(panels, int) and panels > 1):
            rline = ref_line_map.get(rid, "")
            if not re.search(r"(?i)排除|仅继承|exclude|inherit", rline):
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code=_code(prefix, "ASSET-BG-LEAK"),
                        message=f"Asset '{rid}' (bg={bg_type}, panels={panels}) lacks '排除/仅继承/exclude' scope on its reference line.",
                        evidence=rline[:100] or rid,
                        fix_hint="Add explicit exclude bounds (e.g., '仅继承车身外观，排除晴天院景与拼图排版').",
                    )
                )

        # Terrain & landmark L/R ground truth vs prompt text (filter GEO sentences by camera_dir before clause splitting)
        t_right = str(entry.get("terrain_right", "")).lower()
        t_left = str(entry.get("terrain_left", "")).lower()
        rline = ref_line_map.get(rid, "")
        self_ids = {rid} | alias_map.get(rid, set())
        cdir = entry.get("camera_dir")
        geo_raw = extract_section(text, "GEO SPATIAL LAYOUT")
        geo_filtered_lines: List[str] = []
        for g_sent in re.split(r"(?<=[。；;\n])", geo_raw):
            gs = g_sent.strip()
            if not gs:
                continue
            has_pos_cue = bool(re.search(r"主视|向北|南向北", gs))
            has_neg_cue = bool(re.search(r"回望|北向南|迎面|反打|反向|reverse\s+angle|oncoming", gs, re.I))
            if cdir == "+Z" and has_neg_cue and not has_pos_cue:
                continue
            if cdir == "-Z" and has_pos_cue and not has_neg_cue:
                continue
            geo_filtered_lines.append(gs)
        clauses = _extract_self_clauses(rline, self_ids, strip_decl_prefix=True) + _extract_self_clauses(
            "\n".join(geo_filtered_lines), self_ids, strip_decl_prefix=False
        )
        body_no_geo = _strip_sections_by_span(text, ("AUDIO", "ACTIVE REFERENCES", "GEO SPATIAL LAYOUT"))
        for b_ln in body_no_geo.splitlines():
            b_s = b_ln.strip()
            if not b_s:
                continue
            if (_extract_clause_ref_ids(b_s) & self_ids) and not (
                entry.get("camera_dir") == "+Z" and re.search(r"迎面|反打|反向|reverse\s+angle|oncoming", b_s, re.I)
            ):
                clauses.extend(_extract_self_clauses(b_s, self_ids, strip_decl_prefix=False))
        clause_bindings = [_extract_terrain_dir_bindings(cl) for cl in clauses]
        for feat_key in ("slope", "ditch"):
            for bindings in clause_bindings:
                bound_dirs = bindings.get(feat_key, set())
                if not bound_dirs:
                    continue
                if feat_key in t_right and feat_key not in t_left and "left" in bound_dirs:
                    findings.append(
                        LintFinding(
                            severity="ERROR",
                            code=_code(prefix, "ASSET-ORIENTATION-MISMATCH"),
                            message=f"Asset '{rid}' pixel truth has {feat_key} on RIGHT, but prompt places it on LEFT.",
                            evidence=rid,
                            fix_hint="Fix prompt text to match the plate's actual pixels or bind the opposite-facing plate.",
                        )
                    )
                    break
                if feat_key in t_left and feat_key not in t_right and "right" in bound_dirs:
                    findings.append(
                        LintFinding(
                            severity="ERROR",
                            code=_code(prefix, "ASSET-ORIENTATION-MISMATCH"),
                            message=f"Asset '{rid}' pixel truth has {feat_key} on LEFT, but prompt places it on RIGHT.",
                            evidence=rid,
                            fix_hint="Fix prompt text to match the plate's actual pixels or bind the opposite-facing plate.",
                        )
                    )
                    break

        # Camera direction (+Z vs -Z) consistency across exterior plates & shots
        cdir = entry.get("camera_dir")
        role = entry.get("role", "")
        if cdir in ("+Z", "-Z") and role in ("location_plate", "vehicle_state"):
            ext_dirs.append((rid, cdir, role))
            if cdir == "-Z" and re.search(r"车尾后方|顺向|rear-follow|\+Z\s*(?:远景|跟拍|后随)", text, re.I):
                findings.append(
                    LintFinding(
                        severity="ERROR",
                        code=_code(prefix, "ASSET-ORIENTATION-MISMATCH"),
                        message=f"Oncoming (-Z) asset '{rid}' bound into a forward/rear-follow (+Z) shot; causes vehicle spin/reversal.",
                        evidence=rid,
                        fix_hint="Generate and bind a matching +Z rear-follow plate instead of reusing a -Z oncoming asset.",
                    )
                )

        # Generic cross-genre landmark_left / landmark_right check (beyond slope/ditch)
        for lm_side, opp_re in (
            ("landmark_left", r"画右|画面右|右侧|frame-RIGHT"),
            ("landmark_right", r"画左|画面左|左侧|frame-LEFT"),
        ):
            lm_val = entry.get(lm_side)
            if lm_val:
                lm_items = [lm_val] if isinstance(lm_val, str) else [str(x) for x in lm_val if x]
                same_re = r"画左|画面左|左侧|frame-LEFT" if lm_side == "landmark_left" else r"画右|画面右|右侧|frame-RIGHT"
                for lm_name in lm_items:
                    for cl in clauses:
                        if (
                            lm_name in cl
                            and re.search(opp_re, cl, re.I)
                            and not re.search(same_re, cl, re.I)
                            and not (cdir != "-Z" and re.search(r"迎面|反打|反向|回望|reverse\s+angle|oncoming", cl, re.I))
                        ):
                            exp_lbl = "LEFT" if lm_side == "landmark_left" else "RIGHT"
                            got_lbl = "RIGHT" if exp_lbl == "LEFT" else "LEFT"
                            findings.append(
                                LintFinding(
                                    severity="ERROR",
                                    code=_code(prefix, "ASSET-ORIENTATION-MISMATCH"),
                                    message=f"Asset '{rid}' pixel truth has landmark '{lm_name}' on {exp_lbl}, but prompt places it on {got_lbl}.",
                                    evidence=cl[:90],
                                    fix_hint="Match prompt landmark side to the reference plate or bind the reverse-angle plate.",
                                )
                            )
                            break

        # Generic composite / scale-sheet spoiler check (ASSET-SPOILER-LEAK)
        visual_body_pos = re.sub(
            r"[^\n，。；]*(?:不得|禁止|严禁|勿|切勿|不要)[^\n，。；]*入画[^\n，。；]*",
            "",
            _strip_sections_by_span(text, ("AUDIO", "ACTIVE REFERENCES")),
        )
        forbidden_objs = entry.get("forbidden_objects")
        contains_objs = entry.get("contains_objects")
        if isinstance(forbidden_objs, list):
            if forbidden_objs:
                forb_set = {str(x) for x in forbidden_objs if x}
                if isinstance(contains_objs, list):
                    overlap: List[str] = []
                    for obj_spec in contains_objs:
                        aliases = [str(obj_spec)] if isinstance(obj_spec, str) else [str(x) for x in obj_spec if x]
                        hit = next((a for a in aliases if a in forb_set), None)
                        if hit:
                            overlap.append(hit)
                    if overlap:
                        findings.append(
                            LintFinding(
                                severity="ERROR",
                                code=_code(prefix, "ASSET-SPOILER-LEAK"),
                                message=f"Composite asset '{rid}' contains shot-forbidden spoiler object(s) {overlap}.",
                                evidence=rid,
                                fix_hint="Detach the composite sheet or crop/regenerate without forbidden props.",
                            )
                        )
                else:
                    findings.append(
                        LintFinding(
                            severity="ERROR",
                            code=_code(prefix, "ASSET-SPOILER-LEAK"),
                            message=f"Asset '{rid}' contains forbidden spoiler object(s) {forbidden_objs} for this clip.",
                            evidence=rid,
                            fix_hint="Remove the composite/spoiler reference or crop/regenerate without unscheduled props.",
                        )
                    )
        elif (role == "scale_sheet" or entry.get("is_composite_scale") is True) and isinstance(contains_objs, list):
            unscheduled: List[str] = []
            for obj_spec in contains_objs:
                aliases = [str(obj_spec)] if isinstance(obj_spec, str) else [str(x) for x in obj_spec if x]
                if aliases and not any(a in visual_body_pos for a in aliases):
                    unscheduled.append(aliases[0])
            if unscheduled:
                findings.append(
                    LintFinding(
                        severity="ERROR",
                        code=_code(prefix, "ASSET-SPOILER-LEAK"),
                        message=f"Composite scale sheet '{rid}' depicts unscheduled object(s) {unscheduled} absent from this clip (spoiler leak risk).",
                        evidence=rid,
                        fix_hint="Detach multi-object scale sheet or regenerate per-clip scale sheet without future-shot props.",
                    )
                )

        # Tilt direction vs prompt text
        tilt = entry.get("tilt_low_side")
        if tilt == "right_low" and re.search(r"左倾|向左[^\n]{0,6}倾", text):
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "ASSET-ORIENTATION-MISMATCH"),
                    message=f"Asset '{rid}' tilts DOWN-TO-RIGHT (right_low), contradicting prompt's left-tilt ('左倾').",
                    evidence=rid,
                    fix_hint="Use an asset whose low wheel/tilt side matches the scene's actual ditch side.",
                )
            )
        if tilt == "left_low" and re.search(r"右倾|向右[^\n]{0,6}倾", text):
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "ASSET-ORIENTATION-MISMATCH"),
                    message=f"Asset '{rid}' tilts DOWN-TO-LEFT (left_low), contradicting prompt's right-tilt ('右倾').",
                    evidence=rid,
                    fix_hint="Use an asset whose low wheel/tilt side matches the scene's actual ditch side.",
                )
            )

        # Portal open/closed state conflict (check FIRST FRAME + full Shot 1 block + GEO parked state)
        ff_sec = extract_section(text, "FIRST FRAME")
        geo_sec = extract_section(text, "GEO SPATIAL LAYOUT")
        shot1_text = _extract_first_shot_block(text)
        action_text = "\n".join(x for x in (ff_sec, shot1_text) if x).strip() or _strip_sections_by_span(text, ("AUDIO", "ACTIVE REFERENCES"))
        tail_clean_re = re.compile(
            r"(?i)(?:all\s+)?doors?\s+(?:are\s+|stay\s+)?(?:closed|open)\s+by\s+the\s+(?:final|end)\s+frame|by\s+the\s+(?:final|end)\s+frame[^\n.;]*doors?\s+(?:closed|(?:wide\s+)?open)|(?:镜尾|结尾|最后)[^\n，。；]*车门(?:全开|(?:紧)?闭)"
        )
        ff_no_tail = tail_clean_re.sub("", ff_sec)
        opening_no_tail = tail_clean_re.sub("", action_text)
        m_open_start = re.search(r"车门全开|doors?\s+(?:are\s+)?(?:wide\s+)?open", opening_no_tail, re.I)
        m_closed = re.search(r"车门(?:紧)?闭|doors?\s+(?:are\s+|start\s+)?(?:closed|locked)", opening_no_tail, re.I)
        m_unlock = re.search(
            r"解锁[^\n。；]{0,28}(?:拉开|推开|打开)[^\n，。；]{0,8}车门|(?:拉开|推开|打开)[^\n，。；]{0,8}车门|unlock[^\n.;]{0,24}open[^\n.;]{0,18}door",
            action_text,
            re.I,
        )
        m_parked = re.search(r"熄火静停", "\n".join(x for x in (opening_no_tail, geo_sec) if x))
        ff_explicit_closed = bool(re.search(r"车门(?:紧)?闭|doors?\s+(?:are\s+|start\s+)?(?:closed|locked)", ff_no_tail, re.I))
        closed_before_open = bool(m_closed and (not m_open_start or m_closed.start() < m_open_start.start()))
        if entry.get("portal_state") == "all_open" and (
            ff_explicit_closed
            or (re.search(r"车门(?:紧)?闭|doors?\s+(?:are\s+|start\s+)?closed", opening_no_tail, re.I) and closed_before_open)
            or (
                (m_closed or m_parked)
                and m_unlock
                and not (m_open_start and m_open_start.start() < m_unlock.start())
            )
        ):
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "ASSET-STATE-CONFLICT"),
                    message=f"Asset '{rid}' has all doors/tailgate wide open (portal_state='all_open'), contradicting a closed/parked opening beat.",
                    evidence=rid,
                    fix_hint="Remove the all-open reference from the locked/parked shot or use a closed-vehicle reference.",
                )
            )

        # Generic depicted_state + conflicts_with_text check (bound to asset's first visible beat unless conflict_scope=='clip')
        c_pats = entry.get("conflicts_with_text")
        if isinstance(c_pats, list) and c_pats:
            vis_body_state = _strip_sections_by_span(text, ("AUDIO", "ACTIVE REFERENCES"))
            if entry.get("conflict_scope") == "clip":
                scope_txt = vis_body_state
            else:
                tl_sec_st = extract_section(text, "ACTION TIMING") or vis_body_state
                shot_blocks: List[str] = []
                cur_blk: List[str] = []
                for raw_l in tl_sec_st.splitlines():
                    st_l = raw_l.strip()
                    if _STRICT_TIMECODE_LINE_RE.match(st_l) or re.match(r"^(?:[-*•]\s*)?(?:镜头\s*\d+|SHOT\s+[A-Z0-9]+)\b", st_l, re.I):
                        if cur_blk:
                            shot_blocks.append("\n".join(cur_blk))
                        cur_blk = [st_l]
                    elif cur_blk:
                        cur_blk.append(st_l)
                if cur_blk:
                    shot_blocks.append("\n".join(cur_blk))
                first_appear_blk = next((b for b in shot_blocks if (_extract_clause_ref_ids(b) & self_ids)), "")
                base_st = "\n".join(x for x in (ff_sec, first_appear_blk or shot1_text) if x).strip()
                # Check opening beat (first 2 clauses before any transition like 取走后/随后/接着/才)
                opening_clauses = re.split(
                    r"(?:取走后|清空后|随后|接着|然后|之后|镜尾|结尾|最后|by\s+the\s+(?:final|end)\s+frame)",
                    base_st,
                    maxsplit=1,
                    flags=re.I,
                )[0]
                scope_txt = opening_clauses
            for pat_s in c_pats:
                if isinstance(pat_s, str) and pat_s:
                    try:
                        matched = bool(re.search(pat_s, scope_txt, re.I))
                    except re.error:
                        continue
                    if matched:
                        findings.append(
                            LintFinding(
                                severity="ERROR",
                                code=_code(prefix, "ASSET-STATE-CONFLICT"),
                                message=f"Asset '{rid}' depicted state ({entry.get('depicted_state', 'manifest')}) conflicts with prompt phrase matching '{pat_s}'.",
                                evidence=rid,
                                fix_hint="Generate a state-matched reference plate for the opening beat or align the action.",
                            )
                        )
                        break

    if len({d for _, d, _ in ext_dirs}) >= 2:
        vis_body = _strip_sections_by_span(text, ("AUDIO", "ACTIVE REFERENCES"))
        tl_for_shots = extract_section(text, "ACTION TIMING") or vis_body
        shot_chunks: List[str] = []
        cur_sc: List[str] = []
        for raw_l in tl_for_shots.splitlines():
            st_l = raw_l.strip()
            if _STRICT_TIMECODE_LINE_RE.match(st_l) or re.match(r"^(?:[-*•]\s*)?(?:镜头\s*\d+|SHOT\s+[A-Z0-9]+)\b", st_l, re.I):
                if cur_sc:
                    shot_chunks.append("\n".join(cur_sc))
                cur_sc = [st_l]
            elif cur_sc and st_l:
                cur_sc.append(st_l)
        if cur_sc:
            shot_chunks.append("\n".join(cur_sc))
        is_multishot_clip = len(shot_chunks) >= 2
        has_veh_state = any(r == "vehicle_state" for _, _, r in ext_dirs)
        has_view_switch = bool(
            re.search(
                r"回望(?:轴|机位|视角|镜头|底板|取景)|反打|反向(?:机位|视角|镜头)|北向南|南向北|东向西|西向东|reverse\s+angle|opposite\s+view",
                vis_body,
                re.I,
            )
        )
        pos_ids = {r for r, d, _ in ext_dirs if d == "+Z"}
        neg_ids = {r for r, d, _ in ext_dirs if d == "-Z"}
        pos_all = pos_ids | {a for r in pos_ids for a in alias_map.get(r, ())}
        neg_all = neg_ids | {a for r in neg_ids for a in alias_map.get(r, ())}
        same_shot_mix = any(
            (_extract_clause_ref_ids(sc) & pos_all) and (_extract_clause_ref_ids(sc) & neg_all)
            for sc in shot_chunks
        )
        all_shots_pos_only = bool(shot_chunks) and all(
            (_extract_clause_ref_ids(sc) & pos_all) and not (_extract_clause_ref_ids(sc) & neg_all)
            for sc in shot_chunks
        )
        if (not is_multishot_clip) or has_veh_state or (not has_view_switch) or same_shot_mix or all_shots_pos_only:
            findings.append(
                LintFinding(
                    severity="ERROR",
                    code=_code(prefix, "ASSET-ORIENTATION-MISMATCH"),
                    message=f"Prompt mixes opposite-facing (+Z and -Z) plates without isolated multi-shot view switches: {[(r, d) for r, d, _ in ext_dirs]}.",
                    fix_hint="Split into separate clips by camera direction or bind per-shot reverse-angle plates with explicit view-switch cues.",
                )
            )

    return findings


def lint_sequence(
    clips: Sequence[Tuple[str, str]],
    manifest: Optional[Dict[str, Any]] = None,
    prefix: str = "F",
) -> List[LintFinding]:
    """Cross-clip storyboard checks (static-box streak, prop role drift, tilt flip)."""
    findings: List[LintFinding] = []
    if len(clips) < 2:
        return findings

    # 1. >=3 consecutive static frontal interior box streak
    streak: List[str] = []
    for label, ptext in clips:
        shots = parse_timeline_shots(ptext)
        has_frontal_static = any(
            _shot_setting_family(s.framing_seg) == "interior_frontal" and _is_static_cam(s.framing_seg)
            for s in shots
        )
        if has_frontal_static:
            streak.append(label)
        else:
            if len(streak) >= 3:
                findings.append(
                    LintFinding(
                        severity="WARNING",
                        code=_code(prefix, "INTERCLIP-STATIC-BOX"),
                        message=f"{len(streak)} consecutive clips ({', '.join(streak)}) rely on identical static frontal interior framing.",
                        fix_hint="Break up consecutive cabin cuts with OTS, side profiles, or close-up reaction angles.",
                    )
                )
            streak = []
    if len(streak) >= 3:
        findings.append(
            LintFinding(
                severity="WARNING",
                code=_code(prefix, "INTERCLIP-STATIC-BOX"),
                message=f"{len(streak)} consecutive clips ({', '.join(streak)}) rely on identical static frontal interior framing.",
                fix_hint="Break up consecutive cabin cuts with OTS, side profiles, or close-up reaction angles.",
            )
        )

    # 2. Prop Node ID role drift across clips (ONLY stable global IDs: Node i-... or @prop_..., unified across aliases)
    def _is_stable_prop_id(x: str) -> bool:
        return x.startswith("i-") or x.startswith("@prop_")

    clip_ref_tables: List[Tuple[str, Dict[str, str], Dict[str, set]]] = []
    global_stable_adj: Dict[str, set] = {}
    for idx, (label, ptext) in enumerate(clips, start=1):
        clip_key = f"{idx}:{label}"
        active_refs = extract_section(ptext, "ACTIVE REFERENCES") or ""
        c_ref_map, c_alias_map = _build_ref_alias_tables(active_refs)
        clip_ref_tables.append((clip_key, c_ref_map, c_alias_map))
        for did, peers in c_alias_map.items():
            if not _is_stable_prop_id(did):
                continue
            stable_peers = {p for p in peers if _is_stable_prop_id(p)}
            if stable_peers:
                global_stable_adj.setdefault(did, set()).update(stable_peers)

    canon_map: Dict[str, str] = {}
    global_comps: Dict[str, set] = {}
    for node in global_stable_adj:
        if node in canon_map:
            continue
        comp: set = set()
        stack = [node]
        while stack:
            cur = stack.pop()
            if cur in comp:
                continue
            comp.add(cur)
            stack.extend(global_stable_adj.get(cur, ()))
        canon = min(comp, key=lambda x: (0 if x.startswith("i-") else 1, x))
        global_comps[canon] = comp
        for member in comp:
            canon_map[member] = canon

    prop_roles: Dict[str, Dict[str, str]] = {}
    for clip_key, c_ref_map, c_alias_map in clip_ref_tables:
        for decl_id, merged_txt in c_ref_map.items():
            if not _is_stable_prop_id(decl_id):
                continue
            canon = canon_map.get(decl_id, decl_id)
            self_ids = {decl_id} | set(global_comps.get(canon, ()))
            for m_id in list(self_ids):
                self_ids |= c_alias_map.get(m_id, set())
            clean_txt = "，".join(
                _extract_self_clauses(merged_txt, self_ids, strip_decl_prefix=True, strip_cooccur_notes=True)
            )
            found_nouns = [n for n in PROP_NOUN_LIST if n in clean_txt]
            m_prop_cls = None
            if manifest:
                m_entry = _lookup_manifest_entry(manifest, decl_id)
                if isinstance(m_entry, dict) and m_entry.get("prop_class"):
                    m_prop_cls = str(m_entry["prop_class"])
            if len(found_nouns) == 1:
                prop_roles.setdefault(canon, {})[clip_key] = found_nouns[0]
            elif not found_nouns and m_prop_cls:
                prop_roles.setdefault(canon, {})[clip_key] = m_prop_cls
    for rid, by_clip in prop_roles.items():
        distinct = sorted(set(by_clip.values()))
        if len(distinct) >= 2:
            findings.append(
                LintFinding(
                    severity="WARNING",
                    code=_code(prefix, "INTERCLIP-PROP-ROLE-DRIFT"),
                    message=f"Asset '{rid}' is bound to conflicting prop roles across clips: {distinct}.",
                    evidence=str(by_clip),
                    fix_hint="Use separate 1-Prop-1-Asset references so each Node ID maps to one prop.",
                )
            )

    # 3. Adjacent-clip tilt inversion check within same scene / vehicle continuity (when manifest provided)
    if manifest:
        prev_tilt: Optional[Tuple[str, str, str, Optional[str], Optional[str]]] = None
        for label, ptext in clips:
            m_sc = re.search(r"(?:EP\d+-)?S\d+", label, re.I)
            cur_scene = m_sc.group(0).upper() if m_sc else None
            cur_tilt: Optional[Tuple[str, str, str, Optional[str], Optional[str]]] = None
            for rid in extract_all_ref_ids(ptext):
                entry = _lookup_manifest_entry(manifest, rid)
                if isinstance(entry, dict) and entry.get("tilt_low_side") in ("left_low", "right_low"):
                    veh_id = entry.get("vehicle_id") or entry.get("vehicle")
                    cur_tilt = (label, rid, entry["tilt_low_side"], cur_scene, str(veh_id) if veh_id else None)
                    break
            if prev_tilt and cur_tilt and prev_tilt[2] != cur_tilt[2]:
                same_scene = (prev_tilt[3] is None or cur_tilt[3] is None or prev_tilt[3] == cur_tilt[3])
                same_veh = (prev_tilt[4] is None or cur_tilt[4] is None or prev_tilt[4] == cur_tilt[4])
                if same_scene and same_veh:
                    findings.append(
                        LintFinding(
                            severity="ERROR",
                            code=_code(prefix, "INTERCLIP-TILT-FLIP"),
                            message=f"Vehicle tilt flips between {prev_tilt[0]} ({prev_tilt[1]}={prev_tilt[2]}) and {cur_tilt[0]} ({cur_tilt[1]}={cur_tilt[2]}).",
                            fix_hint="Ensure adjacent stuck-vehicle clips in the same scene use assets tilting to the same ditch side.",
                        )
                    )
            prev_tilt = cur_tilt

    return findings


def load_manifest(path: Optional[Path]) -> Optional[Dict[str, Any]]:
    if path is None:
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Asset manifest '{path}' must be a JSON object, got {type(data).__name__}.")
    return data
