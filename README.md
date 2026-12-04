# ai-video-creation-skills

面向跨 Agent 生态的**专业 AI 影视视频创作 Skill 集合库**，沉淀基于工业级制作档案与模型官方架构验证的视频提示词工程、参考资产依赖管理、分镜调度与故障诊断标准。

---

## 包含 Skill 一览

| Skill 名称 | 定位与适用场景 | 核心能力 | 调研依据 |
|---|---|---|---|
| **[`cinema-ai-video-prompt-director`](./.agents/skills/cinema-ai-video-prompt-director/SKILL.md)** | **跨模型电影级导演 & 参考依赖引擎**<br>覆盖 Seedance 2.0、Kling 3.0/Omni、Veo 3、Sora 2、Runway Gen-4、Wan 2.2/2.5、Vidu；Seedance 2.5 与 MAGI-2 的深度编译交由同库专属 Skill | • **9 大核心影视范式优先**（物理常识、启态→枢纽态→终态运动法则、手持道具恒存、动作/台词强目标性与**说听双向在场基线**、**克制偏心角膜微反光防科幻发光眼 `F-SCIFI-EYES`**、光影融合反P图）<br>• **先分镜拆解后圣经（5 步闭环）+ 7 列服化道顺场拆戏表**（100% `@TAG ↔ Shot ID` 双向覆盖、UI `BEFORE→ACTION→AFTER` 状态机、紧凑分类明细表 + `Referenced By Shots` + 表下同位 `carousel`、默认首选 `Seedream 5.5` 生图与修图、外置伴生提示词库解耦）；**全局统一画风与时代制式锁（Global Style DNA + `@style_anchor` 级联 + 线索物证色质 DAG）**；**Stage 2.5 三维原图质检**（含 **`F-ASSET-HEAD-ON-FRONT` + Layer 3D 无头裁剪**、**`F-ASSET-STYLE-DRIFT`**、**`F-ASSET-ANACHRONISM`**、`F-ASSET-BREAKDOWN-GAP`、`F-ASSET-EMPTY-PROP`、**`F-ASSET-TOY-MINIATURE`** 与 **`F-ASSET-ORIENTATION-FLIP`**）及 Seed Audio 1.5 音色铸造<br>• **Stage 3.5 七轴 X-Sheet 时序与空间几何门禁**（支持单镜与 10–30s 精密多镜硬切、**5 层空间几何/三态方向矢量与 `L0–L3`（含可选白模）分级锁定**、双坐标迎面翻转、**图锁几何/字演动作防空间过载**、子分镜时长物理粗算与语速自动校验、FOV 光学树）<br>• 20 点门禁、**8 维全新全量盲审协议（含导演常识终审）**与零依赖 Python 预检器（含 `S10: F-SPATIAL-OVERLOAD`） | [《Hell Grind》长片画布与工程档案调研](./research/hell-grind-canvas-research-report.md) |
| **[`magi2-prompt-optimizer`](./.agents/skills/magi2-prompt-optimizer/SKILL.md)** | **Sand.ai MAGI-2（480B）专属架构师**<br>专精 MAGI-2 T2V / I2V / 首尾帧 / 20 素材全能参考 / 4–30s 精密分镜与多镜硬切 | • 锁定 `1080p @ 25fps`、6 组像素规格与对齐税规避（一致性优先不吝惜参考图数量）<br>• **7 轴 X-Sheet 时序与空间几何门禁** + 多镜硬切（10–30s）、双坐标迎面翻转、三态方向链、全尺度比例、**防空间过载与动势起势/全员在场/倾角延续法则**、`1.5–2.2s` UI 闪过、子分镜时长物理粗算与语速自动校验<br>• 4 层声场与画外音留白、手持道具恒存与因果反应、光影融合与**克制偏心角膜微反光（`F-SCIFI-EYES`）**、反否定词堆砌<br>• 14 点自检、**8 维全新全量盲审协议**与 MAGI-2 专属 Python 时序/空间/尺寸/防过载预检器（含 10 项空间/尺寸/拓扑与防过载预检 `S10: M2-SPATIAL-OVERLOAD`） | [MAGI-2 提示词工程调研](./research/magi2-prompt-engineering-research.md) |
| **[`seedance-2-5-director`](./.agents/skills/seedance-2-5-director/SKILL.md)** | **Seedance 2.5 专属导演 & 编译器**<br>专精四模式路由、15–30s 多镜头、50 素材全能参考、Extend 延长链、v2v 与三种提示词方言 | • `t2v` / `omni_reference` / `video_edit` / `video_extension` 路由与计费陷阱<br>• **Stage 2.5 原图质检**、**7 轴 X-Sheet 时序与空间几何零歧义门禁**、保真度分级、`@video1` 尾帧衔接契约、按任务拆镜<br>• 默认散文 `AUDIO`，可选 JSON 与 Dreamina 括号语法（拦截 `(no music)` 陷阱）<br>• 12 点自检与 Seedance 2.5 专属 Python 预检器 | [Higgsfield Top-10 Seedance 2.5 公开电影实证调研](./research/seedance-2-5-top10-higgsfield-research.md) |

---

## 仓库目录结构

```text
ai-video-creation-skills/
├── LICENSE
├── README.md
├── research/
│   ├── hell-grind-canvas-research-report.md            # 《Hell Grind》公开画布与工程档案调研
│   ├── magi2-prompt-engineering-research.md            # Sand.ai MAGI-2 模型架构与 T1/T2/T3 调研
│   └── seedance-2-5-top10-higgsfield-research.md       # Higgsfield Top-10 Seedance 2.5 公开电影实证调研
└── .agents/
    └── skills/
        ├── cinema-ai-video-prompt-director/            # 跨模型通用导演 & 参考依赖 Skill
        │   ├── SKILL.md
        │   ├── references/
        │   ├── templates/
        │   └── scripts/lint_video_prompt.py
        ├── magi2-prompt-optimizer/                     # Sand.ai MAGI-2 专属优化 Skill
        │   ├── SKILL.md
        │   ├── references/
        │   ├── templates/
        │   └── scripts/lint_magi2_prompt.py
        └── seedance-2-5-director/                      # Seedance 2.5 专属导演 & 编译器 Skill
            ├── SKILL.md
            ├── references/
            ├── templates/
            └── scripts/lint_seedance25_prompt.py
```

---

## 安装与跨 Agent 接入

所有 Skill 均遵循标准 `SKILL.md` 与渐进式披露（Progressive Disclosure）结构，零外部依赖，可整库安装或按需复制单个 Skill 目录。

```bash
git clone https://github.com/lawrencezcc/ai-video-creation-skills.git
cd ai-video-creation-skills
```

### 整库安装（全部 Skill）
- **Antigravity（全局）**：
  ```bash
  mkdir -p ~/.gemini/config/skills
  cp -R .agents/skills/* ~/.gemini/config/skills/
  ```
- **Claude Code / Claude Desktop（全局）**：
  ```bash
  mkdir -p ~/.claude/skills
  cp -R .agents/skills/* ~/.claude/skills/
  ```
- **OpenAI Codex（全局）**：
  ```bash
  mkdir -p ~/.codex/skills
  cp -R .agents/skills/* ~/.codex/skills/
  ```

### 按需集成（项目级 / 其他客户端）
- **项目级部署**：将 `.agents/skills/<skill-name>/` 复制到目标项目的 `.agents/skills/`（Antigravity）或 `.claude/skills/`（Claude Code）。
- **Cursor / Windsurf**：在 `.cursor/rules/` 或 `.windsurf/rules/` 中引入对应 Skill 的 `SKILL.md` 及 `references/` 目录。
- **ChatGPT / Claude Projects**：将目标 `SKILL.md` 写入 Custom Instructions，并上传对应 `references/` 与 `templates/` 文件作为知识库。

---

## 本地预检 CLI（可选）

每个 Skill 均自带零依赖 Python 3 预检脚本，可在调用生成接口前做静态规则校验（支持 `--json` 输出）：

```bash
# 校验跨模型通用导演提示词
python3 .agents/skills/cinema-ai-video-prompt-director/scripts/lint_video_prompt.py --file path/to/prompt.txt

# 校验 MAGI-2 专属提示词
python3 .agents/skills/magi2-prompt-optimizer/scripts/lint_magi2_prompt.py --file path/to/magi2_prompt.txt

# 校验 Seedance 2.5 提示词与运行参数（四模式 / 时长 / 分辨率 / 素材预算 / 音频语法）
python3 .agents/skills/seedance-2-5-director/scripts/lint_seedance25_prompt.py \
  --file path/to/seedance25_prompt.txt --mode omni_reference --duration 24 --resolution 720p
```

- 退出码 `0`：无阻塞性 `ERROR`。
- 退出码 `1`：存在 `ERROR` 级规则冲突或参数越界，输出附带证据片段与单变量修复建议。

---

## 开源协议与致谢

- 本仓库所有原创 Skill 文档、参考手册、模板、示例与脚本采用 [MIT License](./LICENSE) 开源。
- `cinema-ai-video-prompt-director` 方法论部分受 Higgsfield Studio 开源项目 [*Hell Grind*](https://higgsfield.ai/@higgsfield.studio/projects/hell-grind)（适用 `OWL-P-NL-1.0`）公开制作实践启发；`magi2-prompt-optimizer` 参考了 [Sand.ai 官方发布与 `MAGI-2-preview` 开源仓库](https://github.com/SandAI-org/MAGI-2-preview) 及社区公开评测。`seedance-2-5-director` 的实证部分基于对 Higgsfield 公开项目榜单中使用 Seedance 2.5 的高播放量作品的公开页面观察及平台公开参数。本仓库不包含或再分发任何第三方角色肖像、原片素材或版权提示词。
