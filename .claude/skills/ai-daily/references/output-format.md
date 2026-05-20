# Blog Post Output Format

Defines the Hexo blog post format for AI Daily news, compatible with the Butterfly theme.

---

## Front Matter Template

```yaml
---
title: AI资讯日报 · YYYY年M月D日
date: YYYY-MM-DD 08:00:00
update: YYYY-MM-DD 08:00:00
tags:
  - AI
  - 资讯
  - 日报
  - {topic_tag_1}
  - {topic_tag_2}
  - {topic_tag_3}
categories:
  - 资讯
cover: /img/ai-daily-cover.jpg
---
```

### Rules

- `title`: `AI资讯日报 · 2026年5月20日` (Chinese month/day, no leading zeros)
- `date` / `update`: target date at `08:00:00`
- `tags`: include "AI", "资讯", "日报" plus 3–5 topic tags extracted from keywords (lowercase English or Chinese)
- `categories`: always `资讯`
- `cover`: default `/img/ai-daily-cover.jpg`

---

## Content Template

```markdown
> {一句话核心摘要，概括本日最重要的AI动态}

## 核心摘要

- **[{标题}](#{anchor-slug})**：{要点1，一句话}
- **[{标题}](#{anchor-slug})**：{要点2，一句话}
- **[{标题}](#{anchor-slug})**：{要点3，一句话}
- **[{标题}](#{anchor-slug})**：{要点4，一句话（可选）}
- **[{标题}](#{anchor-slug})**：{要点5，一句话（可选）}

## {分类名称}

<span id="{anchor-slug}"></span>
### {标题}：{一句话描述核心亮点，补充关键参数或意义}

{详细摘要段落，2–4句话描述该条资讯的核心内容和意义}

**关键信息**: {相关公司/产品/技术标签，逗号分隔}

---

## X平台动态

> {从追踪账号中精选的 5–10 条最有价值推文，双语展示}

### {主题1}

**@{username}**：[{中文推文摘要}]({tweet_url}) 🫧{engagement}

> {流畅中文翻译，技术名词保留原文并括号注释}
>
> 原文：{original English text}

**@{username}**：[{中文推文摘要}]({tweet_url}) 🫧{engagement}

> {流畅中文翻译}
>
> 原文：{original English text}

### {主题2}

**@{username}**：[{中文推文摘要}]({tweet_url}) 🫧{engagement}

> {流畅中文翻译}
>
> 原文：{original English text}

### Translation Rules

1. **所有非中文推文必须双语展示**：先放中文翻译，再附英文原文
2. **引用块格式**：第一行中文翻译，空行后 `原文：{original text}`
3. **技术名词保留原文**，首次出现时括号注释（如：Managed Agents（托管代理））
4. **模型名/产品名/公司名不翻译**（如 Gemini 3.5 Flash、Claude Code）
5. **原文为中文的推文直接引用**，标注"（原文）"，不重复附原文

---

## 关键词

#Keyword1 #Keyword2 #Keyword3 #Keyword4 #Keyword5 #Keyword6 #Keyword7 #Keyword8

---

数据来源: smol.ai, X/Twitter (twitterapi.io) | 生成时间: YYYY-MM-DD HH:MM
```

---

## Complete Example

```markdown
---
title: AI资讯日报 · 2026年1月13日
date: 2026-01-13 08:00:00
update: 2026-01-13 08:00:00
tags:
  - AI
  - 资讯
  - 日报
  - Agent
  - 医疗AI
  - 开源
categories:
  - 资讯
cover: /img/ai-daily-cover.jpg
---

> Anthropic 整合 Agent 产品线，Google 发布医疗 AI 模型，LangChain 推出 Agent 构建工具

## 核心摘要

- **[MedGemma 1.5 发布](#medgemma-1.5)**：Google 开源 4B 参数医疗多模态模型，支持 3D 影像分析，EHR 理解达 89.6% 准确率
- **[Open 复现 Cowork](#open-cowork)**：开发者用 QEMU + bubblewrap 构建跨平台 Agent 环境，Agent 技术加速商品化
- **[Cowork 品牌整合](#cowork)**：Anthropic 统一 Agent 产品线至 Cowork 品牌，整合 Claude Code 与 MCP
- **[LangChain Agent Builder GA](#langchain-agent-builder)**：无代码 Agent 编排正式发布，含内存、触发器、人工审核循环

## 模型发布

<span id="medgemma-1.5"></span>
### MedGemma 1.5：Google 4B 医疗多模态模型，支持 CT/MRI 3D 影像，EHR 准确率 89.6%

Google 发布 4B 参数医疗多模态模型 MedGemma 1.5，专为离线医疗场景设计。支持 3D 体积（CT/MRI）处理、纵向对比和解剖定位，在 EHR 理解上达到 89.6% 准确率。

**关键信息**: Google, MedGemma, 医疗AI, 多模态, 3D影像

<span id="open-cowork"></span>
### Open 复现 Cowork：QEMU + bubblewrap + seccomp 跨平台 Agent 环境，Agent 技术走向基础设施化

开发者使用 QEMU + bubblewrap + seccomp 构建了跨平台类 Cowork VM 环境，表明 Agent shell 技术正在快速商品化，成为基础设施而非产品护城河。

**关键信息**: 开源, QEMU, Agent, 虚拟化

## 产品动态

<span id="cowork"></span>
### Cowork 品牌整合：Anthropic 统一 Agent 产品线，Apple 虚拟化 + bubblewrap 安全沙箱

Anthropic 将其 AI agent 产品统一到 Cowork 品牌，整合了之前的 Claude Code、Claude for Chrome 等工具，使用 Apple 虚拟化技术和 bubblewrap 实现安全沙箱。

**关键信息**: Anthropic, Cowork, Claude Code, MCP

<span id="langchain-agent-builder"></span>
### LangChain Agent Builder GA：无代码 Agent 编排正式发布，内存 + 触发器 + 人工审核循环

LangChain 宣布 Agent Builder 正式发布（GA），提供无代码的 agent 编排功能，包括内存、触发器、人工审核循环和 agent 收件箱。

**关键信息**: LangChain, Agent Builder, 编排

## 关键词

#Anthropic #Google #MedGemma #LangChain #Agent #MedicalAI #OpenSource

---

数据来源: smol.ai | 生成时间: 2026-01-15 10:30
```

---

## Category Names

| Category | Chinese Name |
|----------|-------------|
| Model Releases | 模型发布 |
| Product Updates | 产品动态 |
| Research | 研究论文 |
| Tools & Frameworks | 工具框架 |
| Funding & M&A | 融资并购 |
| Industry Events | 行业事件 |

---

## Output Guidelines

1. **Front matter** must include all required fields as shown in template
2. **Title** uses Chinese date format `YYYY年M月D日` (no leading zeros)
3. **核心摘要**: 4–6 items, each prepended with bold linked title `**[{标题}](#{anchor-slug})**：` for in-page navigation
4. **Anchor spans**: place `<span id="{slug}"></span>` before each h3, use lowercase-hyphenated English slugs (e.g. `gemini-3.5-flash`)
5. **h3 titles**: use format `{标题}：{一句话亮点描述，补充关键参数或意义}`, more descriptive than bare titles
6. **Category sections**: only include categories that have content; skip empty ones
7. **Links**: always include original smol.ai links in h3 headings
8. **X平台动态** (optional): if X content available, select 5–10 most insightful tweets; group by theme; **bilingual display** — Chinese translation first, then `原文：{original}` on next line in quote block; technical terms kept in original with parenthetical notes
9. **Keywords**: 5–10 hashtags covering key companies, products, and technologies
10. **Footer**: if X content included, use `数据来源: smol.ai, X/Twitter (twitterapi.io) | 生成时间: YYYY-MM-DD HH:MM`; otherwise `数据来源: smol.ai | 生成时间: YYYY-MM-DD HH:MM`
11. **Filename**: `AI资讯日报-YYYY-MM-DD.md` saved in `source/_posts/`
