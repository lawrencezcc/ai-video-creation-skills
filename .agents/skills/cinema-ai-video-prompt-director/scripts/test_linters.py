#!/usr/bin/env python3
"""
Self-contained unit tests for Cinema, MAGI-2, and Seedance 2.5 prompt linters.
Run from any directory:
    python3 .agents/skills/cinema-ai-video-prompt-director/scripts/test_linters.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_CINEMA_DIR = Path(__file__).resolve().parent
_SKILLS_DIR = _CINEMA_DIR.parents[1]
_MAGI2_DIR = _SKILLS_DIR / "magi2-prompt-optimizer" / "scripts"
_S25_DIR = _SKILLS_DIR / "seedance-2-5-director" / "scripts"

for p in (_CINEMA_DIR, _MAGI2_DIR, _S25_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import cinema_lint_core as core  # noqa: E402
import lint_magi2_prompt as m2  # noqa: E402
import lint_seedance25_prompt as s25  # noqa: E402
import lint_video_prompt as vid  # noqa: E402


CLEAN_MULTISHOT_PROMPT = """格式：16秒，1920x1080，25fps，双镜头精确硬切叙事。35mm写实公路喜剧质感。

参考素材：
- {{Node i-charA}}：主角A形象，排除棚拍灰底。
- {{Node i-locA}}：山谷前院底板，不作为首帧且排除构图机位。
- {{Node a-voiceA}}：主角A自然声线参考。

空间方位与轴线锁定：
- 前院左侧为矮墙，右侧为木阶，车头朝左前静停。

分镜时间轴：
- [00.0–08.0s] | 镜头1 | 63° 前院广角跟拍 | 主角A戴墨镜走下木阶，走至左前门外按钥匙解锁并拉开车门 | 8.0s硬切
- [08.0–16.0s] | 镜头2 | 47° 车门外侧中近景 | 延续裸眼俯身抚平脚垫毛巾，随后回头错愕定格 | 镜尾

音频：
- 对白：[00.5–07.5s] 镜头1画外音，主角A（{{Node a-voiceA}}，画面中嘴唇保持完全闭合）：“这次只谈远方，不谈钱。”
- 拟音：04.5s车钥匙解锁声。
- 环境音：山谷清晨微风。
- 配乐：无配乐，无字幕，无水印。

正向锁定：{{Node i-charA}} 服装一致，动作自然。"""


class LinterTestSuite(unittest.TestCase):
    def test_clean_multishot_passes_both_linters(self):
        f_res = vid.lint_prompt(CLEAN_MULTISHOT_PROMPT, check_ui_clutter=False)
        m_res = m2.lint_magi2_prompt(CLEAN_MULTISHOT_PROMPT)
        self.assertEqual([x for x in f_res if x.severity in ("ERROR", "WARNING")], [])
        self.assertEqual([x for x in m_res if x.severity in ("ERROR", "WARNING")], [])

    def test_mixed_shot_scale_blocked(self):
        bad = CLEAN_MULTISHOT_PROMPT.replace(
            "47° 车门外侧中近景", "47° 左后门外中近景接手机微距"
        )
        f_codes = {x.code for x in vid.lint_prompt(bad, check_ui_clutter=False)}
        m_codes = {x.code for x in m2.lint_magi2_prompt(bad)}
        self.assertIn("F-MIXED-SHOT-SCALE", f_codes)
        self.assertIn("M2-MIXED-SHOT-SCALE", m_codes)

        s25_codes = {x.code for x in s25.lint(bad, mode="omni_reference", duration=16, check_ui_clutter=False)}
        self.assertIn("S25-MIXED-SHOT-SCALE", s25_codes)

    def test_duplicate_static_cut_warned(self):
        bad = CLEAN_MULTISHOT_PROMPT.replace(
            "63° 前院广角跟拍", "47° 座舱全景（固定机位稳拍）"
        ).replace(
            "47° 车门外侧中近景", "47° 座舱交互（固定机位稳拍）"
        )
        codes = {x.code for x in vid.lint_prompt(bad, check_ui_clutter=False)}
        self.assertIn("F-DUPLICATE-STATIC-CUT", codes)

    def test_multishot_parse_mismatch(self):
        bad = CLEAN_MULTISHOT_PROMPT.replace(
            "- [08.0–16.0s] | 镜头2 | 47° 车门外侧中近景 | 延续裸眼俯身抚平脚垫毛巾，随后回头错愕定格 | 镜尾",
            "",
        ).replace("[00.0–08.0s]", "[00.0–16.0s]")
        codes = {x.code for x in vid.lint_prompt(bad, check_ui_clutter=False)}
        self.assertIn("F-MULTISHOT-PARSE", codes)

    def test_coord_jargon_and_boilerplate_caught(self):
        bad = CLEAN_MULTISHOT_PROMPT.replace(
            "前院左侧为矮墙", "前院 -Z 视角 Z1 前景、Z2 中景、Z3 后景，边缘包光与接触阴影、偏心角膜微反光、严守180度轴线、固定机位稳拍、其余未发言角色嘴唇保持自然闭合"
        )
        codes = {x.code for x in m2.lint_magi2_prompt(bad)}
        self.assertIn("M2-COORD-JARGON-LEAK", codes)
        self.assertIn("M2-BOILERPLATE-NOISE", codes)

    def test_multiprop_overload_caught_without_trunk_false_positive(self):
        bad = CLEAN_MULTISHOT_PROMPT.replace(
            "- {{Node i-charA}}：主角A形象，排除棚拍灰底。",
            "- {{Node i-charA}}：主角A形象，排除棚拍灰底。\n- {{Node i-prop1}}：银保温杯与白浴巾及墨镜实物比例锚点。",
        )
        codes = {x.code for x in vid.lint_prompt(bad, check_ui_clutter=False)}
        self.assertIn("F-MULTIPROP-OVERLOAD", codes)

        # Vehicle trunk with bags/snacks must NOT trigger F-MULTIPROP-OVERLOAD
        trunk_ok = CLEAN_MULTISHOT_PROMPT.replace(
            "- {{Node i-charA}}：主角A形象，排除棚拍灰底。",
            "- {{Node i-charA}}：主角A形象，排除棚拍灰底。\n- {{Node i-veh1}}：后备箱装满行李、零食袋与红编织袋，排除棚拍地面。",
        )
        trunk_codes = {x.code for x in vid.lint_prompt(trunk_ok, check_ui_clutter=False)}
        self.assertNotIn("F-MULTIPROP-OVERLOAD", trunk_codes)

    def test_missing_non_loc_excludes_caught(self):
        bad = CLEAN_MULTISHOT_PROMPT.replace("，排除棚拍灰底", "")
        bad = bad.replace("主角A形象。", "主角A形象。\n- {{Node i-vehA}}：越野车外观。")
        codes = {x.code for x in vid.lint_prompt(bad, check_ui_clutter=False)}
        self.assertIn("F-REF-SCOPE", codes)

    def test_action_segment_pipe_column_fix(self):
        shots = core.parse_timeline_shots(CLEAN_MULTISHOT_PROMPT)
        self.assertEqual(len(shots), 2)
        self.assertEqual(shots[0].framing_seg, "63° 前院广角跟拍")
        self.assertIn("走下木阶", shots[0].action_seg)
        self.assertEqual(shots[0].fov_deg, 63)

    def test_manifest_orientation_state_and_defect_checks(self):
        manifest = {
            "i-charA": {"verified_px": True, "head_intact": False, "bg_type": "studio_grey", "collage_panels": 3},
            "i-locA": {"verified_px": True, "role": "location_plate", "camera_dir": "+Z", "terrain_right": "slope+ditch"},
            "i-vehAllOpen": {"verified_px": True, "portal_state": "all_open"},
        }
        bad = CLEAN_MULTISHOT_PROMPT.replace("左侧为矮墙", "左侧为山坡和暗渠").replace(
            "按钥匙解锁并拉开车门", "熄火静停，随后解锁并拉开车门"
        ).replace("{{Node i-locA}}", "{{Node i-locA}}").replace(
            "- {{Node i-locA}}", "- {{Node i-vehAllOpen}}：全车门敞开参考。\n- {{Node i-locA}}"
        )
        findings = vid.lint_prompt(bad, check_ui_clutter=False, manifest=manifest)
        codes = {x.code for x in findings}
        self.assertIn("F-ASSET-DEFECTIVE", codes)
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", codes)
        self.assertIn("F-ASSET-STATE-CONFLICT", codes)

    def test_sequence_static_box_and_prop_drift(self):
        c1 = CLEAN_MULTISHOT_PROMPT.replace("63° 前院广角跟拍", "47° 座舱全景（固定机位）").replace(
            "- {{Node i-charA}}：主角A形象，排除棚拍灰底。",
            "- {{Node i-charA}}：主角A形象，排除棚拍灰底。\n- {{Node i-p1}}：保温杯。",
        )
        c2 = c1
        c3 = c1.replace("- {{Node i-p1}}：保温杯。", "- {{Node i-p1}}：白浴巾。")
        seq_findings = core.lint_sequence([("C1", c1), ("C2", c2), ("C3", c3)], prefix="F")
        codes = {x.code for x in seq_findings}
        self.assertIn("F-INTERCLIP-STATIC-BOX", codes)
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", codes)

    def test_cli_runs_from_tmp_cwd_and_outputs_json(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
            tf.write(CLEAN_MULTISHOT_PROMPT)
            p_path = tf.name
        try:
            for script in (
                _CINEMA_DIR / "lint_video_prompt.py",
                _MAGI2_DIR / "lint_magi2_prompt.py",
                _S25_DIR / "lint_seedance25_prompt.py",
            ):
                cmd = [sys.executable, str(script), "--file", p_path, "--json"]
                if "lint_video_prompt" in script.name or "lint_seedance25" in script.name:
                    cmd.append("--allow-ui-params")
                res = subprocess.run(cmd, cwd="/tmp", capture_output=True, text=True, check=True)
                data = json.loads(res.stdout)
                self.assertTrue(data["ok"], f"{script.name} failed: {data}")
        finally:
            Path(p_path).unlink(missing_ok=True)

    def test_codex_astra_edge_cases(self):
        # 1. Unitless [0-5] / [4-8] overlap & Foley at 12s inside AUDIO
        unitless = """格式：8秒，双镜头硬切叙事。
分镜时间轴：
- [0–5] | 镜头1 | 47° 中景 | 主角走路 | 5s硬切
- [4–8] | 镜头2 | 29° 近景 | 主角停下 | 镜尾
音频：
- 对白：[0.5–4.0s] 主角：“你好。”
Foley at 12s door slam
- 配乐：无配乐，无字幕。"""
        codes = {x.code for x in vid.lint_prompt(unitless, check_ui_clutter=False)}
        self.assertIn("F-CHRONO-GAP-OVERLAP", codes)
        self.assertIn("F-CHRONO-AUDIO-RANGE", codes)

        # 2. Single-shot 'one continuous two-shot' & '1个镜头' must NOT trigger MULTISHOT-PARSE
        single_two_shot = """Format: 8s, one continuous two-shot.
TIMELINE:
- [0–8s] Shot 1 | 47° medium two-shot | Two people talk quietly. | End
AUDIO:
- Dialogue: [1–6s] A: "Stay calm."
- Music: No music. No subtitles."""
        s_codes = {x.code for x in vid.lint_prompt(single_two_shot, check_ui_clutter=False)}
        self.assertNotIn("F-MULTISHOT-PARSE", s_codes)

        # 3. Bare '微距稳拉至中景' blocked & '她18岁' blocked
        bare_macro = CLEAN_MULTISHOT_PROMPT.replace("47° 车门外侧中近景", "47° 微距稳拉至中景").replace("主角A形象", "她18岁")
        bm_codes = {x.code for x in vid.lint_prompt(bare_macro, check_ui_clutter=False)}
        self.assertIn("F-MIXED-SHOT-SCALE", bm_codes)
        self.assertIn("F-NSFW-FP-AGE", bm_codes)

        # 4. 'cup in a neutral pose' must NOT trigger pos/POS机 multiprop
        pose_ok = CLEAN_MULTISHOT_PROMPT.replace(
            "- {{Node i-charA}}：主角A形象，排除棚拍灰底。",
            "- {{Node i-charA}}：主角A形象，排除棚拍灰底。\n- {{Node i-cup}}：道具参考 cup in a neutral pose.",
        )
        self.assertNotIn("F-MULTIPROP-OVERLOAD", {x.code for x in vid.lint_prompt(pose_ok, check_ui_clutter=False)})

        # 5. Per-feature manifest terrain (left=ditch, right=slope) + all_open unloading must NOT false-positive
        manifest_ok = {
            "i-charA": {"verified_px": True, "head_intact": True, "bg_type": "studio_grey", "collage_panels": 3},
            "i-locA": {"verified_px": True, "role": "location_plate", "camera_dir": "+Z", "terrain_left": "ditch", "terrain_right": "slope"},
            "i-vehAll": {"verified_px": True, "portal_state": "all_open"},
        }
        p_ok = CLEAN_MULTISHOT_PROMPT.replace("左侧为矮墙", "左侧为暗渠，右侧为山坡").replace(
            "按钥匙解锁并拉开车门", "熄火静停，车门全开卸货"
        ).replace("- {{Node i-locA}}", "- {{Node i-vehAll}}：全车门敞开状态。\n- {{Node i-locA}}")
        m_errs = [x for x in vid.lint_prompt(p_ok, check_ui_clutter=False, manifest=manifest_ok) if x.severity == "ERROR"]
        self.assertEqual(m_errs, [], f"Unexpected manifest errors: {m_errs}")

        # 6. Empty storyboard fails cleanly
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as tf:
            tf.write("# Empty Storyboard\nNo fenced prompts here.\n")
            md_path = tf.name
        try:
            for script in (_CINEMA_DIR / "lint_video_prompt.py", _MAGI2_DIR / "lint_magi2_prompt.py"):
                res = subprocess.run([sys.executable, str(script), "--storyboard", md_path, "--json"], capture_output=True, text=True)
                self.assertEqual(res.returncode, 1)
                self.assertFalse(json.loads(res.stdout)["ok"])
        finally:
            Path(md_path).unlink(missing_ok=True)

        # 7. Colon-delimited timecodes, prose '3-4 people wait', SFX: 12s, and 顿号 terrain
        colon_tl = """格式：8秒，双镜头硬切。
参考素材：
- {{Node a-v1}}：角色声线参考。
分镜时间轴：
0–4秒：全景，左侧暗渠、右侧山坡，3-4 people wait.
4–8秒：近景，主角自西向东超车。
音频：
SFX: 12s door slam
- 配乐：无配乐。"""
        m_loc = {"a-v1": {"verified_px": True}, "i-locA": {"verified_px": True, "terrain_left": "ditch", "terrain_right": "slope"}}
        c_res = vid.lint_prompt(colon_tl, check_ui_clutter=False)
        c_codes = {x.code for x in c_res}
        self.assertNotIn("F-MULTISHOT-PARSE", c_codes)
        self.assertNotIn("F-CHRONO-GAP-OVERLAP", c_codes)
        self.assertIn("F-CHRONO-AUDIO-RANGE", c_codes)
        self.assertNotIn("F-DIR-VECTOR-MISSING", c_codes)
        self.assertNotIn("F-REF-SCOPE", c_codes)

        # 頓号 terrain check must pass with ditch=left, slope=right
        t_ok = CLEAN_MULTISHOT_PROMPT.replace("左侧为矮墙", "左侧暗渠、右侧山坡")
        t_errs = [x for x in vid.lint_prompt(t_ok, check_ui_clutter=False, manifest=m_loc) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]
        self.assertEqual(t_errs, [])

        # 8. '首帧车门紧闭，司机解锁并拉开车门' MUST trigger F-ASSET-STATE-CONFLICT with all_open
        closed_open = CLEAN_MULTISHOT_PROMPT.replace(
            "按钥匙解锁并拉开车门", "首帧车门紧闭，司机解锁并拉开车门"
        ).replace("- {{Node i-locA}}", "- {{Node i-vehAll}}：车门全开。\n- {{Node i-locA}}")
        co_codes = {x.code for x in vid.lint_prompt(closed_open, check_ui_clutter=False, manifest={"i-charA": {"verified_px": True}, "i-locA": {"verified_px": True}, "i-vehAll": {"verified_px": True, "portal_state": "all_open"}})}
        self.assertIn("F-ASSET-STATE-CONFLICT", co_codes)

        # 9. 'Three shots joined by two hard cuts' (3 shots) vs 'Three-shot montage' (1 shot -> error)
        three_by_two = """Format: 9s, three shots joined by two hard cuts.
TIMELINE:
- [0–3s] Shot 1 | 63° wide | A enters. | Hard Cut
- [3–6s] Shot 2 | 47° medium | B turns. | Hard Cut
- [6–9s] Shot 3 | 29° close-up | A nods. | End
AUDIO:
- No music."""
        self.assertNotIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(three_by_two, check_ui_clutter=False)})
        three_montage_1 = """Format: 9s, three-shot montage.
TIMELINE:
- [0–9s] Shot 1 | 47° medium | A walks. | End
AUDIO:
- No music."""
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(three_montage_1, check_ui_clutter=False)})

        # 10. Duplicate heading in sequence still catches @prop_ role drift, and MAGI-2 emits M2-BLENDING-HINT for @Image 1 + @Image 2
        dup1 = CLEAN_MULTISHOT_PROMPT.replace("- {{Node i-charA}}：主角A形象，排除棚拍灰底。", "- @prop_anchor：保温杯。")
        dup2 = CLEAN_MULTISHOT_PROMPT.replace("- {{Node i-charA}}：主角A形象，排除棚拍灰底。", "- @prop_anchor：浴巾。")
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("Same", dup1), ("Same", dup2)], prefix="F")})
        m2_img = "FORMAT: 8s, 1080p, 25fps.\nACTIVE REFERENCES:\n- @Image 1: hero.\n- @Image 2: room.\nAUDIO: No music."
        self.assertIn("M2-BLENDING-HINT", {x.code for x in m2.lint_magi2_prompt(m2_img)})

        # 11. Prose '3-4 students wait' not parsed as shot; SOUND: after TIMELINE not merged into shots
        prose_students = """Format: 8s, single shot.
3-4 students wait in the hall.
SOUND:
[0–8s] Footsteps. No music."""
        self.assertEqual(core.parse_timeline_shots(prose_students), [])
        sound_after_tl = """Format: 8s, two shots.
TIMELINE:
- [0–4s] Shot 1 | 63° wide | A enters. | Hard Cut
- [4–8s] Shot 2 | 29° close-up | A stops. | End
SOUND:
[0–8s] Footsteps. No music."""
        self.assertEqual(len(core.parse_timeline_shots(sound_after_tl)), 2)

        # 12. 'locked two-shot, no cuts' passes; 'two shots' / 'one hard cut' with 1 shot fails; '@音频 1' skipped; '@Image 1：角色三视图，声线另附' flagged
        self.assertNotIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt("Format: 8s, locked two-shot, no cuts.\nAUDIO: No music.", check_ui_clutter=False)})
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt("Format: 8s, one hard cut.\nTIMELINE:\n- [0–8s] Shot 1 | 47° | A. | End\nAUDIO: No music.", check_ui_clutter=False)})
        ref_edge = "格式：8秒。\n参考素材：\n- @音频 1：角色对白样本。\n- @Image 1：角色三视图，声线另附。\n音频：无配乐。"
        re_msgs = [x.evidence for x in vid.lint_prompt(ref_edge, check_ui_clutter=False) if x.code == "F-REF-SCOPE"]
        self.assertTrue(any("@Image 1" in e for e in re_msgs))
        self.assertFalse(any("@音频 1" in e for e in re_msgs))

        # 13. Terrain '左侧：山坡、右侧：暗渠' errors; '左侧暗渠,右侧山坡' passes; tail '最后车门全开' does not mask closed start
        t_bad = CLEAN_MULTISHOT_PROMPT.replace("左侧为矮墙", "左侧：山坡、右侧：暗渠")
        t_good = CLEAN_MULTISHOT_PROMPT.replace("左侧为矮墙", "左侧暗渠,右侧山坡")
        self.assertEqual(len([x for x in vid.lint_prompt(t_bad, check_ui_clutter=False, manifest=m_loc) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)
        self.assertEqual([x for x in vid.lint_prompt(t_good, check_ui_clutter=False, manifest=m_loc) if x.code == "F-ASSET-ORIENTATION-MISMATCH"], [])
        tail_open = closed_open.replace("司机解锁并拉开车门", "司机解锁并拉开车门，最后车门全开")
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(tail_open, check_ui_clutter=False, manifest={"i-charA": {"verified_px": True}, "i-locA": {"verified_px": True}, "i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})


        # 14. Round 3 Astra checks: Rain inside SOUND, span-safe duplicate lines, 暗渠在左而山坡在右, tail 车门全开卸货, 2-shot, @音频1/@Audio1, two shots missing 1, @Image 1 dedup
        rain_sound = """Format: 8s, single shot.
SOUND:
Rain on the roof.
[0–6s] Footsteps. No music."""
        self.assertEqual(core.parse_timeline_shots(rain_sound), [])

        same_line_two_cuts = """Format: 8s, two shots.
- [0–4s] A door slams.
- [4–8s] A car leaves.
SOUND:
[0–4s] A door slams. No music."""
        self.assertEqual(len(core.parse_timeline_shots(same_line_two_cuts)), 2)

        er_good = CLEAN_MULTISHOT_PROMPT.replace("左侧为矮墙", "暗渠在左而山坡在右")
        self.assertEqual([x for x in vid.lint_prompt(er_good, check_ui_clutter=False, manifest=m_loc) if x.code == "F-ASSET-ORIENTATION-MISMATCH"], [])

        tail_unload = closed_open.replace("司机解锁并拉开车门", "司机解锁并拉开车门，最后车门全开卸货")
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(tail_unload, check_ui_clutter=False, manifest={"i-charA": {"verified_px": True}, "i-locA": {"verified_px": True}, "i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})

        self.assertNotIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt("Format: 8s, locked 2-shot of both actors, no cuts.\nAUDIO: No music.", check_ui_clutter=False)})
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt("Format: 8s, two shots.\nTIMELINE:\n- [0–8s] Shot 1 | 47° | A. | End\nAUDIO: No music.", check_ui_clutter=False)})

        audio_nospace = "格式：8秒。\n参考素材：\n- @音频1：对白。\n- @Audio1：声线。\n- @Image 1：角色三视图，排除灰底。\n正文：@Image 1 出现。\n音频：无配乐。"
        self.assertNotIn("F-REF-SCOPE", {x.code for x in vid.lint_prompt(audio_nospace, check_ui_clutter=False)})
        self.assertNotIn("M2-BLENDING-HINT", {x.code for x in m2.lint_magi2_prompt(audio_nospace)})

        # 15. Round 4 Astra checks: Shot 1/2 inside SOUND, title-case Sound:, verbatim duplicate line, 2 shots, inline 首帧：车门紧闭, tail closed by final frame, same-terrain both sides
        pure_audio_shots = """Format: 8s, two shots.
SOUND:
Shot 1: footsteps at 12s
Shot 2: rain
No music."""
        pa_codes = {x.code for x in vid.lint_prompt(pure_audio_shots, check_ui_clutter=False)}
        self.assertIn("F-MULTISHOT-PARSE", pa_codes)
        self.assertIn("F-CHRONO-AUDIO-RANGE", pa_codes)

        title_sound = """Format: 8s, two shots.
TIMELINE:
- [0–4s] Shot 1 | 63° wide | A enters. | Hard Cut
- [4–8s] Shot 2 | 29° close-up | A stops. | End
Sound:
[0–8s] Footsteps. No music."""
        self.assertEqual(len(core.parse_timeline_shots(title_sound)), 2)

        verbatim_dup = """Format: 8s, two shots.
- [0–4s] A door slams.
- [4–8s] A car leaves.
SOUND:
[0–4s] A door slams.
No music."""
        self.assertEqual(len(core.parse_timeline_shots(verbatim_dup)), 2)

        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt("Format: 8s, 2 shots.\nTIMELINE:\n- [0–8s] Shot 1 | 47° | A. | End\nAUDIO: No music.", check_ui_clutter=False)})

        inline_ff_closed = """格式：8秒。
参考素材：
- {{Node i-vehAll}}：车门全开。
首帧：车门紧闭
分镜时间轴：
- [0–8s] | 镜头1 | 47° | 司机解锁并拉开车门 | 镜尾
音频：无配乐。"""
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(inline_ff_closed, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})

        ff_open_tail_closed = """Format: 8s.
ACTIVE REFERENCES:
- {{Node i-vehAll}}: all doors open.
FIRST FRAME: all doors wide open.
TIMELINE:
- [0–8s] Shot 1 | 47° | Crew unloads gear, all doors closed by the final frame. | End
AUDIO: No music."""
        self.assertNotIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(ff_open_tail_closed, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})

        both_slope_manifest = {"i-locBoth": {"verified_px": True, "terrain_left": "slope", "terrain_right": "slope"}}
        both_slope_prompt = CLEAN_MULTISHOT_PROMPT.replace("{{Node i-locA}}", "{{Node i-locBoth}}").replace("左侧为矮墙", "左侧：山坡、右侧：山坡")
        self.assertEqual([x for x in vid.lint_prompt(both_slope_prompt, check_ui_clutter=False, manifest=both_slope_manifest) if x.code == "F-ASSET-ORIENTATION-MISMATCH"], [])

        # 16. Round 5 Astra checks: Shot 1/2 right after ACTIVE REFERENCES, SHOTS: after SOUND:, inline 空间布局：..., tail open doesn't mask closed start, 13 shots
        refs_then_shots = """Format: 8s, two shots.
ACTIVE REFERENCES:
- @char_a: hero, exclude studio.
Shot 1: [0–4s] A walks.
Shot 2: [4–8s] A stops.
SOUND:
SHOTS:
- [0–4s] B walks.
- [4–8s] B stops."""
        self.assertEqual(len(core.parse_timeline_shots(refs_then_shots)), 4)

        inline_geo = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：路板，不作为首帧。\n空间布局：左侧：山坡、右侧：暗渠\nAUDIO：无配乐。"
        self.assertEqual(len([x for x in vid.lint_prompt(inline_geo, check_ui_clutter=False, manifest=m_loc) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        closed_start_tail_open = """Format: 8s, two shots.
ACTIVE REFERENCES:
- {{Node i-vehAll}}: all doors open.
TIMELINE:
- [0–4s] Shot 1 | 47° | At the start, all doors are closed. | Hard Cut
- [4–8s] Shot 2 | 47° | By the final frame, all doors are open. | End
AUDIO: No music."""
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(closed_start_tail_open, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})

        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt("Format: 26s, 13 shots.\nTIMELINE:\n- [0–26s] Shot 1 | 47° | A. | End\nAUDIO: No music.", check_ui_clutter=False)})

        # 17. Round 6 Astra checks: '- Shot 1:', standalone HARD CUT between cuts, 【空间地理布局】, 中文开场闭门+镜尾全开
        bullet_shots = "Format: 8s, two shots.\nACTIVE REFERENCES:\n- @char_a: hero.\n- Shot 1: [0–4s] A.\n- Shot 2: [4–8s] B.\nAUDIO: No music."
        self.assertEqual(len(core.parse_timeline_shots(bullet_shots)), 2)
        hc_shots = "Format: 8s, two shots.\n[0–4s] A.\nHARD CUT\n[4–8s] B.\nAUDIO: No music."
        self.assertEqual(len(core.parse_timeline_shots(hc_shots)), 2)
        zh_geo_bracket = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：路板，不作为首帧。\n【空间地理布局】\n左侧：山坡、右侧：暗渠\n音频：无配乐。"
        self.assertEqual(len([x for x in vid.lint_prompt(zh_geo_bracket, check_ui_clutter=False, manifest=m_loc) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)
        zh_closed_tail_open = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：车门全开。\n分镜时间轴：\n- [0–4s] | 镜头1 | 47° | 开场时车门紧闭。 | 硬切\n- [4–8s] | 镜头2 | 47° | 镜尾车门全开。 | 镜尾\n音频：无配乐。"
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(zh_closed_tail_open, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})


        # 18. Round 7 Astra checks: [0-8s] followed by '3-4 students wait', '[1] @char_hero', parked+all_open+tail_closed
        implicit_students = "Format: 8s, single shot.\n[0–8s] The camera holds on a classroom.\n3-4 students wait by the door.\nAUDIO: No music."
        self.assertEqual(len(core.parse_timeline_shots(implicit_students)), 1)
        numbered_ref = "格式：8秒。\n参考素材：\n[1] @char_hero：角色三视图。\n音频：无配乐。"
        self.assertIn("F-REF-SCOPE", {x.code for x in vid.lint_prompt(numbered_ref, check_ui_clutter=False)})
        parked_all_open = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：车门全开。\n分镜时间轴：\n- [0–4s] | 镜头1 | 47° | 车辆熄火静停，车门全开。 | 硬切\n- [4–8s] | 镜头2 | 47° | 镜尾车门紧闭。 | 镜尾\n音频：无配乐。"
        self.assertNotIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(parked_all_open, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})


        # 19. Round 8 Astra checks: Shot 1: 0-5: overlap, '3-4 students wait | A bell rings.', Shot 1 unload + Shot 2 tail closed
        shot_colon_overlap = "Format: 8s, two shots.\nTIMELINE:\nShot 1: 0–5: A enters.\nShot 2: 4–8: A sits.\nAUDIO: No music."
        self.assertIn("F-CHRONO-GAP-OVERLAP", {x.code for x in vid.lint_prompt(shot_colon_overlap, check_ui_clutter=False)})
        pipe_students = "Format: 8s, single shot.\n[0–8s] Bell rings.\n3-4 students wait | A bell rings.\nAUDIO: No music."
        self.assertEqual(len(core.parse_timeline_shots(pipe_students)), 1)
        shot1_unload_shot2_close = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：首帧图，车门全开。\n分镜时间轴：\n- [0–4s] | 镜头1 | 47° | 工人从尾厢卸下行李。 | 硬切\n- [4–8s] | 镜头2 | 47° | 镜尾车门紧闭。 | 镜尾\n音频：无配乐。"
        self.assertNotIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(shot1_unload_shot2_close, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})


        # 20. Round 9 Astra checks: closed state in framing column caught; untimecoded Shot 1 unload + Shot 2 closed passes
        framing_closed = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：首帧图，车门全开。\n分镜时间轴：\n- [0–4s] | 镜头1 | 全景，开场车门紧闭 | 司机在门边等待。 | 硬切\n- [4–8s] | 镜头2 | 47° | 车门全开。 | 镜尾\n音频：无配乐。"
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(framing_closed, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})

        untimecoded_two = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：首帧图，车门全开。\n分镜时间轴：\nShot 1: 工人从尾厢卸下行李。\nShot 2: 车门紧闭，车辆驶离。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(untimecoded_two, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})


        # 21. Round 10/11 Astra checks: Shot 1 + blank line / framing + [0-4s], prose + HARD CUT + closed Shot 2 passes with 0 errors (incl no MULTISHOT-PARSE)
        bare_shot1_tc = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：首帧图，车门全开。\n分镜时间轴：\nShot 1: Wide shot\n\n[0–4s] 开场车门紧闭。\nShot 2:\n[4–8s] 车门全开。\n音频：无配乐。"
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(bare_shot1_tc, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})

        prose_hc_prose = "Format: 8s, two shots.\nACTIVE REFERENCES:\n- {{Node i-vehAll}}: first frame, all doors open.\nTIMELINE:\n工人从尾厢卸下行李。\nHARD CUT\n车门紧闭，车辆驶离。\nAUDIO: No music."
        hc_errs = [x for x in vid.lint_prompt(prose_hc_prose, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}}) if x.severity == "ERROR"]
        self.assertEqual(hc_errs, [])

        no_tl_hc = "Format: 8s, two shots.\nACTIVE REFERENCES:\n- {{Node i-vehAll}}: first frame, all doors open.\n工人从尾厢卸下行李。\nHARD CUT\n车门紧闭，车辆驶离。\nAUDIO: No music."
        self.assertNotIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(no_tl_hc, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})

        # 22. Round 12 Astra checks: trailing HARD CUT with empty 2nd shot fails; '# Location plates' comment in refs; '- 工人...' bullet before HARD CUT
        trailing_hc = "Format: 8s, two shots.\nTIMELINE:\n工人卸货。\nHARD CUT\nAUDIO: No music."
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(trailing_hc, check_ui_clutter=False)})

        ref_comment = "格式：8秒。\n参考素材：\n# Location plates\n- {{Node i-locA}}：山坡在左，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(ref_comment, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope"}})})

        bullet_no_tl_hc = "Format: 8s, two shots.\nACTIVE REFERENCES:\n- {{Node i-vehAll}}: first frame, all doors open.\n- 工人从尾厢卸下行李。\nHARD CUT\n- 车门紧闭，车辆驶离。\nAUDIO: No music."
        self.assertNotIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(bullet_no_tl_hc, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})


        # 23. Round 13 Astra checks: Format + HARD CUT without TIMELINE, HARD CUT + LIGHTING, indented ref continuation, '- 全景：开场车门紧闭'
        fmt_hc = "Format: 8s, two shots.\n工人卸货。\nHARD CUT\n车辆驶离。\nAUDIO: No music."
        self.assertNotIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fmt_hc, check_ui_clutter=False)})

        hc_then_light = "Format: 8s, two shots.\n工人卸货。\nHARD CUT\nLIGHTING: Soft daylight.\nAUDIO: No music."
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(hc_then_light, check_ui_clutter=False)})

        indented_ref = "格式：8秒。\n参考素材：\n- {{Node i-charA}}：主角。\n  仅继承服装与肤色。\n- {{Node i-locA}}：山坡在左，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(indented_ref, check_ui_clutter=False, manifest={"i-charA": {"verified_px": True}, "i-locA": {"verified_px": True, "terrain_right": "slope"}})})

        bullet_colon_shot1 = "Format: 8s, two shots.\nACTIVE REFERENCES:\n- {{Node i-vehAll}}: first frame, all doors open.\n- 全景：开场车门紧闭。\nHARD CUT\n- 车门全开。\nAUDIO: No music."
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(bullet_colon_shot1, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})


        # 24. Round 14 Astra checks: Format + closed prose + HARD CUT, multiline Format: + HARD CUT empty shot1, indented '用途：' in refs, prose with {{Node}} after refs
        fmt_closed_hc = "Format: 8s, two shots.\nACTIVE REFERENCES:\n- {{Node i-vehAll}}: all doors open.\n开场车门紧闭。\nHARD CUT\n车门全开。\nAUDIO: No music."
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(fmt_closed_hc, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})

        multiline_fmt_hc = "Format:\n8s, two shots.\nHARD CUT\n车辆驶离。\nAUDIO: No music."
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(multiline_fmt_hc, check_ui_clutter=False)})

        indented_yongtu = "格式：8秒。\n参考素材：\n- {{Node i-charA}}：主角。\n  用途：仅继承服装与肤色。\n- {{Node i-locA}}：山坡在左，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(indented_yongtu, check_ui_clutter=False, manifest={"i-charA": {"verified_px": True}, "i-locA": {"verified_px": True, "terrain_right": "slope"}})})

        prose_with_node = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：首帧图，车门全开。\n工人走近车辆 {{Node i-vehAll}}，车门紧闭。\nHARD CUT\n车辆驶离。\n音频：无配乐。"
        pw_codes = {x.code for x in vid.lint_prompt(prose_with_node, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})}
        self.assertNotIn("F-MULTISHOT-PARSE", pw_codes)
        self.assertIn("F-ASSET-STATE-CONFLICT", pw_codes)

        # 25. Round 15 Astra checks: bullet prose with inline {{Node}}, '2 students wait.', '2 seconds later', '30fps' / '帧率：30fps'
        bullet_prose_with_node = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：首帧图，车门全开。\n- 工人走近车辆 {{Node i-vehAll}}，车门紧闭。\nHARD CUT\n车辆驶离。\n音频：无配乐。"
        bpw_codes = {x.code for x in vid.lint_prompt(bullet_prose_with_node, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})}
        self.assertNotIn("F-MULTISHOT-PARSE", bpw_codes)
        self.assertIn("F-ASSET-STATE-CONFLICT", bpw_codes)

        fmt_2_students = "Format: 8s, two shots.\n2 students wait.\nHARD CUT\n车辆驶离。\nAUDIO: No music."
        self.assertNotIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fmt_2_students, check_ui_clutter=False)})

        fmt_2sec_later = "Format: 8s, two shots.\n2 seconds later, he leaves.\nHARD CUT\n车辆驶离。\nAUDIO: No music."
        self.assertNotIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fmt_2sec_later, check_ui_clutter=False)})

        fmt_30fps_empty = "Format: 8s, two shots.\n30fps\nHARD CUT\n车辆驶离。\nAUDIO: No music."
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fmt_30fps_empty, check_ui_clutter=False)})

        fmt_zh_fps_empty = "格式：\n8秒，双镜头。\n帧率：30fps\nHARD CUT\n车辆驶离。\n音频：无配乐。"
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fmt_zh_fps_empty, check_ui_clutter=False)})

        # 26. Round 16 Astra checks: labeled ref item, indented ref continuation, shot label + {{Node}}, 'Two-shot of...', 'Two shots ring out...', '30fps handheld...', combo spec line
        labeled_ref_loc = "格式：8秒。\n参考素材：\n- 地点底板：{{Node i-locA}}，山坡在左，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(labeled_ref_loc, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope"}})})

        indented_ref_loc = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山谷底板。\n  用途：山坡在左，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(indented_ref_loc, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope"}})})

        shot_label_with_node = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：首帧图，车门全开。\n- 全景：{{Node i-vehAll}}车门紧闭。\nHARD CUT\n车门全开。\n音频：无配乐。"
        sl_codes = {x.code for x in vid.lint_prompt(shot_label_with_node, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})}
        self.assertIn("F-ASSET-STATE-CONFLICT", sl_codes)
        self.assertNotIn("F-MULTISHOT-PARSE", sl_codes)

        fmt_two_shot_prose = "Format: 8s, two shots.\nTwo-shot of the driver and passenger as they exchange keys.\nHARD CUT\nClose-up of the keys.\nAUDIO: No music."
        self.assertNotIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fmt_two_shot_prose, check_ui_clutter=False)})

        fmt_two_shots_ring_out = "Format: 8s, two shots.\nTwo shots ring out in the alley.\nHARD CUT\nThe crowd scatters.\nAUDIO: No music."
        self.assertNotIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fmt_two_shots_ring_out, check_ui_clutter=False)})

        fmt_30fps_camera_prose = "Format: 8s, two shots.\n30fps handheld camera follows the runner.\nHARD CUT\nHe stops at the gate.\nAUDIO: No music."
        self.assertNotIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fmt_30fps_camera_prose, check_ui_clutter=False)})

        fmt_combo_spec_empty = "Format: 8s, two shots.\n30fps, 1080p, 16:9.\nHARD CUT\n车辆驶离。\nAUDIO: No music."
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fmt_combo_spec_empty, check_ui_clutter=False)})

        # 27. Round 17 Astra checks: prefix IDs (i-loc1 vs i-loc10), @Image 1 manifest key, 【全景】/俯拍： shot labels, indented REF-SCOPE exclude, fullwidth semicolon spec
        prefix_no_bleed = "格式：8秒。\n参考素材：\n- {{Node i-loc1}}：起点底板，不作为首帧。\n- {{Node i-loc10}}：山坡在左，不作为首帧。\n音频：无配乐。"
        m_prefix = {"i-loc1": {"verified_px": True, "terrain_right": "slope"}, "i-loc10": {"verified_px": True, "terrain_left": "slope"}}
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(prefix_no_bleed, check_ui_clutter=False, manifest=m_prefix)})

        spaced_img_prompt = "格式：8秒。\n参考素材：\n- @Image 1：山坡在左，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(spaced_img_prompt, check_ui_clutter=False, manifest={"@Image1": {"verified_px": True, "terrain_right": "slope"}})})
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(spaced_img_prompt, check_ui_clutter=False, manifest={"@Image 1": {"verified_px": True, "terrain_right": "slope"}})})

        for shot_lbl in ("- 【全景】{{Node i-vehAll}}车门紧闭。", "- 俯拍：{{Node i-vehAll}}车门紧闭。"):
            p_lbl = f"格式：8秒，双镜头。\n参考素材：\n- {{{{Node i-vehAll}}}}：首帧图，车门全开。\n{shot_lbl}\nHARD CUT\n车门全开。\n音频：无配乐。"
            lc = {x.code for x in vid.lint_prompt(p_lbl, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})}
            self.assertIn("F-ASSET-STATE-CONFLICT", lc)
            self.assertNotIn("F-MULTISHOT-PARSE", lc)

        indented_scope = "格式：8秒。\n参考素材：\n- @Image 1：角色三视图。\n  仅继承服装与肤色，排除棚拍灰底。\n音频：无配乐。"
        self.assertNotIn("F-REF-SCOPE", {x.code for x in vid.lint_prompt(indented_scope, check_ui_clutter=False)})

        fw_semicolon_spec = "Format: 8s, two shots.\n30fps；1080p；16:9。\nHARD CUT\n车辆驶离。\nAUDIO: No music."
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(fw_semicolon_spec, check_ui_clutter=False)})

        # 28. Round 18 Astra checks: secondary ref in note no bleed, secondary prop in note no drift, 车内全景： not ref, audio ref vs visual ref scope, 1080p @ 24fps
        sec_ref_note = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：与 {{Node i-locB}} 机位不同。\n  本图山坡在左，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        m_sec = {"i-locA": {"verified_px": True, "terrain_left": "slope"}, "i-locB": {"verified_px": True, "terrain_right": "slope"}}
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(sec_ref_note, check_ui_clutter=False, manifest=m_sec)})

        sec_prop_c1 = "格式：8秒。\n参考素材：\n- {{Node i-propA}}：与 {{Node i-propB}} 同场，保温杯。\n- {{Node i-propB}}：浴巾。\n音频：无配乐。"
        sec_prop_c2 = "格式：8秒。\n参考素材：\n- {{Node i-propB}}：浴巾。\n音频：无配乐。"
        self.assertNotIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", sec_prop_c1), ("C2", sec_prop_c2)], prefix="F")})

        cabin_wide_shot = "格式：8秒，双镜头。\n参考素材：\n- {{Node i-vehAll}}：首帧图，车门全开。\n- 车内全景：{{Node i-vehAll}}车门紧闭。\nHARD CUT\n车门全开。\n音频：无配乐。"
        cw_codes = {x.code for x in vid.lint_prompt(cabin_wide_shot, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})}
        self.assertIn("F-ASSET-STATE-CONFLICT", cw_codes)
        self.assertNotIn("F-MULTISHOT-PARSE", cw_codes)

        vis_with_audio_note = "格式：8秒。\n参考素材：\n- @Image 1：角色三视图，声线参见 {{Node a-voiceA}}。\n音频：无配乐。"
        self.assertIn("F-REF-SCOPE", {x.code for x in vid.lint_prompt(vis_with_audio_note, check_ui_clutter=False)})

        pure_audio_labeled = "格式：8秒。\n参考素材：\n- 声线：@Audio 1，角色声线。\n音频：无配乐。"
        self.assertNotIn("F-REF-SCOPE", {x.code for x in vid.lint_prompt(pure_audio_labeled, check_ui_clutter=False)})

        at_fps_spec = "Format: 8s, two shots.\n1080p @ 24fps\nHARD CUT\n车辆驶离。\nAUDIO: No music."
        self.assertIn("F-MULTISHOT-PARSE", {x.code for x in vid.lint_prompt(at_fps_spec, check_ui_clutter=False)})

        # 29. Round 19 Astra checks: bare Image 1: manifest, @Image 1 = {{Node i-propA}} alias order, foreign contrast note, Location reference plate:
        bare_img_manifest = "格式：8秒。\n参考素材：\n- Image 1: 山坡在左，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(bare_img_manifest, check_ui_clutter=False, manifest={"@Image1": {"verified_px": True, "terrain_right": "slope"}})})

        alias_c1 = "格式：8秒。\n参考素材：\n- @Image 1 = {{Node i-propA}}：保温杯。\n音频：无配乐。"
        alias_c2 = "格式：8秒。\n参考素材：\n- @Image 2 = {{Node i-propA}}：浴巾。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", alias_c1), ("C2", alias_c2)], prefix="F")})
        self.assertNotIn("F-ASSET-UNVERIFIED", {x.code for x in vid.lint_prompt(alias_c1, check_ui_clutter=False, manifest={"i-propA": {"verified_px": True}})})

        contrast_note = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：山坡在左，不作为首帧。\n  对照：{{Node i-locB}} 的山坡在右。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        m_con = {"i-locA": {"verified_px": True, "terrain_left": "slope"}, "i-locB": {"verified_px": True, "terrain_right": "slope"}}
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(contrast_note, check_ui_clutter=False, manifest=m_con)})

        en_two_qual = "Format: 8s.\nACTIVE REFERENCES:\n- Location reference plate: {{Node i-locA}}, 山坡在左，不作为首帧。\nAUDIO: No music."
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(en_two_qual, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope"}})})

        # 30. Round 20 Astra checks: same-sentence own conflict + foreign contrast, transitive alias chain + shared desc, bare Image 2 contrast, space before (...)
        same_sent_contrast = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：不作为首帧。\n  本图山坡在右，对照 {{Node i-locB}} 的山坡在右。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(same_sent_contrast, check_ui_clutter=False, manifest=m_con)})

        alias_chain = (
            "格式：8秒。\n参考素材：\n"
            "- @loc_road -> @Image 1\n"
            "- @Image 1 = {{Node i-locA}}\n"
            "- @Image 1：山坡在左，不作为首帧。\n音频：无配乐。"
        )
        ac_codes = {x.code for x in vid.lint_prompt(alias_chain, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope"}})}
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", ac_codes)
        self.assertNotIn("F-ASSET-UNVERIFIED", ac_codes)

        bare_contrast = (
            "格式：8秒。\n参考素材：\n"
            "- Image 1: 山坡在左，不作为首帧。\n  对照：Image 2 的山坡在右。\n"
            "- Image 2: 山坡在右，不作为首帧。\n音频：无配乐。"
        )
        m_bare = {"@Image1": {"verified_px": True, "terrain_left": "slope"}, "@Image2": {"verified_px": True, "terrain_right": "slope"}}
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(bare_contrast, check_ui_clutter=False, manifest=m_bare)})

        space_paren = "Format: 8s.\nACTIVE REFERENCES:\n- Location plate (North): {{Node i-locA}}, 山坡在左，不作为首帧。\nAUDIO: No music."
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(space_paren, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope"}})})

        # 31. Round 21 Astra checks: dual-ID clause & paren contrast, RHS bare Image alias, cross-clip stable alias drift, co-occur note not masking drift
        dual_ok = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：对照 {{Node i-locB}} 的山坡在右，而本图山坡在左，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dual_ok, check_ui_clutter=False, manifest=m_con)})

        paren_bad = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：不作为首帧。\n  本图山坡在右（与 {{Node i-locB}} 对照）。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(paren_bad, check_ui_clutter=False, manifest=m_con)})

        rhs_bare = "格式：8秒。\n参考素材：\n- {{Node i-locA}} = Image 1：山坡在左，不作为首帧。\n音频：无配乐。"
        rb_codes = {x.code for x in vid.lint_prompt(rhs_bare, check_ui_clutter=False, manifest={"Image 1": {"verified_px": True, "terrain_left": "slope"}})}
        self.assertNotIn("F-ASSET-UNVERIFIED", rb_codes)
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", rb_codes)

        s_c1 = "格式：8秒。\n参考素材：\n- @prop_anchor：保温杯。\n音频：无配乐。"
        s_c2 = "格式：8秒。\n参考素材：\n- @prop_anchor = {{Node i-p1}}\n音频：无配乐。"
        s_c3 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：浴巾。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", s_c1), ("C2", s_c2), ("C3", s_c3)], prefix="F")})

        pos_c1 = "格式：8秒。\n参考素材：\n- @Image 1 = {{Node i-cup}}：保温杯。\n音频：无配乐。"
        pos_c2 = "格式：8秒。\n参考素材：\n- @Image 1 = {{Node i-towel}}：浴巾。\n音频：无配乐。"
        self.assertNotIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", pos_c1), ("C2", pos_c2)], prefix="F")})

        co_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：保温杯，与 B 的浴巾同场。\n音频：无配乐。"
        co_c2 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：手机。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", co_c1), ("C2", co_c2)], prefix="F")})

        # 32. Round 22 Astra checks: conjunction contrast/co-occur, dual explicit ID with 且, label parenthetical preserved, cross-clip global self_ids in note
        conj_contrast = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：不作为首帧。\n  本图山坡在右并与 {{Node i-locB}} 对照。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(conj_contrast, check_ui_clutter=False, manifest=m_con)})

        co_conj_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：本物件是保温杯并与 B 的浴巾同框。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", co_conj_c1), ("C2", co_c2)], prefix="F")})

        dual_qie = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：{{Node i-locA}} 的山坡在左且 {{Node i-locB}} 的山坡在右。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dual_qie, check_ui_clutter=False, manifest=m_con)})

        lbl_paren_loc = "格式：8秒。\n参考素材：\n- 地点底板（山坡在右）：{{Node i-locA}}，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(lbl_paren_loc, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})

        lbl_p1 = "格式：8秒。\n参考素材：\n- 道具（保温杯）：{{Node i-p1}}\n音频：无配乐。"
        lbl_p2 = "格式：8秒。\n参考素材：\n- 道具（手机）：{{Node i-p1}}\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", lbl_p1), ("C2", lbl_p2)], prefix="F")})

        g_c1 = "格式：8秒。\n参考素材：\n- @prop_anchor\n  {{Node i-p1}} 在本镜为保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", g_c1), ("C2", s_c2), ("C3", s_c3)], prefix="F")})

        # 33. Round 23 Astra checks: 且 inside terrain clause, 当前 doesn't reset foreign, paren with self+foreign contrast, standalone 同框道具, global alias + per-clip @Image 1
        qie_same_clause = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡陡峭且位于道路右侧，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(qie_same_clause, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})

        dangqian_dual = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：{{Node i-locA}} 当前画面山坡在左且 {{Node i-locB}} 当前画面山坡在右。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dangqian_dual, check_ui_clutter=False, manifest=m_con)})

        paren_self_foreign = (
            "格式：8秒。\n参考素材：\n"
            "- 地点底板（本图山坡在右，与 {{Node i-locB}} 对照）：{{Node i-locA}}，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(paren_self_foreign, check_ui_clutter=False, manifest=m_con)})

        tk_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：本镜同框道具为保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", tk_c1), ("C2", co_c2)], prefix="F")})

        gi_c1 = "格式：8秒。\n参考素材：\n- @Image 1 = {{Node i-p1}}\n- @prop_anchor\n  备注：@Image 1 在本镜为保温杯。\n音频：无配乐。"
        gi_c2 = "格式：8秒。\n参考素材：\n- @prop_anchor = {{Node i-p1}}：浴巾。\n音频：无配乐。"
        gi_c2_unbound = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：浴巾。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", gi_c1), ("C2", gi_c2)], prefix="F")})
        self.assertNotIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", gi_c1), ("C2", gi_c2_unbound)], prefix="F")})

        # 34. Round 24 Astra checks: self_id mid terrain clause, mid-clause paren contrast, leading 与主演同框的道具是保温杯
        self_mid = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡位于 {{Node i-locA}} 的右侧，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(self_mid, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})

        mid_paren = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：本图山坡（与 {{Node i-locB}} 对照）位于道路右侧，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(mid_paren, check_ui_clutter=False, manifest=m_con)})

        lead_tk_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与主演同框的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", lead_tk_c1), ("C2", co_c2)], prefix="F")})

        # 35. Round 25 Astra checks: same-ID two terrain clauses with 且, trailing IDs, leading 同框 with {{Node i-actor}}
        same_id_qie = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：{{Node i-locA}} 的山坡在左且 {{Node i-locA}} 的水沟在右，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(same_id_qie, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})

        trailing_dual = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：山坡在左的是 {{Node i-locA}}，山坡在右的是 {{Node i-locB}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(trailing_dual, check_ui_clutter=False, manifest=m_con)})
        m_both_left = {"i-locA": {"verified_px": True, "terrain_left": "slope"}, "i-locB": {"verified_px": True, "terrain_left": "slope"}}
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(trailing_dual, check_ui_clutter=False, manifest=m_both_left)})

        actor_tk_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与 {{Node i-actor}} 同框的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", actor_tk_c1), ("C2", co_c2)], prefix="F")})

        # 36. Round 26 Astra checks: 山坡在左且水沟在右, 道路右侧是 {{Node i-locA}} 的山坡, 山坡在右并与 {{Node i-locB}} 对照, UUID actor ID
        qie_two_feats = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡在左且水沟在右，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(qie_two_feats, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})

        dir_then_id_terrain = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：道路右侧是 {{Node i-locA}} 的山坡，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dir_then_id_terrain, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})

        contrast_no_bentu = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：山坡在右并与 {{Node i-locB}} 对照，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(contrast_no_bentu, check_ui_clutter=False, manifest=m_con)})

        uuid_actor_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与 {{Node i-550e8400-e29b-41d4-a716-446655440000}} 同框的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", uuid_actor_c1), ("C2", co_c2)], prefix="F")})

        # 37. Round 27 Astra checks: 左侧是山坡且右侧是水沟, trailing ID compound 且 bounds both halves, 顿号-listed actors in 同框, long @char_ tag
        dir_first_qie = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：左侧是山坡且右侧是水沟，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dir_first_qie, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})

        trailing_compound = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：山坡在左且水沟在右的是 {{Node i-locA}}。\n音频：无配乐。"
        )
        m_comp = {
            "i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"},
            "i-locB": {"verified_px": True, "terrain_right": "slope", "terrain_left": "ditch"},
        }
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(trailing_compound, check_ui_clutter=False, manifest=m_comp)})

        dunhao_actors_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与 {{Node i-actorA}}、{{Node i-actorB}} 同框的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", dunhao_actors_c1), ("C2", co_c2)], prefix="F")})

        long_char_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与 @char_550e8400e29b41d4a716446655440000 同框的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", long_char_c1), ("C2", co_c2)], prefix="F")})

        # 38. Round 28 Astra checks: dual-ID qie+trailing, dunhao trailing, slope modifier bing+qie+ditch, 不是浴巾而是保温杯, double 同框
        dual_qie_tr = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：{{Node i-locA}} 的山坡在左且水沟在左的是 {{Node i-locB}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dual_qie_tr, check_ui_clutter=False, manifest=m_comp)})

        dunhao_tr = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：以左侧山坡、右侧水沟为特征的是 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dunhao_tr, check_ui_clutter=False, manifest=m_comp)})

        mod_bing_qie = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡在左并沿左岸延伸且水沟在右，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(mod_bing_qie, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})

        not_a_but_b_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：不是浴巾而是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", not_a_but_b_c1), ("C2", co_c2)], prefix="F")})

        dbl_tk_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与 {{Node i-actorA}} 同框的保温杯随后也与 {{Node i-actorB}} 同框。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", dbl_tk_c1), ("C2", co_c2)], prefix="F")})

        # 39. Round 29 Astra checks: dunhao backup plate no bleed, 本图+且+foreign, same-asset 2 IDs no false split, guardrail modifier no split, spaced Node & adj 而 in negation, 对照+同框 order
        dunhao_backup = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：山坡在右、备用底板是 {{Node i-locB}}，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dunhao_backup, check_ui_clutter=False, manifest=m_comp)})

        bentu_qie_foreign = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：本图山坡在左且水沟在左的是 {{Node i-locB}}，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(bentu_qie_foreign, check_ui_clutter=False, manifest=m_comp)})

        same_asset_two_ids = (
            "格式：8秒。\n参考素材：\n- @Image 1 = {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：山坡在左且水沟在右的是 {{Node i-locA}} 和 @Image 1。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(same_asset_two_ids, check_ui_clutter=False, manifest=m_comp)})

        guardrail_mod = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：左侧是山坡并沿山坡设有护栏且右侧是水沟，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(guardrail_mod, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})

        neg_spaced_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：不是 {{Node i-p2}} 的浴巾而是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", neg_spaced_c1), ("C2", co_c2)], prefix="F")})

        neg_adj_er_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：不是厚实而柔软的浴巾，而是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", neg_adj_er_c1), ("C2", co_c2)], prefix="F")})

        contrast_then_tk_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与 {{Node i-p2}} 对照的保温杯随后与 {{Node i-actorB}} 同框。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", contrast_then_tk_c1), ("C2", co_c2)], prefix="F")})

        # 40. Round 30 Astra checks: 3-item 顿号 shared predicate, role-noun backup plate no bleed, trailing 本图采用的, 左侧是山坡且右侧平坦并设有水沟, 对照图, 而改用
        dunhao_three = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：以左侧山坡、右侧水沟、中央木桥为特征的是 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dunhao_three, check_ui_clutter=False, manifest=m_comp)})

        role_backup_plate = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：山坡在右、左侧机位的备用底板是 {{Node i-locB}}，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(role_backup_plate, check_ui_clutter=False, manifest=m_comp)})

        trailing_bentu_caiyong = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：山坡在左且水沟在右的是本图采用的 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(trailing_bentu_caiyong, check_ui_clutter=False, manifest=m_comp)})

        flat_ditch = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：左侧是山坡且右侧平坦并设有水沟，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(flat_ditch, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})

        duizhaotu_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：对照图中的保温杯与主演同框。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", duizhaotu_c1), ("C2", co_c2)], prefix="F")})

        er_gaiyong_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：本镜并非沿用浴巾而改用保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", er_gaiyong_c1), ("C2", co_c2)], prefix="F")})

        # 41. Round 31 Astra checks: distant slope/ditch optimal pairing, dual same-feat, road dir isolation, 十米左右, 构图的是, 且+备用底板, 对照图 inside 同框, 而换新 before 而是
        distant_ok = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：左侧远处的山坡和右侧远处的水沟，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(distant_ok, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})
        self.assertEqual(len([x for x in vid.lint_prompt(distant_ok, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope", "terrain_left": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        dual_slope = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：左侧山坡与右侧山坡夹着道路，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(dual_slope, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})

        road_dir = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡和水沟都在右侧且左侧是公路，不作为首帧。\n音频：无配乐。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(road_dir, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})

        ten_m_approx = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：左侧有一座十米左右的山坡，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(ten_m_approx, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})

        goutu_pred = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：以左侧山坡、右侧水沟、中央木桥构图的是 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(goutu_pred, check_ui_clutter=False, manifest=m_comp)})

        qie_backup = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：山坡在右且左侧机位的备用底板是 {{Node i-locB}}，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(qie_backup, check_ui_clutter=False, manifest=m_comp)})

        duizhaotu_tk_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与对照图中的浴巾同框的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", duizhaotu_tk_c1), ("C2", co_c2)], prefix="F")})

        er_huanxin_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：不是因破损而换新的浴巾，而是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", er_huanxin_c1), ("C2", co_c2)], prefix="F")})

        # 42. Round 32 Astra checks: 9 slash items, 分别 parallel, 左右两侧 / 在左侧也在右侧, 底板是 vs 备用底板是, 2nd neg after comma, 不同颜色 inside 同框
        nine_slash = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：路面平坦 / 远景雪山 / 路牌清晰 / "
            "左侧水沟 / 右侧山坡 / 路肩湿润 / 弯道开阔 / 天空晴朗 / 左侧草坡，不作为首帧。\n音频：无配乐。"
        )
        self.assertEqual(len([x for x in vid.lint_prompt(nine_slash, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        fenbie_ok = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡和水沟分别位于左侧和右侧，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(fenbie_ok, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})
        self.assertEqual(len([x for x in vid.lint_prompt(fenbie_ok, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope", "terrain_left": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        for both_p in (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡分布在道路左右两侧，不作为首帧。\n音频：无配乐。",
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡在左侧也在右侧，不作为首帧。\n音频：无配乐。",
        ):
            self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(both_p, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})

        diban_shi = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：山坡在左且水沟在右的底板是 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(diban_shi, check_ui_clutter=False, manifest=m_comp)})

        two_qie_backup = (
            "格式：8秒。\n参考素材：\n"
            "- {{Node i-locA}}：山坡在左且水沟在左且备用底板是 {{Node i-locB}}，不作为首帧。\n"
            "- {{Node i-locB}}：山坡在右，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(two_qie_backup, check_ui_clutter=False, manifest=m_comp)})

        comma_neg_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：本镜并非沿用浴巾而改用保温杯，杯身不是红色而是蓝色。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", comma_neg_c1), ("C2", co_c2)], prefix="F")})

        butong_yanse_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与不同颜色的浴巾同框的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", butong_yanse_c1), ("C2", co_c2)], prefix="F")})

        # 43. Round 33 Astra checks: 9 arrow items monotone DP, 分别 with 、 and /, 指向右侧路牌, slash shared pred, attributive 的备用底板, 不同的浴巾
        nine_arrow_ok = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：左侧远处的山坡→右侧远处的水沟→"
            "路面平坦→远景雪山→路牌清晰→路肩湿润→弯道开阔→天空晴朗→左侧草坡，不作为首帧。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(nine_arrow_ok, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})
        nine_arrow_bad = nine_arrow_ok.replace("左侧远处的山坡→右侧远处的水沟", "右侧远处的山坡→左侧远处的水沟")
        self.assertEqual(len([x for x in vid.lint_prompt(nine_arrow_bad, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        for fb_sep in ("、", " / "):
            fb_p = f"格式：8秒。\n参考素材：\n- {{{{Node i-locA}}}}：山坡{fb_sep}水沟分别位于左侧{fb_sep}右侧，不作为首帧。\n音频：无配乐。"
            self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(fb_p, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})
            self.assertEqual(len([x for x in vid.lint_prompt(fb_p, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope", "terrain_left": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        sign_right = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：画面左侧的山坡上有一块指向右侧的路牌，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(sign_right, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})

        slash_shared = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：以左侧山坡 / 右侧水沟为特征的是 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(slash_shared, check_ui_clutter=False, manifest=m_comp)})

        attr_backup = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：山坡在左且水沟在右的备用底板是 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(attr_backup, check_ui_clutter=False, manifest=m_comp)})

        butongde_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与不同的浴巾同框的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", butongde_c1), ("C2", co_c2)], prefix="F")})

        # 44. Round 34 Astra checks: nested tight pairing, >8 unmatched DP, arrow feat->dir, gaze+terrain, comma-scoped 分别, pipe shared pred, backup framing pred, 与浴巾不同
        nested_p = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：右侧是紧邻左侧山坡的水沟，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(nested_p, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})
        self.assertEqual(len([x for x in vid.lint_prompt(nested_p, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope", "terrain_left": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        nine_dp_ok = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：路面平坦，左侧靠前位置是陡峭山坡同时右侧靠前位置是深水沟"
            "同时左侧远处位置是草坡同时右侧远处位置是暗渠同时左侧近处位置是路肩同时右侧近处位置是水沟"
            "同时左侧中段位置是山坡同时右侧中段位置是深沟同时左侧尽头位置是草坡，不作为首帧。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(nine_dp_ok, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})

        arrow_pair = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡→右侧 / 水沟→左侧，不作为首帧。\n音频：无配乐。"
        self.assertEqual(len([x for x in vid.lint_prompt(arrow_pair, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        gaze_terrain = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：司机望向画面右侧的山坡，不作为首帧。\n音频：无配乐。"
        self.assertEqual(len([x for x in vid.lint_prompt(gaze_terrain, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 1)

        comma_fenbie = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：左侧山坡、右侧路牌，司机和乘客分别下车，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(comma_fenbie, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})
        fenbie_sign = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：左侧山坡、右侧路牌分别清晰可见，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(fenbie_sign, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}})})

        pipe_shared = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：以左侧山坡 | 右侧水沟为特征的是 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(pipe_shared, check_ui_clutter=False, manifest=m_comp)})
        pipe_shared_bad = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：山坡在右 | 以左侧山坡 | 右侧水沟为特征的是 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(pipe_shared_bad, check_ui_clutter=False, manifest=m_comp)})

        backup_framing = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡在右且拍摄水沟特写的备用底板是 {{Node i-locB}}，不作为首帧。\n"
            "- {{Node i-locB}}：水沟在左，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(backup_framing, check_ui_clutter=False, manifest=m_comp)})

        butong_yujin_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与浴巾不同的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", butong_yujin_c1), ("C2", co_c2)], prefix="F")})
        butong_yujin_tok_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与浴巾不同的保温杯与 {{Node i-actorB}} 同框。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", butong_yujin_tok_c1), ("C2", co_c2)], prefix="F")})

        # 45. Round 35 Astra checks: adjective inside nested/gaze, prepositionNP 在右侧水沟的, mixed-object 分别, backup dir+feat framing, pipe 由木板桥, 与颜色不同的浴巾同框
        nested_adj = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：右侧是紧邻左侧低矮山坡的水沟，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(nested_adj, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})
        self.assertEqual(len([x for x in vid.lint_prompt(nested_adj, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope", "terrain_left": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        yingchen = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡在右侧水沟的映衬下占据画面左侧，不作为首帧。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(yingchen, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}})})
        self.assertEqual(len([x for x in vid.lint_prompt(yingchen, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_right": "slope", "terrain_left": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        gaze_adj = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：司机望向画面右侧的积雪山坡，不作为首帧。\n音频：无配乐。"
        self.assertEqual(len([x for x in vid.lint_prompt(gaze_adj, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 1)

        fenbie_mixed = "格式：8秒。\n参考素材：\n- {{Node i-locA}}：路牌、山坡、水沟分别位于右侧、右侧、左侧，不作为首帧。\n音频：无配乐。"
        self.assertEqual(len([x for x in vid.lint_prompt(fenbie_mixed, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "terrain_left": "slope", "terrain_right": "ditch"}}) if x.code == "F-ASSET-ORIENTATION-MISMATCH"]), 2)

        backup_dir_feat = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山坡在右且拍摄左侧水沟特写的备用底板是 {{Node i-locB}}，不作为首帧。\n"
            "- {{Node i-locB}}：水沟在左，不作为首帧。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(backup_dir_feat, check_ui_clutter=False, manifest=m_comp)})

        pipe_bridge = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：不作为首帧。\n- {{Node i-locB}}：不作为首帧。\n"
            "空间布局：以左侧山坡 | 由木板搭成的桥 | 右侧水沟为特征的是 {{Node i-locA}}。\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(pipe_bridge, check_ui_clutter=False, manifest=m_comp)})

        yanse_butong_c1 = "格式：8秒。\n参考素材：\n- {{Node i-p1}}：与颜色不同的浴巾同框的道具是保温杯。\n音频：无配乐。"
        self.assertIn("F-INTERCLIP-PROP-ROLE-DRIFT", {x.code for x in core.lint_sequence([("C1", yanse_butong_c1), ("C2", co_c2)], prefix="F")})

        # 46. Convergence engineering fixes (V3.3 all_open unlock, @int_* manifest, timed-shot terrain, null/bad manifest CLI, strict timeline bounds, non-text fence, Seedance/non-timecoded mixed scale, MAGI-2 alias quota dedup, non-adjacent tilt flip)
        v33_open_unlock = (
            "格式：16秒。\n参考素材：\n- {{Node i-vehAll}}：车门全开空间总览。\n"
            "空间方位与轴线锁定：\n- 大G熄火静停于前景右侧碎石位，严守180度轴线。\n"
            "分镜时间轴：\n- [00.0–08.5s] | 镜头1 | 63° | 按钥匙双闪解锁并拉开左前主驾车门 | 8.5s硬切\n"
            "- [08.5–16.0s] | 镜头2 | 47° | 抚平脚垫白毛巾 | 镜尾\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(v33_open_unlock, check_ui_clutter=False, manifest={"i-vehAll": {"verified_px": True, "portal_state": "all_open"}})})

        int_tag_p = "格式：8秒。\n参考素材：\n- @int_wuling_cab_v3：座舱参考。\n音频：无配乐。"
        self.assertIn("F-ASSET-DEFECTIVE", {x.code for x in vid.lint_prompt(int_tag_p, check_ui_clutter=False, manifest={"@int_wuling_cab_v3": {"verified_px": True, "cab_geom_valid": False}})})
        self.assertIn("F-ASSET-DEFECTIVE", {x.code for x in vid.lint_prompt(int_tag_p, check_ui_clutter=False, manifest={"int_wuling_cab_v3": {"verified_px": True, "cab_geom_valid": False}})})

        timed_terrain = (
            "格式：8秒。\n参考素材：\n- {{Node i-locA}}：山谷底板，不作为首帧。\n"
            "分镜时间轴：\n- [00.0–08.0s] | 镜头1 | 63° | {{Node i-locA}} 画面左侧水沟清晰可见 | 镜尾\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(timed_terrain, check_ui_clutter=False, manifest={"i-locA": {"verified_px": True, "camera_dir": "+Z", "terrain_right": "ditch"}})})

        tl_short = CLEAN_MULTISHOT_PROMPT.replace("08.0–16.0s", "08.0–15.6s")
        self.assertIn("F-CHRONO-GAP-OVERLAP", {x.code for x in vid.lint_prompt(tl_short, check_ui_clutter=False) if x.severity == "ERROR"})
        tl_late_start = CLEAN_MULTISHOT_PROMPT.replace("00.0–08.0s", "02.0–08.0s")
        self.assertIn("F-CHRONO-GAP-OVERLAP", {x.code for x in vid.lint_prompt(tl_late_start, check_ui_clutter=False) if x.severity == "ERROR"})

        self.assertIn("S25-MIXED-SHOT-SCALE", {x.code for x in s25.lint("8s. phone macro, pull out to wide. No music.", mode="t2v")})

        shot_no_tc = "Format: 8s, two shots.\nShot 1: phone macro, pull out to wide.\nShot 2: medium shot.\nAUDIO: No music."
        self.assertIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(shot_no_tc, check_ui_clutter=False)})

        seven_aliased = (
            "格式：8秒。\n参考素材：\n"
            + "\n".join(f"- {{{{Node i-r{k}}}}} (@Image {k})：参考，排除灰底。" for k in range(1, 8))
            + "\n分镜时间轴：\n- [00.0–08.0s] | 镜头1 | 47° | @Image 1 与 @Image 2 对话 | 镜尾\n音频：无配乐。"
        )
        self.assertNotIn("M2-OMNI-QUOTA-EXCEEDED", {x.code for x in m2.lint_magi2_prompt(seven_aliased)})

        tilt_m = {
            "i-vR": {"verified_px": True, "tilt_low_side": "right_low"},
            "i-vL": {"verified_px": True, "tilt_low_side": "left_low"},
            "i-ok": {"verified_px": True},
        }
        c_r = "格式：8秒。\n参考素材：\n- {{Node i-vR}}：右倾。\n音频：无配乐。"
        c_mid = "格式：8秒。\n参考素材：\n- {{Node i-ok}}：室内。\n音频：无配乐。"
        c_l = "格式：8秒。\n参考素材：\n- {{Node i-vL}}：左倾。\n音频：无配乐。"
        self.assertNotIn("M2-INTERCLIP-TILT-FLIP", {x.code for x in core.lint_sequence([("A", c_r), ("B", c_mid), ("C", c_l)], manifest=tilt_m, prefix="M2")})
        self.assertIn("M2-INTERCLIP-TILT-FLIP", {x.code for x in core.lint_sequence([("A", c_r), ("C", c_l)], manifest=tilt_m, prefix="M2")})

        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            sb_md = td_p / "sb.md"
            sb_md.write_text(
                "### A\n```text\n格式：8秒。\n音频：无配乐。\n```\n"
                "### Run card\n```json\n{\"ok\": true}\n```\nNo music.\n"
                "### B\n```text\n格式：8秒。\n人物走动。\n```\n",
                encoding="utf-8",
            )
            extracted = core.extract_storyboard_prompts(sb_md)
            self.assertEqual([lbl for lbl, _ in extracted], ["A", "B"])
            self.assertIn("F-AUDIO-UNBOUNDED", {x.code for x in vid.lint_prompt(extracted[1][1], check_ui_clutter=False)})

            bad_mf = td_p / "null_manifest.json"
            bad_mf.write_text("null", encoding="utf-8")
            p_file = td_p / "p.txt"
            p_file.write_text("格式：8秒。\n音频：无配乐。\n", encoding="utf-8")
            res_null = subprocess.run(
                [sys.executable, str(_CINEMA_DIR / "lint_video_prompt.py"), "--json", "--file", str(p_file), "--manifest", str(bad_mf)],
                capture_output=True, text=True,
            )
            self.assertEqual(res_null.returncode, 1)
            self.assertFalse(json.loads(res_null.stdout)["ok"])

            # Empty closed ```text fence must raise ValueError / fail CLI
            empty_sb = td_p / "empty_sb.md"
            empty_sb.write_text("### EP1-S01-C1\n```text\n格式：8秒。\n音频：无配乐。\n```\n### EP1-S01-C2\n```text\n```\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                core.extract_storyboard_prompts(empty_sb)

        # Camera-line / multi-line Shot 1 mixed scale + cross-scene tilt separation
        cam_mixed = "Format: 8s.\nCamera: Phone macro, pull out to wide.\nAUDIO: No music."
        self.assertIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(cam_mixed, check_ui_clutter=False)})
        cam_explicit_hardcut = "格式：8秒，双镜头。\n摄影机：镜头1为车内中景，硬切后接镜头2的手机特写。\n分镜时间轴：\n- [00.0–04.0s] | 镜头1 | 47° | 车内中景对话 | 4.0s硬切\n- [04.0–08.0s] | 镜头2 | 35° | 手机特写界面 | 镜尾\n音频：无配乐。"
        self.assertNotIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(cam_explicit_hardcut, check_ui_clutter=False)})
        self.assertNotIn("S25-MIXED-SHOT-SCALE", {x.code for x in s25.lint(cam_explicit_hardcut, mode="t2v")})
        both_note_and_bad = cam_explicit_hardcut.replace("手机特写界面", "中景接手机微距")
        self.assertIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(both_note_and_bad, check_ui_clutter=False)})
        self.assertIn("S25-MIXED-SHOT-SCALE", {x.code for x in s25.lint(both_note_and_bad, mode="t2v")})
        same_line_two_sent = "格式：8秒。\n摄影机：镜头2车内中景，硬切至镜头3。镜头3中景接手机微距。\n音频：无配乐。"
        self.assertIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(same_line_two_sent, check_ui_clutter=False)})
        self.assertIn("S25-MIXED-SHOT-SCALE", {x.code for x in s25.lint(same_line_two_sent, mode="t2v")})
        semi_mixed = "格式：8秒。\n分镜时间轴：\n- [00.0–08.0s] | 镜头1 | 47° | 手机微距；稳拉至中景 | 镜尾\n音频：无配乐。"
        self.assertIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(semi_mixed, check_ui_clutter=False)})
        self.assertIn("S25-MIXED-SHOT-SCALE", {x.code for x in s25.lint(semi_mixed, mode="t2v")})
        dest_mixed = "格式：8秒，双镜头。\n分镜时间轴：\n- [00.0–04.0s] | 镜头1 | 47° | 车内中景 | 4.0s硬切\n- [04.0–08.0s] | 镜头2 | 从镜头1车内中景硬切至镜头2：中景接手机微距 | 人物看手机 | 镜尾\n音频：无配乐。"
        self.assertIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(dest_mixed, check_ui_clutter=False)})
        self.assertIn("S25-MIXED-SHOT-SCALE", {x.code for x in s25.lint(dest_mixed, mode="t2v")})
        cut_then_mixed = "格式：8秒。\n分镜时间轴：\n- [00.0–08.0s] | 镜头2 | 硬切镜头2，手机微距稳拉至中景，镜头3切回矮墙外 | 人物动作 | 镜尾\n音频：无配乐。"
        self.assertIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(cut_then_mixed, check_ui_clutter=False)})
        self.assertIn("S25-MIXED-SHOT-SCALE", {x.code for x in s25.lint(cut_then_mixed, mode="t2v")})
        en_hardcut_ok = "Format: 8s.\nCamera: Medium shot, hard cut to phone macro.\nAUDIO: No music."
        self.assertNotIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(en_hardcut_ok, check_ui_clutter=False)})
        self.assertNotIn("S25-MIXED-SHOT-SCALE", {x.code for x in s25.lint(en_hardcut_ok, mode="t2v")})
        self.assertNotIn("M2-INTERCLIP-TILT-FLIP", {x.code for x in core.lint_sequence([("EP1-S01-C1", c_r), ("EP1-S02-C1", c_l)], manifest=tilt_m, prefix="M2")})

        # 47. Cross-genre generality & session b8d76e8d checks (negated cuts, multi-range audio, scoped Law B, depicted_state, scale_sheet spoiler, landmark_left/right, MICRO-TIMECODE-SPAM, adaptive PATCH-BLOAT)
        for neg_cut in (
            "Format: 8s.\nCamera: Phone macro, no hard cut, pull out to wide.\nAUDIO: No music.",
            "格式：8秒。\n摄影机：手机微距，无硬切，稳拉至中景。\n音频：无配乐。",
        ):
            self.assertIn("F-MIXED-SHOT-SCALE", {x.code for x in vid.lint_prompt(neg_cut, check_ui_clutter=False)})
            self.assertIn("M2-MIXED-SHOT-SCALE", {x.code for x in m2.lint_magi2_prompt(neg_cut)})
            self.assertIn("S25-MIXED-SHOT-SCALE", {x.code for x in s25.lint(neg_cut, mode="t2v")})

        multi_au = "格式：26秒。\n音频：\n- 闭口锁：00.0–19.2s 及 24.6–26.0s 画面中人物嘴唇保持完全闭合不动。\n- 配乐：无配乐。"
        self.assertNotIn("F-CHRONO-AV-SYNC", {x.code for x in vid.lint_prompt(multi_au, check_ui_clutter=False)})
        self.assertNotIn("M2-CHRONO-AUDIO-RANGE", {x.code for x in m2.lint_magi2_prompt(multi_au)})

        scoped_lawb_p = (
            "格式：16秒，双镜头。\n参考素材：\n"
            "- {{Node i-locMain}}：书斋主视，不作首帧。\n"
            "- {{Node i-locRev}}：书斋北向南回望南门，不作首帧。\n"
            "分镜时间轴：\n- [00.0–08.0s] | 镜头1 | 北向南回望推开南门 | 8.0s硬切\n"
            "- [08.0–16.0s] | 镜头2 | 主视书案前研墨 | 镜尾\n音频：无配乐。"
        )
        m_dual_room = {
            "i-locMain": {"verified_px": True, "role": "location_plate", "camera_dir": "+Z", "landmark_left": ["西屏风", "屏风"], "landmark_right": ["东排窗", "高窗"]},
            "i-locRev": {"verified_px": True, "role": "location_plate", "camera_dir": "-Z"},
        }
        self.assertNotIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(scoped_lawb_p, check_ui_clutter=False, manifest=m_dual_room)})
        bad_lm_p = scoped_lawb_p + "\n空间布局：{{Node i-locMain}} 画右西屏风清晰可见。"
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(bad_lm_p, check_ui_clutter=False, manifest=m_dual_room)})

        m_state_spoiler = {
            "i-tray": {"verified_px": True, "role": "prop", "depicted_state": "loaded_tray", "conflicts_with_text": [r"托盘已留空"]},
            "i-scale": {"verified_px": True, "role": "scale_sheet", "contains_objects": ["私印", "泥屑", "阴模"]},
        }
        spoiler_p = (
            "格式：16秒。\n参考素材：\n- {{Node i-tray}}：漆盘。\n- {{Node i-scale}}：微距比例尺。\n"
            "分镜时间轴：\n- [00.0–16.0s] | 镜头1 | 47° | 托盘已留空，桌上摆着私印与泥屑 | 镜尾\n音频：无配乐。"
        )
        sp_codes = {x.code for x in vid.lint_prompt(spoiler_p, check_ui_clutter=False, manifest=m_state_spoiler)}
        self.assertIn("F-ASSET-STATE-CONFLICT", sp_codes)
        self.assertIn("F-ASSET-SPOILER-LEAK", sp_codes)
        self.assertNotIn("F-ASSET-SPOILER-LEAK", {x.code for x in vid.lint_prompt(spoiler_p.replace("泥屑", "泥屑与阴模"), check_ui_clutter=False, manifest=m_state_spoiler)})

        spam_p = (
            "格式：20秒。\n分镜时间轴：\n"
            "- [00.0–10.0s] | 镜头1 | 47° | 00.5s 抬眼，01.2s 抿唇，02.0s 转头，03.1s 伸手，04.0s 停顿，05.2s 开口，06.5s 回眸，08.1s 微颔 | 10.0s硬切\n"
            "- [10.0–20.0s] | 镜头2 | 47° | 10.4s 落座，11.8s 展纸，13.2s 提笔，14.9s 蘸墨，16.5s 落款，17.8s 收笔，18.5s 抬头，19.2s 闭口 | 镜尾\n"
            "音频：无配乐。"
        )
        self.assertIn("F-MICRO-TIMECODE-SPAM", {x.code for x in vid.lint_prompt(spam_p, check_ui_clutter=False)})

        long_notc = "格式：26秒。\n" + "\n".join(f"- 镜头{k} | 47° | 动作细节" for k in range(1, 7)) + "\n" + ("中" * 2400) + "\n音频：无配乐。"
        self.assertNotIn("F-PATCH-BLOAT", {x.code for x in vid.lint_prompt(long_notc, check_ui_clutter=False)})

        # Alias with '名称｜@tag', non-vehicle 祠堂后排近景, opening-only state vs ending, spoiler intersection, same-shot Law B mix
        named_alias_p = "格式：8秒。\n参考素材：\n- @Image 1（主角｜@char_hero_v1）：人物。\n音频：无配乐。"
        self.assertNotIn("F-ASSET-UNVERIFIED", {x.code for x in vid.lint_prompt(named_alias_p, check_ui_clutter=False, manifest={"@char_hero_v1": {"verified_px": True}})})

        hall_rear = "格式：8秒，双镜头。\n分镜时间轴：\n- [00.0–04.0s] | 镜头1 | 祠堂后排近景 | 人物抬头 | 4.0s硬切\n- [04.0–08.0s] | 镜头2 | 全景 | 人物转身 | 镜尾\n音频：无配乐。"
        self.assertNotIn("F-SPATIAL-ROW-COLLAPSE", {x.code for x in vid.lint_prompt(hall_rear, check_ui_clutter=False)})

        ending_empty_tray = (
            "格式：16秒，双镜头。\n参考素材：\n- {{Node i-tray}}：托盘。\n"
            "分镜时间轴：\n- [00.0–08.0s] | 镜头1 | 47° | 托盘盛满三物 | 8.0s硬切\n"
            "- [08.0–16.0s] | 镜头2 | 47° | 仆妇取走后托盘已留空 | 镜尾\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(ending_empty_tray, check_ui_clutter=False, manifest={"i-tray": {"verified_px": True, "role": "prop", "depicted_state": "loaded_tray", "conflicts_with_text": [r"托盘已留空"]}})})

        m_safe_crop = {"i-scale": {"verified_px": True, "role": "scale_sheet", "contains_objects": ["私印", "泥屑"], "forbidden_objects": ["阴模"]}}
        self.assertNotIn("F-ASSET-SPOILER-LEAK", {x.code for x in vid.lint_prompt("格式：8秒。\n参考素材：\n- {{Node i-scale}}：比例尺。\n音频：无配乐。", check_ui_clutter=False, manifest=m_safe_crop)})

        same_shot_mix = (
            "格式：16秒，双镜头。\n参考素材：\n- @Image 2（主视｜{{Node i-locMain}}）：主视。\n- @Image 3（回望｜{{Node i-locRev}}）：回望。\n"
            "分镜时间轴：\n- [00.0–08.0s] | 镜头1 | 书斋对峙\n  @Image 2 与 @Image 3 同框回望 | 8.0s硬切\n"
            "- [08.0–16.0s] | 镜头2 | 书案前 | 镜尾\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(same_shot_mix, check_ui_clutter=False, manifest=m_dual_room)})

        m_forb_empty = {"i-scale": {"verified_px": True, "role": "scale_sheet", "contains_objects": ["私印", "泥屑"], "forbidden_objects": []}}
        self.assertNotIn("F-ASSET-SPOILER-LEAK", {x.code for x in vid.lint_prompt("格式：8秒。\n参考素材：\n- {{Node i-scale}}：比例尺。\n音频：无配乐。", check_ui_clutter=False, manifest=m_forb_empty)})

        # -Z reverse landmark word-order check, actor '回望书案' not waiving Law B, '镜尾' opening-state boundary
        rev_bad_lm = (
            "格式：16秒，双镜头。\n参考素材：\n- {{Node i-locRev}}：回望底板，不作首帧。\n"
            "空间布局：回望轴（东排窗居画右、西折屏居画右）。\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(rev_bad_lm, check_ui_clutter=False, manifest={"i-locRev": {"verified_px": True, "role": "location_plate", "camera_dir": "-Z", "landmark_left": ["东排窗"], "landmark_right": ["西折屏"]}})})

        actor_gaze_lawb = (
            "格式：16秒，双镜头。\n参考素材：\n- @Image 2（{{Node i-locMain}}）：主视，不作首帧。\n- @Image 3（{{Node i-locRev}}）：回望，不作首帧。\n"
            "分镜时间轴：\n- [00.0–08.0s] | 镜头1 | @Image 2 沈令仪回望书案 | 8.0s硬切\n- [08.0–16.0s] | 镜头2 | @Image 2 书案前 | 镜尾\n音频：无配乐。"
        )
        self.assertIn("F-ASSET-ORIENTATION-MISMATCH", {x.code for x in vid.lint_prompt(actor_gaze_lawb, check_ui_clutter=False, manifest=m_dual_room)})

        tail_empty_tray = (
            "格式：8秒。\n参考素材：\n- {{Node i-tray}}：托盘。\n"
            "分镜时间轴：\n- [00.0–08.0s] | 镜头1 | 47° | 托盘盛满三物，镜尾托盘已留空 | 镜尾\n音频：无配乐。"
        )
        self.assertNotIn("F-ASSET-STATE-CONFLICT", {x.code for x in vid.lint_prompt(tail_empty_tray, check_ui_clutter=False, manifest={"i-tray": {"verified_px": True, "role": "prop", "depicted_state": "loaded_tray", "conflicts_with_text": [r"托盘已留空"]}})})


if __name__ == "__main__":
    unittest.main(verbosity=2)
