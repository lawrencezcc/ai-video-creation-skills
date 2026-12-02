# Seedance 2.5 公开电影实证调研：Higgsfield 播放量 Top-10 作品拆解

> 目的：以 Higgsfield 公开项目榜单为样本，验证 Seedance 2.5 在真实长片生产中的工作流、提示词结构与资产组织方式，并与以 Seedance 2.0 为主力的《Hell Grind》基线对照，为 `seedance-2-5-director` 与 `cinema-ai-video-prompt-director` 提供证据。

---

## 1. 调研范围与方法

| 项目 | 说明 |
|---|---|
| 样本池 | Higgsfield 社区项目页按"最多观看"排序的公开榜单（排除《Hell Grind》，其为 Seedance 2.0 基线） |
| 采集字段 | `详情 → 技术栈`（模型占比）、浏览量、生成记录、已消耗积分、体积、`简报`、工作区文件夹、`Elements`、生成详情弹窗（模型 / 模式 / 时长 / 分辨率 / 参考 / 完整提示词）、Canvas（含 `canvas-worker` 版本接口） |
| 判定规则 | 技术栈中出现 `Seedance 2.5` 才计入 2.5 样本；占比以页面 DOM 原始数值为准 |
| 证据等级 | `[E1·官方平台/规格]` 平台目录与厂商文档 > `[E2·头部电影实测]` 公开项目页直接观察 > `[E3·AI-VFX 实战]` Higgsfield 公开的 AI-vs-VFX 制作实践 |
| 版权边界 | 本报告只记录结构化方法与统计事实；不再分发任何第三方原片、角色形象或整段提示词 |

---

## 2. Top-10 技术栈核验表

| 排名 | 作品 | 浏览量 | 生成记录 | 积分 | 体积 | 技术栈（DOM 原始占比） | 含 Seedance 2.5 | Canvas |
|---|---|---|---|---|---|---|---|---|
| #1 | Racer18 | 633,638 | 207 | 20,855 | 7.1 GB | Cinema Studio 4.0 70.5% · GPT Image 2.0 29.5% | 否 | 未检查 |
| #2 | GRIMWATCH - Episode 1 | 305,721 | 655 | 2,470 | 8.7 GB | Nano Banana Pro 41.7% · Nano Banana 2 31.4% · Seedance 2.0 Unlimited 11.6% · GPT Image 2.0 6.4% · Seedance 2.0 4.6% · Seedream 5.0 Lite 2.9% · Seedream 5.0 Pro 0.3% · Voiceover 0.3% · Seedream 4.5 0.3% · Voice Change 0.2% · Google Veo 3.1 0.2% · MiniMax H3 0.1% | 否 | 未检查 |
| #3 | SNAP | 232,496 | 1,034 | 23,834 | 5.4 GB | Seedance 2.0 Mini 30.8% · **Seedance 2.5 24.0%** · Nano Banana Pro 15.8% · Seedance 2.0 13.5% · Soul Location 9.2% · GPT Image 2.5 2.5% · Soul Cast 2.4% · Shots 1.4% · Higgsfield Genjutsu - Object Swap 0.3% · Bytedance Video Upscale 0.1% | 是 | 空（0 节点，版本接口 404） |
| #4 | AZTEC REVOLT | 180,198 | 1,853 | 101,860 | 34.7 GB | GPT Image 2.0 50.9% · **Seedance 2.5 44.0%** · Nano Banana Pro 3.9% · Seedream 5.0 Pro 0.5% · Seedance 2.0 0.4% · 其余 5 个模型 | 是 | 空（404） |
| #5 | AZUL COBALTO | 170,226 | 1,078 | 18,422 | 12.5 GB | **Seedance 2.5 33.2%** + 15 个其他模型 | 是 | 空（404） |
| #6 | BESA | 161,350 | 960 | 29,477 | 31 GB | **Seedance 2.5 34.4%** + 20 个其他模型 | 是 | 空（404） |
| #8 | Together Forever | 104,137 | 992 | 22,673 | 22.6 GB | Nano Banana Pro 57.7% · Seedance 2.0 28.1% · Cinematic Video Editor 10.6% · Nano Banana 2 Lite 3.6% | 否 | 未检查 |
| #9 | Fallen Leaves | 101,699 | 356 | 3,993 | 7.5 GB | **Seedance 2.5 82.6%** · GPT Image 2.0 16.8% · Seedance 2.0 0.6% | 是 | 空（404） |
| #10 | Don't Poison Ivy | 99,892 | 553 | 30,741 | 16.4 GB | **Seedance 2.5 72.7%** · Seedream 5.0 Pro 15.9% · Nano Banana Pro 11.2% · Cinematic Video Editor 0.2% | 是 | 空（404） |

> 榜单 #7（Anime production - Launch video，0:46 宣传片）为非叙事短片，未纳入。

**结论**：Top-10 中共 6 部使用 Seedance 2.5；其中 6/6 的公开 Canvas 均为空画布（0 节点，`canvas-worker` 版本接口返回 404）。

---

## 3. 范式对照：Seedance 2.0（《Hell Grind》）vs Seedance 2.5（Top-10 样本）

| 维度 | 《Hell Grind》（Seedance 2.0） | Top-10 Seedance 2.5 作品 |
|---|---|---|
| 资产组织 | 6 分区大型 Canvas + 114 个文件夹 | Workspace 文件夹 + `@Element` 资产库（Characters / Locations / Props / Audio / Scenes），提示词内直接 `@` 引用 |
| 单次生成时长 | 以 4–12 秒单镜为主 | 15–30 秒、3–9 次硬切的单次多镜头；以及 `Seedance 2.5 Extend` 向后延长链 |
| 生成效率（生成记录 ÷ 成片分钟，近似） | 约 1,215 次/分钟（115,446 次 ÷ 95 分钟） | Don't Poison Ivy 约 35、SNAP 约 58、Fallen Leaves 约 63、AZTEC REVOLT 约 85、BESA 约 93、AZUL COBALTO 约 196（按各作品页标称片长换算，量级 35–196 次/分钟） |
| 参考方式 | 角色/场景/道具图片参考 | 图片 + 视频（`@video1` 尾帧衔接）+ 命名 Element 混用，单次最多 9 张参考图 |
| 音频 | `AUDIO` 块散文，逐镜粘贴音色描述 | 6/6 仍为英文散文 `AUDIO` 块（含逐切 SFX、说话人 + 台词 + 发音注记）；未观察到括号语法 |

> 效率换算说明：以项目页公开的"生成记录"与作品片长相除，仅作量级比较，不代表单镜成片率。

---

## 4. 六部 Seedance 2.5 作品的方法论观察

以下均为结构化方法归纳，不含原片提示词整段复制。

### 4.1 SNAP（#3）
- 工作流：先用 Seedance 2.0 生成 10 秒基础镜头，再用 **Seedance 2.5 Extend（向后延长）** 以 7 / 10 / 15 秒续写；草稿多用 480p，定稿用 720p。
- 提示词骨架：`SCENE CONTEXT → ACTIVE REFERENCES → LOCATION MAP → FIRST FRAME / BLOCKING → FORMAT MODE → OPTICS → CAMERA → ACTION → PERFORMANCE → PHYSICS → LIGHTING → AUDIO → STYLE → POSITIVE LOCKS`。
- 延长镜头在 `ACTIVE REFERENCES` 中显式声明"本序列从 `@video1` 的最后一帧开始"，并锁定姿态、服装、光线与取景连续。
- 高潮镜头改用紧凑叙事体（约 10 秒、两次硬切），说明提示词形态按镜头复杂度选择。
- 资产提示词：角色换装表、道具尺寸对照表、场景精修均采用 `SOURCE / EDIT / LOCKS` 或 `SUBJECT / CHANGE / LAYOUT / LOCKS` 的单点编辑契约。

### 4.2 AZTEC REVOLT（#4）
- 原生（非 Extend）17.5–27 秒、4–7 次硬切多镜头，每次切换独立声明 FOV。
- 参考分层：场景图声明为"仅提供空间几何，不是渲染目标"；角色以命名 Element 引用并附"100% 参考匹配"。
- 台词含**音节拼写注记**（西班牙语等），用于锁定读音。
- 文件夹按生产阶段切分（Audio / Locations / Finishing shots / Action shots 等）。

### 4.3 AZUL COBALTO（#5）
- 唯一整段采用 **JSON 结构化提示词**：键包括 `scene_context`、`output_settings`、`active_references`、`first_frame_and_blocking`、`action`（时间戳数组）、`dialogue`、`physics_and_light`、`audio`、`positive_constraints`。
- 项目简报公开了可复用的经验：NSFW 过滤按词汇而非内容触发（用"人偶 / 可拆卸部件"框架绕开）；缺失肢体要逐根构造；活动参考会污染画面（把无关道具移出参考槽单独拍摄）；状态跳变放在甩镜里更易成立。

### 4.4 BESA（#6）
- 原生 30 秒、21:9 长镜，按毫秒标注节拍，用文字方向向量描述视线与走位。
- 以几何参考图 + 提示词覆盖光照；对白附带发音注记。
- 文件夹含 Character sheets / Locations / Props / SCENES / UPSCALED / Approved generations。

### 4.5 Fallen Leaves（#9）
- Seedance 2.5 占比最高（82.6%）。原生 20 秒连续长镜 + 20 秒 Extend。
- 简报内含胶片模拟与"Avoid"负向清单；非英语台词（日语）直接写入。

### 4.6 Don't Poison Ivy（#10）
- 3D 风格化动画，原生 26 秒、4–9 镜头；简报公开了方法：角色表用 Nano Banana Pro，场景图用 Seedream 5.0 Pro，视频用 Seedance 2.5。
- **反 Memoji 法则**：每个角色一个被推过头的特征；精度从光滑面部转移到织物与手工质感；阴影提亮着色、全片禁用纯黑；明确"非黏土、非定格"。
- 提示词含 `CONTACT FIRST, THEN MOTION`（先接触后运动）、首帧"已在运动中"、按镜头声明水平 FOV、百分比色彩预算（如 70% / 20% / 10%）。
- 覆盖底图光源：明确写出底图窗户亮灯但本序列全部熄灭。

---

## 5. 官方平台规格与 AI-VFX 实战对齐

### 5.1 `[E1·官方平台/规格]` Seedance 2.5（Higgsfield 目录快照）
- 四种模式：`t2v` / `omni_reference` / `video_edit` / `video_extension`；`video_extension` 必须带 `extension_mode: forward | backward`。
- 时长 4–30 秒；分辨率 480p / 720p / 1080p（**无 4K**）；**无 `genre` 参数**（4K 与 genre 留在 Seedance 2.0）。
- 素材预算：图片 ≤30、视频 ≤10（合计 ≤30 秒）、音频 ≤10（合计 ≤30 秒），总计 ≤50。
- `start_image` / `end_image` 仅在 `omni_reference` 可用；`t2v` 不接受任何参考。
- `video_edit` 忽略 `duration` 与 `aspect_ratio`，按母片全长计费；实拍视频到视频（v2v）走 `omni_reference`（源片 ≥4 秒，时长与源一致）。
- Dreamina 括号语法：`()` 音乐、`<>` 音效、`{}` 对白、`【】` 字幕；在 `()` 内写 `(no music)` 会被读成音乐提示。Higgsfield 头部作品实测仍以英文散文为主。
- 厂商文档部分章节已撤回，本仓库不引用被撤回内容，仅引用平台参数事实与公开实测。

### 5.2 `[E3·AI-VFX 实战]`
- 按资产类别选模型：人脸 / 精修 → Nano Banana 2；生物 → Seedream 5.0；服装 → GPT Image 2；场景 → Soul Cinema。
- 比例参考帧（Size-Ref Frame）与生物"闭口 / 张口"双特写；"若比例不确定则渲染得更小"。
- 四批规则：同一缺陷在 4 批生成中重复出现，属于提示词或源素材问题，继续抽卡只是烧积分。
- 按任务拆分：重物理与细腻表演不要放进同一次生成；黑白分镜稿需显式禁止继承铅笔 / 墨水 / 单色介质。

---

## 6. 冲突裁决（C1–C5）

| 编号 | 冲突点 | 裁决 |
|---|---|---|
| C1 | 2.0 / 2.5 合并描述与模式路由 | 适配器表拆成两行；新增独立 `seedance-2-5-director` 承接 4 模式、50 素材、4–30 秒与计费规则 |
| C2 | 音频语法：散文 vs 括号 | 默认英文散文 `AUDIO` 块（6/6 实测）；括号语法作为可选方言，并拦截 `(no music)` 陷阱 |
| C3 | `F-CONTEXT-LEAK` 与 Extend 衔接 | 独立镜头继续拦截；`video_extension` 下放行 `@video1` / 尾帧衔接语 |
| C4 | FOV 梯队与纹理锚点 | FOV 增加 `12°`、`63°`，允许 `47° [50mm]` 并注；保留零数字年龄铁律；`24fps` / `180-degree shutter` 不计入 UI 参数 |
| C5 | 输出形态 | 默认 14 块大写文本；JSON 作为 Seedance 2.5 可选输出变体 |

落位：通用、零冲突技法并入 `cinema-ai-video-prompt-director`；Seedance 2.5 专属能力沉淀为 `seedance-2-5-director`。

---

## 7. 局限

- 样本为公开榜单快照，生成记录与积分随时间变化。
- 生成效率为量级估算，不区分废片与成片。
- 各作品简报与提示词来自作者公开页面；本报告不评价其画面质量。
