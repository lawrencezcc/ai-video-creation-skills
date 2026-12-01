# 《Hell Grind》AI 长片公开画布与全工程档案深度调研报告

> **合规与证据边界声明**  
> 本报告所有结论均严格基于可直接核验的一手公开页面、实时画布截图、工作区抽样记录、官方附件文档，以及明确标注来源的纪录片/第三方语料统计，**绝不无中生有或脑补未观测数据**。  
> 原项目遵循 `OWL-P-NL-1.0` 开源协议（非商业研究与学习用途，禁止直接搬运或再分发原片角色肖像、素材与批量提示词）。本报告及配套通用 Skill 仅提炼**可跨平台复用的通用方法论、结构规范与诊断逻辑**，所有示例均为全新原创。

---

## 一、调研方法、一手资料清单与证据分级说明

### 1.1 证据等级体系

为保证每一条结论都有据可查，本报告对所有信息源按以下四级标注：

| 证据等级 | 标签 | 来源定义 |
|---|---|---|
| **L1：实时平台一手观测** | `[LIVE-OBS]` | 直接登录并采集自 Higgsfield 官方项目主页、`Details`/`Brief`/`Elements`/`Folders` 工作区、实时 Canvas 画布截图及单条生成详情弹窗 |
| **L2：官方公开方法论文档** | `[OFFICIAL-DOC]` | 项目 `Brief` 正文（33,474 字符）及随项目公开发布的 3 份官方 Skill 附件（`CINEDANCE_HIGGSFIELD_SKILL.md`、`ACTING_SKILL.md`、`LIRA_SKILL.md`） |
| **L3：官方纪录片公开数据** | `[DOCU-SELF-REPORT]` | 制作团队在《Road to Cannes》三集幕后纪录片中公开披露的经济账本与筛选漏斗（经社区基准库 `OSideMedia/production-benchmarks.md` 交叉汇总） |
| **L4：第三方语料统计审计** | `[CORPUS-AUDIT]` | 独立开源社区基于规则匹配对公开记录进行的量化分析（`renmu2017/Hell-Grind-AIGC-Skill/references/methodology-evidence.md`） |

### 1.2 核心资料清单

| 资料名称 | 访问入口 / 规模 | 关键观测事实 | 证据等级 |
|---|---|---|---|
| **官方项目主页 & Details** | `https://higgsfield.ai/@higgsfield.studio/projects/hell-grind` | 浏览量 `680,373`；生成记录 `115,446`（工作区“所有资产”统计 `115,586`）；创建于 2026-08-04；协议 `OWL-P-NL-1.0`；由 `Frames and Scenes` / `Cinema Studio` 驱动 | `[LIVE-OBS]` |
| **官方 Project Brief 正文** | 主页 `Brief` 标签页（`33,474` 字符，含 `7` 个代码块） | 披露完整团队规模（15 人）、生成周期（14 天，不含前期资产准备与后期）、预算（`<$500K`）、模型分工、资产规范、15 块视频提示词骨架与真实示例 | `[LIVE-OBS]` / `[OFFICIAL-DOC]` |
| **官方 3 份 Skill 附件** | 1. `CINEDANCE HIGGSFIELD SKILL.md`（1,330 行，32,974B）<br>2. `ACTING SKILL.md`（444 行，25,608B）<br>3. `LIRA SKILL.md`（619 行，30,368B） | 完整揭示了视频导演（CINEDANCE V4）、表演指导（ACTING SYSTEM）与图像资产/修图路由（LIRA）的工业级指令集 | `[OFFICIAL-DOC]` |
| **实时公开 Canvas 画布** | `https://higgsfield.ai/zh/canvas/3caa2f3a-52b5-4293-9237-0c8f76c7158a` | 实测确认画布性质、6 大空间分区、无头三视图实拍图、状态叠放柱、人群队列图与置顶 12 行 Style Prefix | `[LIVE-OBS]` |
| **完整工作区 Folders & Elements** | `https://higgsfield.ai/zh/generate?projectId=3caa2f3a-52b5-4293-9237-0c8f76c7158a` | 约 114 个一级文件夹（含 14 个专项 `Assets*` 子库、`Regenerations` `14,593` 条、约 90 个 `Scene` 目录）与统一 `@tag` 元素注册表 | `[LIVE-OBS]` |
| **3 条单卡生成记录抽样** | 1. `Asset_Soroh`（`GPT Image 2`）<br>2. `Roko's Shield Asset`（`Nano Banana Pro`）<br>3. `Scene 25 Roko vs Robots`（`Seedance 2`） | 验证了单图局部手术修图语法、道具状态变体衍生、`Seedance 2` 21:9 4 参考图多状态绑定与早期提示词演进痕迹 | `[LIVE-OBS]` |
| **纪录片漏斗 & 语料审计** | 《Road to Cannes》三集披露 & 社区 7,482 条去重提示词统计 | 成片采用率约 **1.0%（图像）/ 1.5%（视频）**；主角锚点前期迭代约 **800 次**；去重提示词中位长度约 **6,380 字符** | `[DOCU-SELF-REPORT]` / `[CORPUS-AUDIT]` |

---

## 二、真相还原：Hell Grind 公开画布与 11.5 万条生成工程的完整架构

### 2.1 破除常见误区：Higgsfield Canvas 到底是什么？

外界常将 Higgsfield Canvas 误解为类似 ComfyUI 的“节点连线图（Node Graph）”。通过实时访问 `https://higgsfield.ai/zh/canvas/3caa2f3a-52b5-4293-9237-0c8f76c7158a`（`step_64.png`、`step_68_shot_*.png`、`step_75_shot_*.png`）证实：`[LIVE-OBS]`

- **它不是工作流连线图，而是一张“2D 空间化全局资产圣经（Spatialized Asset Bible）”**：整个画布是一个无限平铺的深色点阵白板，没有连线（Edges），也没有运行时的模型参数管道；所有资产按生产职责分区纵向排布，左侧标注统一的 `@tag` 资产 ID，供全团队 15 名导演/提示词工程师在同一坐标系下随时取用、对比状态版本与对齐视觉基准。
- **画布与生成工作区的分工**：
  1. **Canvas（画布）** 负责**定标准与管资产**（全局 Style Prefix 常量、角色多状态表、道具变体、次要角色/群演池、场景基准图）。
  2. **Elements（元素库）** 负责**平台级 `@tag` 索引**（分为 `角色`、`地点`、`道具` 三类，如 `@rein`、`@roko_injured`、`@battle_roko`、`@hall`、`@@loc_final_back`、`@monster_arm` 等）。
  3. **Folders（生成文件夹）** 负责**按场次归档 115,586 条生成记录**（包括大量废片与迭代）。

### 2.2 Canvas 实时画布的 6 大空间分区（实测复原）

在缩放至 7% 全览及 25% 分区精读后，Canvas 上观测到以下精确分区：`[LIVE-OBS]`

1. **顶部置顶文本块（全局 Style Prefix 常量）**
   - 直接贴在 `Main Characters` 正上方，方便团队成员直接复制粘贴到每条视频提示词末尾。实测可见 `Cinematography: Emmanuel Lubezki × Roger Deakins.` 与 `Lighting`、`Color`、`Camera`、`Skin`、`Acting`、`Physics`、`Composition`、`Continuity`、`Technical`、`Audio` 等 12 行完整规范（与 Brief 中公布文本主体一致）。
2. **`Main Characters`（主角纵向状态堆栈区）**
   - **Roko**（约 11 个纵向版本，如 `@char_HG_Roko_v1`、`@char_HG_Roko_v2`、`@char_HG_Roko_v3`…）：清晰可见从基础服装、伤痕、晶体手臂演化到战损状态的独立资产卡片；**实图确证：三面板角色表中最左侧的“正面全身像”头部确实被刻意去除（Headless Front Full-Body）**，仅在最右侧保留大尺寸 3/4 人脸特写！
   - **Rein**（约 11 个纵向版本，`@char_HG_Rein_v1`…）
   - **Jaxx**（约 9 个纵向版本）
   - **Lulu**（`@char_HG_Lulu_v1` 为纯角色三面板；`@char_HG_Lulu_v2` 在左侧直接并入滑板道具，实现“人+关键随身道具”状态绑定）
   - **右侧 5 列闪回与辅助角色状态柱**：`Young Rein`、`Young Jaxx`、`Young Lulu`、`Young Roko`、`New Family`。
3. **`Props`（道具状态区，位于左下）**
   - 含 `@prop_crystal_2`、`@prop_crystal_3`、`@prop_crystal_4`、`@prop_photo_collage`、`@prop_red_crystal_1`、`@prop_red_crystal_2`、`@prop_hoverboard_1`、`@prop_car_3` 等，统一放在中性纯灰或暗灰影棚背景中，按“完整/碎裂/激活/隐藏”拆分。
4. **`Secondary`（次要角色与群演池区，位于中下）**
   - 含 `@secondary_red_ninja`、`@secondary_monk`、`@secondary_collage_guardian`、`@secondary_soroh`；
   - **关键发现**：在 `@secondary_soroh` 正下方，放有一张**多人横排站立的群体阵容图（Crowd Lineup Sheet）**，专门用于防止生成人群时发生“复制人克隆军团（Clone Army）”崩溃。
5. **`Locations 1`（主内景与建筑空间栈，位于右下偏左）**
   - 纵向堆叠同一空间的多角度/分层参考图，部分带有状态标号。
6. **`Locations 2`（外景与状态拆分场景区，位于最右下）**
   - 如 `@location_3_winter`、`@location_3_winter_tree`、`@location_3_winter_2`，印证了“同一地点的不同天气/构筑物状态必须拆分成独立资产”。

### 2.3 工作区 114 个文件夹拓扑结构（115,586 条记录）

进入 `View full project` 后，左侧文件夹树共展示约 **114 个文件夹**，总计 `115,586` 项（项目详情页登记 `115,446` 次生成）：`[LIVE-OBS]`

- **前期与专项资产库 `Assets`（8,986 项）**，下设 14 个细分资产子库：
  `Asset Home Clothes` (116)、`Asset_Soroh` (519)、`Assets 15 Scene` (267)、`Assets Dead Samurai` (1,007)、`Assets Final Scenes` (1,223)、`Assets Flashback` (154)、`Assets For Final Battle` (807)、`Assets Pizzeria` (472)、`Assets Scene 26` (551)、`Assets Tibet Sanctum` (1,019)、`Hand Scanner` (155)、`Kitchen Assets` (84)、`Opening Scene Assets` (384)、`Roko's Shield Asset`。
- **专门的重生/返工库**：`Regenerations`（14,593 项）——说明高难度镜头会被专门拉出进行集中外科手术式返工。
- **结构化场次库**：`1. COLD OPEN` (1,746)、`Flashbacks` (3,190)、`Credits` (1,683)、`Series` (5,636)，以及约 90 个按场次/镜头拆分的 `Scene` 文件夹（如高密度动作/特效场次 `Scene 67` 5,798 项、`Scene 61-66` 5,656 项、`Scene 15-16` 4,880 项、`Scene 72A` 4,763 项、`Scene 51 Statue Assault` 4,555 项；常规精细镜头 `Scene 25 Roko vs Robots` 176 项、`Scene 69 - Fight` 146 项、`Scene 73.6` 20 项）。

### 2.4 模型分工与 3 张实测生成卡的取证剖析

官方 `Brief` 明确了全片模型矩阵：`[OFFICIAL-DOC]`
- **视频与人物语音**：`Seedance 2.0`
- **角色人脸与场景基准图**：`Soul Cinema`（结合 `LIRA_SKILL.md` 补充：`Soul 2.0` 与 `Cinema Studio AI Cast` 用于角色基准表，`Soul Cinema` 负责 21:9 电影感场景与氛围帧）
- **局部修图与质感修复**：`Nano Banana Pro`（首选微创修图）与 `Seedream 4.5`（仅做质感复活 Texture Pass，绝不做点位修改）
- **画面内文字、道具产品图与场景反打视角**：`GPT Image 2`

我们在工作区实测抽样了 3 张生成详情卡，完整验证了其工程用法：`[LIVE-OBS]`

| 抽样对象 | 模型与实测参数 | 绑定参考图 | 核心工程发现 |
|---|---|---|---|
| **1. `Asset_Soroh` 第 5 卡** | `GPT Image 2` · `High` · `3840x2160`（2026-04-26） | `1` 张原三面板角色表 | 使用严格结构化修图模板：只要求在“右侧特写”肩膀加黑丝袍以匹配“左侧正面全身像”，并用 `PRESERVE everything else... PRESERVE the front view and the back view... completely unchanged` 锁死其余两格，避免全局重绘污染皮肤。 |
| **2. `Roko's Shield Asset`** | `Nano Banana Pro` · `2k` · `2752x1536`（2026-05-16） | `2` 张（基础人物态 + 晶体质感参考） | 采用 `PRESERVE EXACTLY:` + `ONLY CHANGE: camera angle to side profile + crystal shield growing organically from one extended arm` 衍生“特定战斗状态变体资产”，保持中性灰影棚底与人物装束 100% 不漂移。 |
| **3. `Assets Tibet Sanctum` 第 10 卡** | `Nano Banana Pro` · `4k` · `6336x2688`（2026-04-30） | 基于已生成/上传场景底图直接局部编辑 | **多语言实操实证**：俄语提示词 `Добавь Пыль после взрыва и сломанной статуи`（“在爆炸和破碎雕像后添加烟尘”），证明国际团队在状态衍生环节会直接用母语下达简短增量修图指令。 |
| **4. 公开区无头三视图实测卡** | `Nano Banana Pro` · `4k` · `5504x3072`（2026-05-13） | `3` 张参考图（`@ Image 1` 人物、`@ Image 2` 盾、`@ Image 3` 比例） | 验证三图多参考合成人物+道具资产表写法：`same 3 photos views: full body front, full body back, 1 closeup portrait` 并明确人物身高尺度（`190 cm`）。 |
| **5. `Scene 25 Roko vs Robots`** | `Seedance 2` · `1080p` · `Standard` · `2016x864` (21:9) · `15s`（2026-05-05） | **`4` 张参考图**：<br>`@图片1` 地下八角混凝土竞技场<br>`@图片2` 主角变身前（左臂正常）<br>`@图片3` 主角左臂晶体化后<br>`@图片4` WEDA UNIT 07 敌方机器人 | **重大技法印证**：① 为解决“镜头中段形态突变”极易崩溃的问题，同时传入 `BEFORE`（`@图片2`）和 `AFTER`（`@图片3`）两张参考图并在动作段落用标记锁死终点形态；② 内置显式 `Damage signals (CRITICAL)` 打击反馈契约（每击中机器人爆火花+喷黑油，每次受击喷血+甩头）；③ **版本演进证据**：该 5 月初的早期镜头仍使用 `Arri Alexa 35 / 35mm / f/2.8` 与长段 `Negative:` 列表，恰好印证了团队在后续 5–8 月迭代中（Brief & CINEDANCE V4）淘汰了“毫米焦段+长否定堆砌”，全面转向“FOV 视角度数+视觉结果+局部正向锁”。 |

---

## 三、影响 AI 视频生成质量的 7 大核心维度与最佳实践

综合 Brief、3 份官方 Skill、纪录片漏斗数据与语料审计，AI 视频生成质量受以下 7 个维度的工程约束直接决定：

### 3.1 资产先行与参考依赖工程（决定“像不像、会不会换人换景”）

纪录片披露：**前期图像采纳率仅约 1.0%（Ep.1 为 107/10,710），主角基准表平均消耗 ~800 次迭代（~600 次 Soul Cinema + ~200 次 GPT Image 2）** `[DOCU-SELF-REPORT]`。之所以在开拍视频前投入如此重兵，是因为：

1. **视频模型没有跨镜头记忆**：Brief 明确指出“Describe everything, every time”——上一镜只写了半句外貌，下一镜就换脸换衣 `[OFFICIAL-DOC]`。
2. **“无头正面全身 + 3/4 大特写脸 + 背面全身”三图结构**：在实测画布中得到视觉验证 `[LIVE-OBS]`。正面全身图去掉头部，是因为广角/远景下模型会误从三视图里微小模糊的全身小脸上采样人脸像素；去掉正面全身的头后，模型被强制只能从右侧高精 3/4 大特写人脸采样 `[OFFICIAL-DOC]`。
3. **底图必须“刻意保持平庸（Boring on Purpose）”**：中性灰背景、柔和平光、真实毛孔、无磨皮、眼瞳必须带高光点（Catch-light，否则生成视频时“死鱼眼”无法演戏），**严禁把重胶片颗粒与强烈色调烘焙进角色基础表**，否则角色进入新场景后不再响应新环境光 `[OFFICIAL-DOC]`。
4. **单图绝不二次过全图模型**：使用 `Nano Banana Pro` / `GPT Image 2` 改衣服/伤痕/血迹后，在修图软件用**蒙版只把改动局部贴回原图**，保护原始皮肤微纹理不被二次重绘磨成“塑料对称脸” `[OFFICIAL-DOC]`。
5. **10/10 跨光影、跨合照压测**：单人站白底稳不代表进实景稳。必须在不同姿势、不同真实场景光照、以及与其它角色同框下连跑 10 次均一眼可辨，才算资产锁定 `[OFFICIAL-DOC]`。
6. **状态严格拆分为独立资产（Splitting States）**：干燥、湿透、流血、拿道具、白昼、黑夜、雨雪、道具激活/隐藏，必须拆成 `@hero`、`@hero_wet`、`@hero_blood`、`@loc_night`、`@prop_hidden` 等独立资产 `[OFFICIAL-DOC]` `[LIVE-OBS]`。
7. **参考图角色与防继承声明（`inherit` / `exclude`）**：每张参考图必须在提示词中点名职责（角色表仅用于身份、场景表仅用于空间质感），并显式禁止场景图充当首帧或覆盖机位/构图/调色 `[OFFICIAL-DOC]` `[CORPUS-AUDIT]`。
8. **3/4 视角场景表 + 两条反打生成法**：正面好看的室内图在广角运动时会变成平面壁纸，3/4 俯视角才提供三维纵深；反打角度既可用 `GPT Image 2`（或在 NBP 中显式写出镜像后的左右物体排布），也可用“空镜慢走视频 → 截图 → 图生图提质”逆向补全全套机位 `[OFFICIAL-DOC]`。

### 3.2 空间调度与跨镜头连续性（决定“会不会瞬移、穿帮、越轴”）

社区语料统计显示，`75.9%` 的去重提示词包含显式空间调度，`41.8%` 包含连续性控制 `[CORPUS-AUDIT]`。Hell Grind 用以下 5 条硬机制解决“人物瞬移、互换位置、家具复制”问题：

1. **纯空间 `GEO SPATIAL LAYOUT` 地图**：不含人物、不含动作，只用几行写死地标物、屏幕左右位置（以**摄影机视角 `frame-LEFT` / `frame-RIGHT`** 为唯一坐标系，因为模型不懂“角色左边”）、米级距离、180° 轴线侧和主光源方向，跨同一场景的所有镜头原样粘贴 `[OFFICIAL-DOC]`。
2. **首帧即满员（First-Frame Occupancy）+ “首秒定场广角（1s Wide Lock）”**：除非明确要求空镜切入，否则第 1 帧所有必要角色必须已在各自物理锚点就位；连续叙事起镜保留约 1 秒无复杂动作的定场广角让模型“拍下空间关系”，甚至加一个极短气声词（如 `"hm"`）帮助模型建立时间锚点 `[OFFICIAL-DOC]`。
3. **物理地标邻近锁（Landmark Proximity Lock）**：`CINEDANCE V4` 禁用 `near / beside / around / somewhere` 等模糊词，强制替换为可测量接触或距离（`within 1 meter of...`、`one hand planted on the scorched hood`、`boots inside the circle`） `[OFFICIAL-DOC]`。
4. **精确人数与物体唯一性声明**：在 `SCENE CONTEXT` 首行写死 `EXACT N CHARACTERS — NO DUPLICATES`，并在末尾重申关键道具精确数量（如 `FIVE smashed mannequins, never multiplied`），对抗模型自动加人和克隆道具的倾向 `[OFFICIAL-DOC]`。
5. **尺度锚点法则（Scale Law）与门槛转场（Threshold Seam）**：拍巨人/巨物必须同时写进“参照物对比 + 同框人类身高比例 + 构图无法同时容下头脚”的视觉证明；跨房间转场把两个空间资产同时绑入一镜，在门框处制造强冷暖光反差（如暖琥珀室内对冷蓝走廊），用光色逻辑掩盖微小几何误差 `[OFFICIAL-DOC]`。

### 3.3 自然表演与情绪张力（决定“像真人演戏还是 AI 提线木偶”）

`ACTING_SKILL.md` 是整个 Hell Grind 资料中最具含金量的模块之一，核心公理只有一句话：**表演是在压力下的行为（Behavior under pressure），而不是情绪展示（Display of emotion）** `[OFFICIAL-DOC]`：

1. **情绪翻译为可见物理信号，禁止直接写“悲伤/愤怒/震惊”**：情绪词会让模型做廉价夸张的鬼脸（Indication/Mugging）。必须通过**五要素（目标动词、障碍与赌注、战术切换、2–4 个可见节拍变化、潜台词）**驱动，落实到具体肌肉、呼吸、重心的变化，并附带 `INNER (unspoken)` 潜台词 `[OFFICIAL-DOC]`。
2. **眼神生命力（Eye Life）全镜强制**：AI 表演最致命的破绽是“死鱼眼”。必须写清**微扫视（Micro-saccades）**、**分阶段眨眼序列**（如 `one lazy blink → quick DOUBLE-BLINK → HARD reset-blink`）、**湿润眼神高光（Live catchlights）**，以及**“眼先于头”**（眼睛先锁住目标，半拍后头部才转） `[OFFICIAL-DOC]`。
3. **手里有活（Business）与中断重音（Interrupted Action）**：角色不要干站着聊天，要边修东西/数钱/擦杯/划平板边说话；**全镜最强的情绪重音，就是听到某句话时手里的动作突然停住** `[OFFICIAL-DOC]`。
4. **状态而非过渡（States, Not Transitions）**：视频模型极不擅长“从包里掏出→拉栓→瞄准→扣扳机”这种连续长链，极易在中间崩塌；必须写成“已在动作中段状态（`mid-swing`、`already gripping`）”，用节拍串联状态 `[OFFICIAL-DOC]`。
5. **表演 0–5 级自检与“双真实法则（Two Truths Rule）”**：普通合格表演达到 3–4 级（有目标、有节奏、反应抢在对方台词结束前半拍发生、情绪带惯性不瞬时归零）；核心重场戏要达到 **5 级（Magnet）**——角色同一时刻必须呈现**两种看似矛盾的真实**（如一边帮忙一边厌恶、一边微笑一边克制崩溃），配合主人物行为档案中的“面具 + 裂痕（`However, when X...`）”条件触发机制，彻底消除 AI 塑料感 `[OFFICIAL-DOC]`。

### 3.4 光学视角、运镜与内部剪辑语法（决定“电影感还是廉价网大感”）

1. **用“对角线视场角（FOV 度数）+ 物理距离 + 可见光学结果”替代毫米/光圈玄学**：`CINEDANCE V4` 明确指出，Seedance 对 `85mm`、`f/1.4`、`ISO 800`、`Cooke S4` 等机身参数响应不稳定，往往会滑回“舒服的中间焦段（Lens Drift）”。因此，视频提示词按内容类型走 **FOV 决策树** `[OFFICIAL-DOC]`：
   - **8° 超长焦偷窥/观察**（20–25m，强制 30–45% 前景暗角遮挡物 + 极致背景压缩色块）
   - **18° 经典长焦情绪特写**（6–8m，极浅景深仅眼部锐利，前后景化为奶油散景）
   - **29° 短长焦中近景肖像**（4–6m，面部比例稳定端正，人物从柔化背景跳出）
   - **47° 标准人文视角**（3–5m，零畸变，真实人眼透视）
   - **84° 经典广角环境动作**（1–1.5m，前景身体压迫感强、直线保持平直无鱼眼、深景深读清空间）
   - **107° 广角建筑史诗/超近景压迫**（0.5–0.8m，Edge-to-edge 锐利）
   并必须附加 3–4 条**可见光学结果词**（如“背景完全融化为柔和暖色散景，非物理贴近而是通过长焦远距拉近”）和 **Anti-Drift 锁** `[OFFICIAL-DOC]`。
2. **内容与视场角对齐原则（Content-FOV Alignment）**：同一节拍绝不混用“特写人脸+宏大环境+微距细节”，否则镜头必漂；需要切景别时，使用受控多镜硬切（`CONTROLLED MULTI-SHOT SEQUENCE`），每段写明 `LENS LOCK`、`HARD CUT` 与禁止过渡特效（`NO fade-to-black, NO dissolve`） `[OFFICIAL-DOC]`。
3. **单一主运动 + 物理手持有终点**：一镜只允许一个主摄影机运动；手持不能写 `handheld shake`（易变电子故障抖动），要写“肩扛重量感、操作员呼吸、轻微重量重心调整与人手修正”；且必须写清起幅构图、路径与**结束定格构图** `[OFFICIAL-DOC]` `[CORPUS-AUDIT]`。

### 3.5 动机光影、色彩层级与材质物理（决定“真实电影质地还是塑料 CG”）

1. **光照是优先级契约，不是装饰词**：写明唯一真实主光来源与方向（如天窗、门缝、头顶工矿灯），**摄影机永远站在受光物体的阴影侧（Shadow Side）**。拍逆光剪影（`contre-jour`）时，必须明确写“按背景高光曝光，允许脸部沉入深阴影，仅靠轮廓边光、湿面高光和眼神反光勾勒细节，严禁正面平光与美颜补光” `[OFFICIAL-DOC]`。
2. **可推导的 `60:30:10` 色彩层级**：60% 主导世界色、30% 辅助分离色、10% 叙事焦点强调色——且必须从剧本情绪或环境光源推导，不能机械套用给所有场次 `[OFFICIAL-DOC]`。
3. **跨材质差异响应与物理因果链**：同一束光照下，皮肤（毛孔、微绒毛、毛细血管泛红）、湿布料（吸水变深+窄高光）、金属（边缘锐高光+划痕）、骨骼/晶体等材质响应必须区分；所有动作遵循“触发 → 准备 → 发力 → 接触 → 反作用与环境反馈（飞溅/烟尘/布料延迟/重量下坠） → 落定”，**打斗戏必须显式写出打击伤害反馈信号（如爆火花、喷液体、受击甩头幅度）** `[OFFICIAL-DOC]` `[LIVE-OBS]`。

### 3.6 声音工程、音色锁定与对白无缝接缝

1. **音画严格隔离**：台词原文、音色、混音规则**只能出现在 `AUDIO` 区块**，严禁把台词写进 `ACTION TIMING`，否则模型乱加拟声词、喘息或让不说话的人同步动嘴 `[OFFICIAL-DOC]`。
2. **Voice Lock（音色锁定）**：每个角色在前期固定 1–2 句音色描述符（音高、共鸣、口音、语速、压力下音色变化），只在有台词的镜头原样贴入 `AUDIO`，无台词角色明确声明保持闭嘴静止 `[OFFICIAL-DOC]`。
3. **强制关闭自动配乐与字幕**：`Diegetic SFX only. No music. No subtitles.` 为必写底线（成片配乐全部留给后期，生成的音乐会毁掉剪辑节奏） `[OFFICIAL-DOC]`。
4. **跨镜接缝黑科技**：下一镜回答上一镜时，在音频上下文中填入 `Prior audio context only, not visual content: "上一句台词尾部"`，帮助模型对齐情绪与开口节奏，同时严防模型把上一句台词里提到的名词“画进当前画面” `[OFFICIAL-DOC]`。

### 3.7 工业化迭代、内容审核卫生与后期止损

1. **单变量外科手术迭代 & 10–15 次止损法则**：每次修改只改 **1 个变量**并记入日志；如果连改 10–15 次仍不成立，问题不在措辞而在镜头复杂度超载或资产没锁死——立刻**拆镜、删动作或换角度** `[OFFICIAL-DOC]`。
2. **内容审核（NSFW/安全）防误杀辞典**：
   - **绝对禁止在任何语言中出现数字年龄**（`20yo`、`18岁` 等会直接触发更严厉的未成年人内容审查误杀），改用外貌/阅历/衣着/行为体现年龄感 `[OFFICIAL-DOC]`；
   - 规避易触发误杀的词：`dark` → `low key`，`jolting` → `rapid motion`，枪械/炸药等装置用中性材料与工业功能词描述 `[OFFICIAL-DOC]`。
3. **逐帧审片、首尾 0.5 秒预设裁剪与废片捞金（Salvage）**：生成视频每帧独立采样，存在单帧手脸闪烁风险，必须按帧 J/K/L 细审；模型开头结尾各 0.5 秒容易漂移，分镜设计时预留余量用于剪辑裁切；对总体报废的视频片段先抽检 1–3 秒可用局部（如精准的眼神反应、手部特写插入镜头），可显著回收算力成本 `[DOCU-SELF-REPORT]`。

---

## 四、批判性复盘：Hell Grind 内部 6 大矛盾点与跨模型泛化修正

在把 Hell Grind 公开资料直接照搬前，深度核查发现其内部文档与早期生成记录之间存在 **6 处显著矛盾**。本调研先做消解与修正，再注入通用 Skill：

| 维度 | Hell Grind 内部冲突双方 | 冲突根因 | 本报告裁决与通用 Skill 修正方案 |
|---|---|---|---|
| **1. 提示词长度与角色描述密度** | Brief 称“每次把完整描述符逐字贴入，单条 3,000–4,000 词”；而 `CINEDANCE V4` 要求“只写最少关键锚点，不要用文字覆盖参考图”；`LIRA` 要求图像提示词“80–150 词” | 不同输入模态（纯文生 vs 图生首帧 vs 多图参考 R2V）下文本权重分配完全不同 | **按注入模式分级控制**：<br>• `T2I` 图像：80–180 词；<br>• `Start-Frame I2V`：只写运动/运镜/表演/声音，不重复外观；<br>• `Multi-Ref R2V`：紧凑身份锚点 + 当前状态 + 动作关键道具 + `"100% matches reference"`（重调度与表演密度，禁冗长五官百科）；<br>• `Pure T2V`：逐字粘贴完整锁定外貌描述。 |
| **2. 数字年龄禁用 vs 旧模板示例** | Brief 后段明确警告 `"Never write age in any language"`；但 `CINEDANCE_HIGGSFIELD_SKILL.md` 与 `ACTING_SKILL.md` 旧示例里仍出现 `"20yo"`、`"[Age]"`、`"60-year-old"` | 技能模板撰写早于项目大规模踩坑总结，未同步回溯清洗 | **设为硬阻断卫生规则**：一切生图/生视频提示词与音色锁中**严禁出现数字年龄**，全部替换为可见生理与履历特征（如 `weathered adult`、`lined face`、`lean young-adult frame`）。 |
| **3. 负向约束（Negative）的写法** | `LIRA` 主张图像生成完全正向描述；`Scene 25` 5 月实测仍在末尾堆 `Negative: no ...`；`Brief` 用 `POSITIVE CONSTRAINTS`；`CINEDANCE V4` 主张行内局部否定锁 | 模型会对独立长串否定词产生注意力逆向召唤（Pink Elephant 效应） | **采用“正向契约为主 + 高风险局部行内锁”**：优先写期望画面，仅在紧邻高风险参数旁附 1 条短锁（如 `Faces remain in deep shadow; no flat front light.`）；仅图像局部修图保留 `Remove X` + 填充物描述。 |
| **4. 角色表要不要加胶片颗粒与电影光** | Brief 强调角色表必须 `"boring on purpose"`、平光、绝不烤入胶片颗粒和镜头感；`LIRA` 的 3 面板角色表模板却自带方向性影棚光与 `Kodak Vision3 250D film grain` | “角色身份基底表（Identity Base）”与“关键帧造型图（Look Frame）”混用同一模板 | **严格职责分离**：<br>• **身份基准三面板**（用于跨场景复用）：中性灰底、均匀柔和布光、真实毛孔、清晰眼神高光，**零重颗粒/零强烈调色/零变形镜头感**；<br>• **关键帧/定妆造型帧**：才承载场景光比、色调与胶片质地。 |
| **5. 12 行固定 Style Prefix 与具体场次冲突** | 置顶 12 行底座写死 `Natural light only`、`Every person moving from frame one`、`8K`、`24fps`；但实际夜景霓虹戏不是自然光，1 秒定场广角要求静止而非第 1 帧都在动，且 UI 已选分辨率帧率 | 早期用文本暴力对齐画风，后期平台 UI 与动态场次出现矛盾 | **拆解为模块化 `Look & Technical Contract`**：只保留与当前场次不冲突的维度；UI 已控参数（`16:9 / 21:9 / 4K / 24fps / 时长`）从正文剥离（除非驱动多镜总时长）。 |
| **6. 平台与模型强绑定** | 原生体系深度绑定 `Higgsfield`、`Seedance 2.0`、`Soul Cinema` 与 `@图片1` 语法 | 无法直接服务 `Kling`、`Veo`、`Sora`、`Runway`、`Wan`、`Vidu` 等跨平台用户 | **抽象为“语义角色表 + 多模型适配层”**：底层统一用 `@CHAR_ID` / `@LOC_ID` 语义角色与 `inherit/exclude` 契约，输出层提供面向不同视频模型槽位/时长的格式转换。 |

---

## 五、从调研结论到跨 Agent 通用 Skill 的映射设计

基于以上实证，我们在 `.agents/skills/cinema-ai-video-prompt-director/` 构建跨 Agent 通用专业提示词生成与优化 Skill，所有设计一一溯源：

| 调研核心结论 | Skill 对应落地点 | 解决的用户痛点 |
|---|---|---|
| 画布 `Main Characters/Locations/Props/Secondary` 分类与 `inherit/exclude` 机制 | `references/01-reference-dependency-matrix.md` + 输出层必选“参考依赖评估表” | 彻底解决“小白只知道写视频提示词、不知道该准备什么参考图、也不知道怎么生成参考图”的盲区 |
| 无头正面全身三图表、Boring Base、单图局部蒙版修图、状态拆分、3/4 视角场景与反打 | `01-reference-dependency-matrix.md` 内置 8 套可直接生图/修图的参考图提示词模板 | 解决跨镜头换脸、服装回退、场景变壁纸、群演克隆军团 |
| `CINEDANCE V4` 12–15 块骨架、GEO 地图、首帧占用、FOV 光学决策树、多镜硬切 | `references/02-video-prompt-architecture.md` & `04-optics-lighting-physics-audio.md` | 解决空间瞬移、焦段漂移、打光平淡、物理漂浮与音画窜台 |
| `ACTING_SKILL` 5 支柱、肌肉/微动作翻译表、Eye Life、Business、0–5 级双真实 | `references/03-acting-emotion-direction.md` | 解决人物木讷、假笑、死鱼眼、只会按台词做鬼脸 |
| 6 大矛盾消解 + 审核安全词典 + 单变量外科修复 + 10–15 次止损法 | `references/05-qa-audit-and-iteration-playbook.md` & `scripts/lint_video_prompt.py` | 解决老手返工无头绪、新手被审核误杀、无效盲目抽卡烧钱 |
| 小白与专业导演双兼容 | `SKILL.md` 三模式路由（引导直出 / 剧本建库 / 提示词医生）+ `templates/` | 小白 1 句话也能出电影级全套方案（含参考图提示词），专业团队可直接建资产库 |
