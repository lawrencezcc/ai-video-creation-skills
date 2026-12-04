# Shot Output Package Template (Single Shot / Beat Deliverable)

Use this template for every single-shot output (Modes A, B, and C). Explain clearly in the user's language; write generation prompts in the routed language (pure structured Chinese for Chinese-dialogue/period scripts on bilingual models; crisp cinematic English for Western-first models).

---

## 1. 创作方案摘要 (Shot Brief)
- **工作模式**：`Mode A (引导直出)` / `Mode B (剧本拆镜)` / `Mode C (提示词外科修复)`
- **目标模式与模型**：`[Multi-Ref R2V / Start-Frame I2V / Pure T2V]` · 推荐适配 `[Seedance 2.0/2.5 / Kling Omni / Veo 3 / Sora 2 / Runway Gen-4]`
- **镜头叙事功能**：[一句话说明观众在本镜需要理解、感受或发现什么，以及尾帧落点]

---

## 2. 依赖参考素材评估表 (Reference Dependency Assessment)

| 优先级 | 资产 `@TAG` | 参考类型 | 角色职责 | 必须继承 (`inherit`) | 严格排除 (`exclude`) | 当前状态 |
|---|---|---|---|---|---|---|
| **P0** | `@char_...` | 角色身份基准表（无头正面+背面+3/4大特写） | 锁定主角外貌、比例、服装 | 五官骨相、发型、身形、当前服装版本 | 灰棚底、影棚平光、站立姿势、三图排版 | ⬜ 待生成 / ✅ 已有 |
| **P0** | `@loc_...` | 3/4 视角场景空间板 | 锁定建筑结构、材质与主光源方向 | 空间布局、地标物位置、材质纹理、光向逻辑 | **禁止当首帧**、排除原构图、机位与调色 | ⬜ 待生成 / ✅ 已有 |
| **P1** | `@char_..._state` | 角色状态变体 / `@prop_...` 道具表 | 锁定湿水/战损/道具持握或前后形态 | 本镜特定状态与道具材质尺度 | 灰棚底与无关动作 | ⬜ 按需生成 |
| **P1** | `@audio_voice_...` | 角色音色声纹参考（默认非卡点生成） | 锁定说话角色纯音色基线（5–10s 干声） | 音高、共鸣质地、成人年龄感声线 | 样音台词词句、平直读稿情绪、配乐 | ⬜ 默认生成 / ⏭️ 跳过兜底 |

> **参考资产前置说明**：如尚未准备参考图，请先使用第 3 节提示词生成 **P0 级参考资产**，上传至视频模型对应槽位后再粘贴第 4 节视频提示词，可显著提升跨镜头一致性。

---

## 3. 可直接生图 / 修图的参考资产提示词 (Ready-to-Use Reference Prompts)

*(Output one block per missing P0/P1 asset, specifying recommended image model + UI Aspect & Resolution)*

### 3.1 `[资产 @TAG]` — [资产名称与类型]
- **推荐模型**：默认首选 `Seedream 5.5` (`doubao-seedream-5-5`) *(角色 / 场景 / 道具 / 修图统一首选)*；备选 `General image Pro / Nano Banana Pro` *(局部微创修图)*、`Soul Cinema` *(21:9 电影感场景)*、`GPT Image 2` *(复杂文字/换装)*
- **UI 参数**：画幅 `[16:9 / 21:9 / 1:1]` · 分辨率 `[2k / 4k]`（请勿写入提示词正文）
```text
[Complete, ready-to-paste T2I or Surgical-Edit prompt]
```

---

## 4. 最终视频生成提示词 (Production Video Prompt)

- **提示词模式**：`[Multi-Ref R2V / Start-Frame I2V / Pure T2V]`
- **建议上传参考槽位**：`[Image 1 = @loc_..., Image 2 = @char_...]`
```text
[Clean, copy-ready production video prompt (in routed EN or pure structured ZH) following the director skeleton or model-adapted wrapper]
```

---

## 5. 平台参数卡 & 单变量调优指南 (Params & Surgical Troubleshooting)

- **建议 UI 参数**：画幅 `[16:9 / 21:9 / 9:16]` · 时长 `[8s / 10s / 12s / 15s]` · 画质 `[1080p / 4K]` · 音频 `[开启（仅环境音/对白，关闭配乐）]`
- **本镜最可能出现的 2 个风险与 1 行外科修复法**：
  1. **若出现 [风险 1，如眼神呆滞 / 背景切歪]**：不要全盘重写！只改 `[具体块名]` 的这一句：`"[精确替换句]"`。
  2. **若出现 [风险 2，如动作过载 / 位置互换]**：先保留 1 秒定场或将镜头拆为 `[前动作 + 后反应]` 两镜，再继续迭代。
  3. **10–15 次止损线**：同一问题连续修改超过 2 次无改善，请回到第 2 节检查或重做参考资产。
