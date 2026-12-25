# 自媒体多 Agent 平台 — OpenSpec 能力拆分大纲

> 状态：大纲（2026-12-25），方案阶段，未写代码。方案 `design-2026-12-24.md` 缺 OpenSpec 式能力拆分，本文件补齐大纲层；正式规格在 M0 工单 SM-008 中由本大纲展开。
> 读法：每个能力 = 一个可独立验收的 spec 单元；「需求」用 SHALL 句式、「场景」用 Given/When/Then 骨架，只定行为契约不定实现。默认数值均标「默认·待确认」，与开工包 `kickoff-pack-2026-12-25.md` §2 同源。

```yaml
spec_style: openspec-outline
capabilities:
  - sm-source-ingestion      # 源订阅与合法抓取
  - sm-evidence-store        # 原始证据与溯源
  - sm-topic-distillation    # 去重聚类与选题卡
  - sm-draft-and-review      # 提纲脚本与双重审查
  - sm-publish-and-metrics   # 人工发布登记与回填
  - sm-weekly-calibration    # 周复盘与权重校准
  - sm-run-budget-observability  # 运行编排/预算/评测观测
  - sm-workbench-frontend    # 前端工作台
out_of_scope_mvp: [自动发文, 刷量, 绕验证码/反爬, 多用户, 多赛道, 付费墙内容抓取]
```

## 能力关系图

```mermaid
flowchart LR
    ING[sm-source-ingestion] --> EV[sm-evidence-store]
    EV --> TOP[sm-topic-distillation]
    TOP --> DR[sm-draft-and-review]
    DR --> PUB[sm-publish-and-metrics]
    PUB --> CAL[sm-weekly-calibration]
    CAL -.源权重/打分权重.-> ING
    CAL -.-> TOP
    RUN[sm-run-budget-observability] --- ING
    RUN --- TOP
    RUN --- DR
    FE[sm-workbench-frontend] --- TOP
    FE --- DR
    FE --- PUB
```

---

## 1. sm-source-ingestion（源订阅与合法抓取）

- **目的**：按订阅清单经合法通道抓取，Collector 角色的全部行为契约。
- **需求（SHALL）**：
  - 系统 SHALL 只经 L1 RSS / L2 官方 API / L3 RSSHub 自托管 / L4 公开网页（Crawl4AI）/ L5 用户导入 / L6 授权只读六级通道抓取（方案 §5.1）。
  - 系统 SHALL 对每源独立限速（默认·待确认：RSS 1 次/15min、网页 1 次/分钟/域名），并遵守 robots.txt 与官方 API 配额。
  - 系统 SHALL 以 `source_id | canonical_url | content_hash` 为幂等键，重复抓取只更新 `last_seen_at`，不重复入库不重复计费。
  - 系统 SHALL 在 403/429 时退避并降低源健康度，退避重试上限 3 次，超限标记 dead 并告警。
  - 系统 SHALL NOT 绕验证码/反爬、伪装指纹批量抓、轮换代理规避封禁、抓付费墙后内容。
- **场景骨架**：
  - Given 源返回 429，When 本轮抓取，Then 退避并降健康度，本轮其余源不受影响，运行终态可为 partial。
  - Given 同一 URL 内容未变，When 再次抓取，Then 不产生新证据条目、不重复计费。
- **数据**：`sm_sources`；适配接口 `fetch(source) -> Evidence[]`（薄适配，换抓取器不动上层）。

## 2. sm-evidence-store（原始证据与溯源）

- **目的**：原始证据先落库再分析，任何结论可回溯。
- **需求（SHALL）**：
  - 系统 SHALL 为每条证据保存 `source_url / fetched_at / content_hash / raw_snapshot / channel_level / license_note`，原始快照不可覆盖。
  - 系统 SHALL 支持按 topic_id 查询其全部引用证据，前端可点开原文。
  - 系统 SHALL 对用户导入材料标注导入来源，与抓取证据同等溯源。
- **场景骨架**：
  - Given 一张选题卡，When 查询证据，Then 返回全部 evidence_id 对应原文链接与抓取时间，溯源率可机检为 100%。
- **数据**：`sm_evidence`、`sm_topic_evidence`。

## 3. sm-topic-distillation（去重聚类与选题卡）

- **目的**：Analyst 蒸馏出每日 10 张带证据、可解释的选题卡。
- **需求（SHALL）**：
  - 系统 SHALL 三层去重：URL 规范化 → 内容 hash 精确重 → 向量语义近重（阈值默认·待确认 0.92，近重保留最早来源并互链）。
  - 系统 SHALL 按热度/账号契合/新颖度/可做性打分、风险扣分（权重默认·待确认见开工包 §2.7），输出方案 §6 选题卡 JSON 结构。
  - 系统 SHALL 为每卡给出 why_now、证据引用、风险说明与制作成本估计；无证据支撑的卡 SHALL NOT 产出。
  - 系统 SHALL 在证据不足时扩大源范围或降级 partial 并说明，SHALL NOT 以「证据不足」为终态死胡同。
  - 系统 SHALL 记录人工选 1 与其余卡的 dropped 原因，作为校准输入。
- **场景骨架**：
  - Given 当日证据池，When 定时轮次（默认·待确认 08:00）运行，Then 产出 10 张卡或 partial+缺口说明，重复选题率可量测。
- **数据**：`sm_topics`、`sm_topic_evidence`；复用 `viral-topic-distill` 与小红书选题 skills，只编排不重写。

## 4. sm-draft-and-review（提纲脚本与双重审查）

- **目的**：Writer 出稿、Critic 把关、人工审批，三段缺一不可。
- **需求（SHALL）**：
  - 系统 SHALL 由选定选题卡生成提纲/脚本/标题备选/素材清单，引用证据必须带来源标注，SHALL NOT 抄原文段落或夸大承诺。
  - Critic SHALL 审查合规、去 AI 味、事实与引用、平台敏感词；无来源结论、医疗/金融/收益承诺类内容 SHALL 打回或强制风险标注。
  - 草稿 SHALL 经人工审批后才进入发布登记；审批决定与版本 SHALL 留痕。
- **场景骨架**：
  - Given 草稿含无来源数据结论，When Critic 审查，Then 打回并给出修改意见，不进入人工审批队列。
- **数据**：`sm_drafts`（多版本）、`sm_reviews`；复用 `xhs-humanize-compliance`。

## 5. sm-publish-and-metrics（人工发布登记与回填）

- **目的**：Publisher 只做排期与登记，发布永远人工；回填数据真实完整。
- **需求（SHALL）**：
  - 系统 SHALL NOT 自动发文（MVP）；SHALL 提供发布前检查单、排期提醒与人工发布登记（平台/时间/链接）。
  - 系统 SHALL 支持发布后 24h/72h/7d 三时点回填（默认·待确认）：播放/点赞/收藏/评论/涨粉，来源标注 manual/api。
  - 系统 SHALL 对缺失回填标注缺失，SHALL NOT 填零冒充。
- **场景骨架**：
  - Given 已登记发布，When 到达回填时点，Then 生成回填任务；未回填在周复盘中显式列为缺口。
- **数据**：`sm_publications`、`sm_metrics`。

## 6. sm-weekly-calibration（周复盘与权重校准）

- **目的**：用真实回填数据校准源权重与打分权重，产出可比基线。
- **需求（SHALL）**：
  - 系统 SHALL 每周产出复盘报告：出卡数、选中率、发布数、回填表现（中位数口径）、成本、制作耗时、源健康度。
  - 系统 SHALL 基于回填表现调整源权重与打分权重，调整 SHALL 留痕且次周生效。
  - 系统 SHALL 计算选题命中率（超账号自身中位表现的发布占比）并逐周对比；样本量 SHALL 随结论一并标注。
  - 系统 SHALL NOT 承诺涨粉/变现结果；结论只报过程与真实数据。
- **场景骨架**：
  - Given 一周回填数据齐全，When 生成复盘，Then 权重调整建议带数据依据，经人工确认后生效。
- **数据**：`sm_memory`（账号定位/风格/源权重）；复用 `xhs-schedule-review`、`xhs-monetization-backsolve`。

## 7. sm-run-budget-observability（运行编排/预算/评测观测）

- **目的**：六角色确定性状态机编排、预算硬上限、全程可见可评测。
- **需求（SHALL）**：
  - 系统 SHALL 以确定性状态机驱动 Planner→Collector→Analyst→Writer→Critic→Publisher，复用 CommercePilot 内核；每步 todo/工具调用/观察/反思可见。
  - 系统 SHALL 支持一句话手动触发与定时触发，触发带 Idempotency-Key，异步 job 化，重启中断标记 `failed/interrupted_by_restart`。
  - 系统 SHALL 执行预算守卫：单轮上限默认·待确认 30 credits、14 天 ≤300 含重试；超限在节点边界停并报 partial，不自动加额。
  - 系统 SHALL 记录每轮 trace/成本/质量分（复用 CommercePilot 评测与观测），终态为 verified/partial+置信度。
  - API SHALL 统一错误形 `{code, message, detail}` + `x-request-id`（路径草案见方案 §8）。
- **场景骨架**：
  - Given 本轮预算将超限，When 到达节点边界，Then 停止后续节点并返回 partial 与已花成本。
- **数据**：`sm_runs`。

## 8. sm-workbench-frontend（前端工作台）

- **目的**：精品工作台呈现全闭环，证据可点开、口径可见。
- **需求（SHALL）**：
  - 系统 SHALL 提供页面：今日选题（10 卡台账）/ 证据库 / 草稿编辑+审批 / 排期日历 / 回填与周复盘 / 源管理与健康度。
  - 系统 SHALL 遵循 premium-frontend-workbench 标准：白底台账风、单主色、8px 间距、KPI 口径可见、截图验收；普通用户主区 SHALL NOT 出现 raw JSON。
  - 系统 SHALL 在等待态展示可见进度（todo/工具调用/反思），SHALL NOT 静默卡住。
- **场景骨架**：
  - Given 当日 10 卡已产出，When 打开今日选题页，Then 每卡的分数构成、证据入口、风险说明一屏可核。
- **技术栈**：React+Vite+TS+Tailwind+shadcn/ui+TanStack+Recharts（与 AI 数据工作台 v4 一致）。

---

## 展开顺序（M0 SM-008 之后）

| 顺序 | 能力 | 理由 |
|---|---|---|
| 1 | sm-source-ingestion + sm-evidence-store | M1 地基，源验活（SM-005）结果直接喂规格 |
| 2 | sm-topic-distillation + sm-run-budget-observability | 每日 10 卡主链路与预算守卫 |
| 3 | sm-workbench-frontend（今日选题/证据库先行） | G1 出卡门需要可视验收面 |
| 4 | sm-draft-and-review + sm-publish-and-metrics | M2 闭环 |
| 5 | sm-weekly-calibration | M3，依赖真实回填数据形态 |
