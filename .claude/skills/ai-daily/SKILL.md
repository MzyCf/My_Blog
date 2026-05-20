---
name: ai-daily-news
description: Fetches AI news from smol.ai RSS, intelligently summarizes and categorizes, and generates a Hexo blog post in source/_posts/. Use when the user asks about AI news, daily tech updates, or wants a news roundup published to the blog.
---

# AI Daily News — Blog Post Generator

从 smol.ai 抓取 AI 行业新闻，智能摘要分类后，生成符合本 Hexo 博客格式的 Markdown 推文，保存到 `source/_posts/`。

## Quick Start

```bash
# 昨天的资讯
昨天AI资讯

# 指定日期
2026-01-13的AI新闻

# 筛选分类
昨天的模型发布相关资讯
```

## Workflow

Copy this checklist to track progress:

```
Progress:
- [ ] Step 1: Parse date from user request
- [ ] Step 2: Fetch RSS from smol.ai
- [ ] Step 3: Fetch X/Twitter content from tracked accounts
- [ ] Step 4: Check if content exists for target date
- [ ] Step 5: Extract and analyze all content (RSS + X)
- [ ] Step 6: Generate Hexo blog post and save to source/_posts/
```

---

## Step 1: Parse Date

| User Input | Target Date | Calculation |
|------------|-------------|-------------|
| "昨天AI资讯" | Yesterday | today - 1 day |
| "前天AI资讯" | Day before yesterday | today - 2 days |
| "2026-01-13的新闻" | 2026-01-13 | Direct parse |
| "今天的AI动态" | Today | Current date |

**Date format**: Always use `YYYY-MM-DD` internally.

---

## Step 2: Fetch RSS

```bash
python .claude/skills/ai-daily/scripts/fetch_news.py
```

Check available dates:

```bash
python .claude/skills/ai-daily/scripts/fetch_news.py --date-range
```

---

## Step 3: Fetch X/Twitter Content (Optional)

Fetches recent tweets from tracked AI accounts via [twitterapi.io](https://twitterapi.io) — the dedicated skill at `../twitterapi-io/SKILL.md`.

### Requirements

- **API Key**: Set `TWITTERAPI_IO_KEY` environment variable (get from https://twitterapi.io/dashboard)
- **Tracked accounts**: Defined in `x_accounts.json` — curated list of AI researchers, builders, and official accounts

### Run the fetch script

```bash
# Fetch all tracked accounts
python .claude/skills/ai-daily/scripts/fetch_x_tweets.py

# Filter by date
python .claude/skills/ai-daily/scripts/fetch_x_tweets.py --since 2026-05-19

# Single account
python .claude/skills/ai-daily/scripts/fetch_x_tweets.py --account karpathy

# Only researchers
python .claude/skills/ai-daily/scripts/fetch_x_tweets.py --type researchers
```

### If API key not set

Skip this step gracefully — the blog post will use RSS-only content. Inform the user:

```markdown
X/Twitter 内容已跳过（TWITTERAPI_IO_KEY 未设置）

仅使用 smol.ai RSS 生成日报。
```

### Account groups tracked

| Group | Accounts |
|-------|----------|
| **Official** | OpenAI, AnthropicAI, GoogleDeepMind, StanfordHAI, MIT_CSAIL |
| **Researchers** | @geoffreyhinton, @yoshua_bengio, @ilyasut, @demishassabis, @DrJimFan, @karpathy, @timnitGebru, @mustafasuleyman, @jeremyphoward |
| **Builders** | @linusekenstam, @mattshumer_, @mckaywrigley, @OfficialLoganK, @simonw, @shl, @skirano, @ammaar |

Edit `x_accounts.json` to customize.

---

## Step 4: Check Content

### When Content Exists

Continue to Step 5.

### When Content NOT Found

If BOTH RSS and X have no content for the target date:

```markdown
抱歉，2026-01-14 暂无资讯

可用日期范围: 2026-01-10 ~ 2026-01-13

建议:
- 查看 2026-01-13 的资讯
- 查看 2026-01-12 的资讯
```

---

## Step 5: Extract and Analyze Content

Use built-in Claude AI capabilities to analyze BOTH RSS and X content:

1. **Extract full content** from RSS entry and X tweets
2. **Generate summary** — 4–6 key takeaways covering both sources
3. **Categorize** items:
   - 模型发布 (Model Releases)
   - 产品动态 (Product Updates)
   - 研究论文 (Research Papers)
   - 工具框架 (Tools & Frameworks)
   - 融资并购 (Funding & M&A)
   - 行业事件 (Industry Events)
   - **X平台动态** (X/Twitter Highlights) — notable tweets from tracked accounts
4. **Extract keywords** — companies, products, technologies
5. **X content curation**: pick the 5–10 most insightful tweets by engagement or substance, group by theme. **Bilingual display required**: first line in natural Chinese translation, then `原文：{original text}` below. Technical terms kept in original form with Chinese parenthetical notes on first use

---

## Step 6: Generate Hexo Blog Post

Output MUST follow the [blog post format](references/output-format.md) and be saved to `source/_posts/`.

### File Naming

`source/_posts/AI资讯日报-YYYY-MM-DD.md`

Example: `source/_posts/AI资讯日报-2026-05-20.md`

### Front Matter Rules

```yaml
---
title: AI资讯日报 · YYYY年M月D日
date: YYYY-MM-DD HH:MM:SS
update: YYYY-MM-DD HH:MM:SS
tags:
  - AI
  - 资讯
  - 日报
categories:
  - 资讯
cover: /img/ai-daily-cover.jpg
---
```

- `date` and `update` use the target date at 08:00:00
- `tags` include "AI", "资讯", "日报" plus 3–5 topic-specific tags; add "X平台" if X content is included
- `categories` fixed as "资讯"
- `cover` use `/img/ai-daily-cover.jpg` (can be customized later)

### Content Structure

See [output-format.md](references/output-format.md) for the full template. Key requirements:

1. Opening quote block with one-line core summary
2. `## 核心摘要` with 4–6 bullet points, each using `**[{标题}](#{anchor-slug})**：{摘要}` format to enable in-page navigation
3. Before each `###` heading, place `<span id="{slug}"></span>` for anchor targeting (use lowercase-hyphenated English slugs)
4. `###` headings use descriptive format: `{标题}：{一句话亮点描述}` with original smol.ai link
5. Each entry has a paragraph summary and **关键信息** line
6. `## X平台动态` (if X content available): curated tweets grouped by theme, each with quoted tweet text and source link
7. `## 关键词` with 5–10 hashtags
8. Footer: `数据来源: smol.ai, X/Twitter (twitterapi.io) | 生成时间: YYYY-MM-DD HH:MM`

### After Saving

Inform the user:
```markdown
博客推文已生成: source/_posts/AI资讯日报-YYYY-MM-DD.md

运行 `npm run build` 构建，或 `npm run server` 本地预览。
```

---

## References

- [Output Format](references/output-format.md) — Hexo blog post output structure
- [twitterapi.io Skill](../twitterapi-io/SKILL.md) — X/Twitter API reference
- Account config: `x_accounts.json` — edit to customize tracked accounts

---

## Troubleshooting

### RSS Fetch Fails

Check network to `news.smol.ai`.

### feedparser Not Installed

```bash
pip install feedparser requests
```

### No Content for Date

Show friendly message with available dates (see Step 3).
