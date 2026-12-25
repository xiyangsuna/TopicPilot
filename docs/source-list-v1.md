# 自媒体 Agent 平台 · 首批 30 源清单 v1（已验活）

> 赛道：AI 工具实测 / 效率省钱（默认·待确认）｜验活时间：2026-12-25T09:04:12+08:00（Asia/Shanghai）｜方法：`curl -sS -L --max-time 20`，可识别 UA；通过 = HTTP 200 + 正文可解析为 XML + ≥1 条 item/entry。403/429/HTML/404 候选直接淘汰，不绕反爬、不伪装 UA。

## 配比总览

```mermaid
pie title 首批 30 源配比
    "官方一手" : 6
    "科技媒体" : 6
    "社区讨论" : 6
    "中文创作者生态" : 6
    "对标/GitHub releases" : 4
    "用户导入" : 2
```

| 类别 | 名额 | 验活通过 |
|---|---:|---:|
| 官方一手 | 6 | 6 |
| 科技媒体 | 6 | 6 |
| 社区讨论 | 6 | 6 |
| 中文创作者生态 | 6 | 6 |
| 对标/GitHub releases | 4 | 4 |
| 用户导入 | 2 | 2 |
| **合计** | **30** | **30** |

> G0 门禁「源验活通过 ≥20」：本清单 30/30 通过，待 sang 增删确认（SM-006）。用户导入 2 个为已验活示例 feed 占位，可替换为 sang 自有导入源，替换后重新验活。

## 官方一手（6）

| # | 名称 | Feed URL | 通道 | 条目数 | 最新条目（验活时） |
|---|---|---|---|---:|---|
| SM-SRC-001 | OpenAI News | https://openai.com/news/rss.xml | L1 RSS | 1492 | Animating worlds |
| SM-SRC-002 | Google DeepMind Blog | https://deepmind.google/blog/rss.xml | L1 RSS | 100 | Bringing real-time security oversight to AI agents |
| SM-SRC-003 | Google AI Blog | https://blog.google/technology/ai/rss/ | L1 RSS | 20 | 70 of our most helpful tips and prompts of 2026 |
| SM-SRC-004 | Hugging Face Blog | https://huggingface.co/blog/feed.xml | L1 RSS | 100 | Up to 4.5x faster LFM3 on laptops and phones with DFlash2 drafters |
| SM-SRC-005 | NVIDIA Blog | https://blogs.nvidia.com/feed/ | L1 RSS | 18 | Into the Omniverse: How Developers Turn Ideas Into Simulations With Fr |
| SM-SRC-006 | GitHub Blog | https://github.blog/feed/ | L1 RSS | 10 | What if your data analytics agent can learn in between requests? |

## 科技媒体（6）

| # | 名称 | Feed URL | 通道 | 条目数 | 最新条目（验活时） |
|---|---|---|---|---:|---|
| SM-SRC-007 | TechCrunch AI | https://techcrunch.com/category/artificial-intelligence/feed/ | L1 RSS | 20 | In defense of OpenAI’s anti-capitalist poet AI agents |
| SM-SRC-008 | The Verge AI | https://www.theverge.com/rss/ai-artificial-intelligence/index.xml | L1 RSS | 10 | Rabbit R1 gets a ‘rebirth’ with OS3 software overhaul |
| SM-SRC-009 | MIT Technology Review | https://www.technologyreview.com/feed/ | L1 RSS | 10 | AI is giving people an extreme case of future shock |
| SM-SRC-010 | Ars Technica AI | https://arstechnica.com/ai/feed/ | L1 RSS | 20 | "Avoid Americanisms": Drowning in AI complaints, UK judge suggests bet |
| SM-SRC-011 | WIRED AI | https://www.wired.com/feed/tag/ai/latest/rss | L1 RSS | 10 | The Year the Internet Learned to Stop Worrying and Love Fake Content |
| SM-SRC-012 | ZDNET AI | https://www.zdnet.com/topic/artificial-intelligence/rss.xml | L1 Atom | 25 | Whoop wants its AI agent to talk to your doctor – here’s how |

## 社区讨论（6）

| # | 名称 | Feed URL | 通道 | 条目数 | 最新条目（验活时） |
|---|---|---|---|---:|---|
| SM-SRC-013 | Hacker News Front Page (hnrss) | https://hnrss.org/frontpage | L1 RSS（hnrss 公开服务） | 20 | Ombrine – a web browser written from scratch in Go |
| SM-SRC-014 | Hacker News AI Tool (hnrss) | https://hnrss.org/newest?q=AI+tool | L1 RSS（hnrss 公开服务） | 20 | He Built an AI Tool to Fix Networks. Hackers Turned It into a Weapon |
| SM-SRC-015 | Product Hunt | https://www.producthunt.com/feed | L1 Atom | 50 | 21st |
| SM-SRC-016 | Lobsters | https://lobste.rs/rss | L1 RSS | 25 | Happy Holidays to you and all of your folks |
| SM-SRC-017 | DEV Community AI | https://dev.to/feed/tag/ai | L1 RSS | 12 | OpenAI-Compatible API Guide: Change the Base URL, Keep Your Code |
| SM-SRC-018 | Towards Data Science | https://towardsdatascience.com/feed | L1 RSS | 20 | I Spent 2026 Evaluating 39 OCR Engines on 6 Tasks |

## 中文创作者生态（6）

| # | 名称 | Feed URL | 通道 | 条目数 | 最新条目（验活时） |
|---|---|---|---|---:|---|
| SM-SRC-019 | 少数派 | https://sspai.com/feed | L1 RSS | 10 | 30 岁开始的养老计划，为了 80 岁还能独立拉屎 |
| SM-SRC-020 | 量子位 | https://www.qbitai.com/feed | L1 RSS | 10 | 芯、光、屏首次同步升级！海信E8T系列发布，“十年最强影游旗舰”登场 |
| SM-SRC-021 | IT之家 | https://www.ithome.com/rss/ | L1 RSS | 60 | 曝黑客用智能体攻击或探测 51 个美国政府机构，还成功入侵国防供应商 |
| SM-SRC-022 | 虎嗅 | https://www.huxiu.com/rss/0.xml | L1 RSS | 38 | 主政西安11个月，蒿慧杰留下了什么？ |
| SM-SRC-023 | 爱范儿 | https://www.ifanr.com/feed | L1 RSS | 20 | 早报｜曝京东方获批量产iPad Air OLED/OpenAI揭秘Agent用中文求婚办婚礼/高盛：明年消费电子还要涨 |
| SM-SRC-024 | InfoQ 中文 | https://www.infoq.cn/feed | L1 RSS | 20 | 从试点到价值兑现：2026年企业AI落地的五大关键转向 |

## 对标/GitHub releases（4）

| # | 名称 | Feed URL | 通道 | 条目数 | 最新条目（验活时） |
|---|---|---|---|---:|---|
| SM-SRC-025 | Ollama Releases | https://github.com/ollama/ollama/releases.atom | L1 Atom（GitHub releases） | 10 | v0.40.26 |
| SM-SRC-026 | Dify Releases | https://github.com/langgenius/dify/releases.atom | L1 Atom（GitHub releases） | 10 | v1.21.0 |
| SM-SRC-027 | n8n Releases | https://github.com/n8n-io/n8n/releases.atom | L1 Atom（GitHub releases） | 10 | v2 |
| SM-SRC-028 | Open WebUI Releases | https://github.com/open-webui/open-webui/releases.atom | L1 Atom（GitHub releases） | 10 | v0.14.3 |

## 用户导入（2）

| # | 名称 | Feed URL | 通道 | 条目数 | 最新条目（验活时） |
|---|---|---|---|---:|---|
| SM-SRC-029 | Simon Willison（导入示例·可替换） | https://simonwillison.net/atom/everything/ | L5 用户导入（示例 feed，导入后按 L1 抓取） | 30 | Sharing SQLite databases with others on dbshare.town (Datasette Advent |
| SM-SRC-030 | One Useful Thing（导入示例·可替换） | https://www.oneusefulthing.org/feed | L5 用户导入（示例 feed，导入后按 L1 抓取） | 20 | Machines I Built in My Sleep |

## 验活淘汰记录（未入选，不绕反爬）

| 候选 | 结果 | 处置 |
|---|---|---|
| Anthropic News RSS | 404 HTML | 淘汰，不猜测其他路径冒充官方 feed |
| Microsoft AI Blog feed | 410 HTML | 淘汰 |
| Meta AI Blog RSS | 200 但返回 HTML 非 XML | 淘汰 |
| VentureBeat AI feed | 429 安全检查页 | 淘汰，不绕 |
| Indie Hackers feed | 403 | 淘汰，不绕 |
| Reddit r/artificial RSS | 404 | 淘汰 |
| 36氪 feed | 200 但返回 HTML 非 XML | 淘汰 |
| 机器之心 RSS | 200 但返回 HTML 非 XML | 淘汰 |
| 雷锋网 feed | 502 | 淘汰 |
| 极客公园 RSS | 403 | 淘汰，不绕 |
| Ben's Bites feed | 404 | 淘汰 |

## 已验活替补（未计入 30，sang 增删时可换入）

| 名称 | Feed URL | 首轮验活 |
|---|---|---|
| Apple Machine Learning | https://machinelearning.apple.com/rss.xml | 200 XML，10 条 |
| The Decoder | https://the-decoder.com/feed/ | 200 XML，10 条 |
| 钛媒体 | https://www.tmtpost.com/feed | 200 XML，19 条 |
| 阮一峰的网络日志 | https://www.ruanyifeng.com/blog/atom.xml | 200 XML，3 条 |
| LangChain Releases | https://github.com/langchain-ai/langchain/releases.atom | 200 Atom，10 条 |
| ComfyUI Releases | https://github.com/comfyanonymous/ComfyUI/releases.atom | 200 Atom，10 条 |
| Latent Space | https://www.latent.space/feed | 200 XML，20 条 |

## 治理与边界

- 限速默认·待确认：RSS 1 次/15min/源；403/429 立即退避并降健康度，连续失效 7 天自动停用（kickoff-pack §2.3）。
- Hacker News 两源经 hnrss.org 公开 RSS 服务，非 HN 官方 feed，存在第三方依赖；失效时降权并以替补源补位。
- 本清单只证明验活时点 feed 可达且含条目；源站条款/robots 复核属 SM-005 后续项，正式定时抓取前补齐，不在本清单中冒充已审。
- 机器可读版：`source-list-v1.json`（含每源 http_status/content_type/item_count/latest_item_title/latest_item_date/checked_at）。
