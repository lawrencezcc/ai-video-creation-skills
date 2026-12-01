# Digital-Author — 《Hell Grind》AI 长片画布深度调研 & 跨 Agent 通用电影级视频提示词 Skill

本项目包含两项核心产出：

1. **实证调研报告**：[research/hell-grind-canvas-research-report.md](./research/hell-grind-canvas-research-report.md)
   基于对 Higgsfield Studio 开源 95 分钟 AI 长片《Hell Grind》公开页面、实时 Canvas 画布、`115,446` 次生成工作区及 3 份官方 Skill 文档（`CINEDANCE V4`、`ACTING`、`LIRA`）的一手调研，系统提炼影响 AI 视频生成质量的 7 大核心维度，并诚实消解其内部存在的 6 处方法论矛盾。
2. **跨 Agent 通用专业 Skill**：[.agents/skills/cinema-ai-video-prompt-director/SKILL.md](./.agents/skills/cinema-ai-video-prompt-director/SKILL.md)
   将工业级 AI 影视制作流程封装为“小白 1 句话也能用、专业导演可直接建剧本资产库、失败镜头可做单变量外科修复”的通用 Skill。**每次生成视频提示词前，都会先评估全部依赖参考资产（角色三面板、状态变体、3/4 场景板、道具、群演池等），并同步输出可直接生图/修图的参考资产提示词。**

---

## 目录结构

```text
Digital-Author/
├── README.md
├── research/
│   └── hell-grind-canvas-research-report.md        # 《Hell Grind》一手深度调研与矛盾消解报告
└── .agents/
    └── skills/
        └── cinema-ai-video-prompt-director/
            ├── SKILL.md                              # 核心通用 Skill（跨 Agent 入口）
            ├── references/
            │   ├── 01-reference-dependency-matrix.md # 8 类参考依赖矩阵 + 生图/局部修图模板
            │   ├── 02-video-prompt-architecture.md   # 14 块导演骨架 + GEO 地图 + 跨模型适配
            │   ├── 03-acting-emotion-direction.md    # Meisner 表演、情绪翻译、Eye Life、双真实
            │   ├── 04-optics-lighting-physics-audio.md # FOV 光学树、阴影侧光、材质物理、音色锁
            │   └── 05-qa-audit-and-iteration-playbook.md # 20 点门禁、审核安全词典、F-* 故障诊断
            ├── templates/
            │   ├── shot-package-template.md          # 标准单镜交付模板（含参考依赖表）
            │   ├── asset-bible-and-canvas-template.md # 便携式剧本资产圣经模板
            │   └── worked-examples.md                # Mode A/B/C 三套 100% 原创实战示例
            └── scripts/
                └── lint_video_prompt.py              # 零依赖 Python 3 自动预检脚本
```

---

## 跨 Agent 安装与使用指南

本 Skill 遵循标准 `SKILL.md` + 渐进式披露（Progressive Disclosure）规范，不绑定任何专有工具，可直接克隆本仓库并接入以下任意 Agent：

```bash
git clone https://github.com/lawrencezcc/cinema-ai-video-prompt-director.git
```

### 1. Google Antigravity
- **当前工作区已自动生效**：位于 `.agents/skills/cinema-ai-video-prompt-director/`，在本项目内直接对话即可自动发现。
- **全局生效（所有项目可用）**：复制到全局配置目录：
  ```bash
  mkdir -p ~/.gemini/config/skills
  cp -R .agents/skills/cinema-ai-video-prompt-director ~/.gemini/config/skills/
  ```

### 2. Claude Code / Claude Desktop
- **项目级**：复制到 `.claude/skills/cinema-ai-video-prompt-director/`（或在项目 `CLAUDE.md` 中指向该路径）。
- **全局级**：
  ```bash
  mkdir -p ~/.claude/skills
  cp -R .agents/skills/cinema-ai-video-prompt-director ~/.claude/skills/
  ```

### 3. OpenAI Codex / Gemini CLI / Cursor / Windsurf
- **Codex**：复制到 `~/.codex/skills/cinema-ai-video-prompt-director/`。
- **Cursor / Windsurf**：在 `.cursor/rules/` 或 `.windsurf/rules/` 中引用 `SKILL.md` 及 `references/` 目录。
- **网页端 ChatGPT / Claude Projects**：直接将 `SKILL.md` 设为 Custom Instructions / Project Knowledge，并上传 `references/` 下 5 份文档与 `templates/` 下 3 份模板。

### 4. 运行本地自动预检脚本（可选）
在将提示词发往视频模型前，可用零依赖 Python 脚本做质量与审核安全自检：
```bash
python3 .agents/skills/cinema-ai-video-prompt-director/scripts/lint_video_prompt.py --file your_prompt.txt
```
