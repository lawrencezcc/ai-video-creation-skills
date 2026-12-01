# cinema-ai-video-prompt-director

跨 Agent 通用电影级 AI 视频提示词生成、参考资产依赖评估与外科级诊断优化 Skill，基于对 95 分钟开源 AI 长片《Hell Grind》公开画布、工作区及官方指令集的实证调研构建。

---

## 核心能力

- **三模式智能路由**：
  - **Mode A（引导直出模式）**：面向快速上手与创意初稿，单句创意或粗纲即可交付完整分镜包。
  - **Mode B（剧本拆镜与资产库模式）**：构建统一 `@tag` 资产圣经、人物表演档案、音色锁与纯空间 `GEO` 地图，保证多镜头长叙事连贯性。
  - **Mode C（提示词诊断与外科修复）**：依据 `F-*` 故障代码体系定位跨镜漂移、空间穿帮、呆滞表演或审核误杀，执行单变量精确修复。
- **前置参考依赖评估（必选输出）**：在生成视频提示词前，系统评估 8 类参考资产（无头正面三面板角色表、状态变体、3/4 视角场景板、道具多态表、群演阵容池、首尾关键帧、运镜参考、色调板）的 `P0 / P1 / P2` 优先级与 `inherit / exclude` 契约，并同步输出可直接生图或局部修图的参考资产提示词。
- **五维电影级质量工程**：空间地理锁定、Meisner 行为表演与 Eye Life、FOV 视场角光学决策树、阴影侧单主光与物理因果链、音画严格隔离。
- **跨模型适配**：覆盖 Seedance 2.0/2.5、Kling 3.0/Omni、Veo 3、Sora 2、Runway Gen-4、Wan 2.2/2.5 与 Vidu。
- **零依赖自动预检脚本**：内置 Python 3 静态检查工具，拦截数字年龄、上下文泄漏、运镜冲突、模糊距离、情绪形容词与未封闭音频边界。

---

## 目录结构

```text
cinema-ai-video-prompt-director/
├── LICENSE
├── README.md
├── research/
│   └── hell-grind-canvas-research-report.md        # 《Hell Grind》画布与工程档案实证调研报告
└── .agents/
    └── skills/
        └── cinema-ai-video-prompt-director/
            ├── SKILL.md                              # 核心 Skill 入口（跨 Agent 通用）
            ├── references/
            │   ├── 01-reference-dependency-matrix.md # 8 类参考依赖矩阵 + 6 套生图/修图模板
            │   ├── 02-video-prompt-architecture.md   # 14 块导演骨架 + GEO 地图 + 跨模型适配
            │   ├── 03-acting-emotion-direction.md    # 情绪物理翻译、Eye Life、表演档案与音色锁
            │   ├── 04-optics-lighting-physics-audio.md # FOV 光学决策树、光影物理与对白规范
            │   └── 05-qa-audit-and-iteration-playbook.md # 20 点门禁、审核词典、F-* 诊断与止损法
            ├── templates/
            │   ├── shot-package-template.md          # 单镜标准交付模板
            │   ├── asset-bible-and-canvas-template.md # 便携式剧本资产圣经模板
            │   └── worked-examples.md                # Mode A/B/C 三套原创实战示例
            └── scripts/
                └── lint_video_prompt.py              # 零依赖 Python 3 预检脚本
```

---

## 安装与跨 Agent 接入

本 Skill 采用标准 `SKILL.md` 与渐进式披露（Progressive Disclosure）结构，不依赖任何专有平台或外部库。

```bash
git clone https://github.com/lawrencezcc/cinema-ai-video-prompt-director.git
cd cinema-ai-video-prompt-director
```

### Antigravity
- **项目级**：保留或复制 `.agents/skills/cinema-ai-video-prompt-director/` 至目标项目根目录。
- **全局级**：
  ```bash
  mkdir -p ~/.gemini/config/skills
  cp -R .agents/skills/cinema-ai-video-prompt-director ~/.gemini/config/skills/
  ```

### Claude Code / Claude Desktop
- **项目级**：复制到目标项目的 `.claude/skills/cinema-ai-video-prompt-director/`。
- **全局级**：
  ```bash
  mkdir -p ~/.claude/skills
  cp -R .agents/skills/cinema-ai-video-prompt-director ~/.claude/skills/
  ```

### OpenAI Codex / Cursor / Windsurf / Web LLM
- **Codex**：复制至 `~/.codex/skills/cinema-ai-video-prompt-director/`。
- **Cursor / Windsurf**：在 `.cursor/rules/` 或 `.windsurf/rules/` 中引入 `SKILL.md` 与 `references/`。
- **ChatGPT / Claude Projects**：将 `SKILL.md` 写入 Custom Instructions，并上传 `references/` 与 `templates/` 目录下的文档作为项目知识库。

---

## 预检脚本用法

```bash
python3 .agents/skills/cinema-ai-video-prompt-director/scripts/lint_video_prompt.py --file path/to/prompt.txt
```

- 退出码 `0`：无阻塞性错误（`Errors: 0`）。
- 退出码 `1`：存在 `ERROR` 级风险（如数字年龄、跨镜上下文泄漏、冲突运镜、未闭合音频边界或冗长否定词堆砌），输出附带定位与修复建议；支持 `--json` 输出结构化结果。

---

## 调研依据

方法论细节、证据分级及对《Hell Grind》内部 6 处规则冲突的交叉修正见：[research/hell-grind-canvas-research-report.md](./research/hell-grind-canvas-research-report.md)。

---

## 开源协议与致谢

- 本仓库原创 Skill 文档、模板、示例与脚本采用 [MIT License](./LICENSE) 开源。
- 方法论部分受 Higgsfield Studio 开源项目 [*Hell Grind*](https://higgsfield.ai/@higgsfield.studio/projects/hell-grind)（适用 `OWL-P-NL-1.0`）公开制作实践启发，本仓库仅提炼通用影视提示词工程规范，不包含或再分发任何第三方角色肖像、原片素材或原始项目提示词。
