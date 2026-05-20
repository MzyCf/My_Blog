#!/usr/bin/env python3
"""
AI Daily News — Full Pipeline Script
=====================================
Fetch RSS + X/Twitter → Clean & deduplicate → Generate → Validate → Save

Usage:
  python generate_daily.py                    # Fetch + clean, output structured data
  python generate_daily.py --auto             # Full auto: fetch → generate → save
  python generate_daily.py --date 2026-05-19   # Target specific date
  python generate_daily.py --validate PATH     # Validate existing post format
  python generate_daily.py --dry-run           # Fetch only, no generation

Requires:
  pip install anthropic feedparser requests
  TWITTERAPI_IO_KEY env var (for X/Twitter)
  ANTHROPIC_API_KEY env var (for --auto mode)
"""

import os
import sys
import json
import argparse
import subprocess
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPTS_DIR.parent
POSTS_DIR = PROJECT_ROOT / "source" / "_posts"
FETCH_RSS = str(SCRIPTS_DIR / "fetch_news.py")
FETCH_X = str(SCRIPTS_DIR / "fetch_x_tweets.py")
OUTPUT_FORMAT_REF = str(SKILL_DIR / "references" / "output-format.md")

# ── Fetch Phase ────────────────────────────────────────────

def run_script(cmd, timeout=90):
    """Run a Python script and return parsed JSON output."""
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        return {"error": result.stderr.strip()}
    # Skip stderr warnings (like urllib3 NotOpenSSLWarning)
    for line in result.stdout.strip().split("\n"):
        if line.strip().startswith("{"):
            return json.loads(line)
        if line.strip().startswith("["):
            # Find the full JSON array
            start = result.stdout.index("[")
            return json.loads(result.stdout[start:])
    return {"error": "no json output", "raw": result.stdout[:500]}


def fetch_rss(target_date):
    """Fetch RSS content for target date."""
    if not os.path.exists(FETCH_RSS):
        return {"error": f"fetch_news.py not found: {FETCH_RSS}"}
    result = run_script(["python3", FETCH_RSS, "--date", target_date])
    if "error" in result and result["error"] != "not_found":
        print(f"  [RSS] Error: {result['error']}", file=sys.stderr)
        return None
    if "error" in result and result["error"] == "not_found":
        print(f"  [RSS] No content for {target_date}, range: {result.get('available_range', 'N/A')}", file=sys.stderr)
        return None
    return result


def fetch_x_tweets(since_date):
    """Fetch X/Twitter tweets since given date."""
    if not os.path.exists(FETCH_X):
        return {"error": f"fetch_x_tweets.py not found: {FETCH_X}"}
    key = os.environ.get("TWITTERAPI_IO_KEY")
    if not key:
        print("  [X] TWITTERAPI_IO_KEY not set, skipping", file=sys.stderr)
        return None
    env = os.environ.copy()
    env["TWITTERAPI_IO_KEY"] = key
    result = subprocess.run(
        ["python3", FETCH_X, "--since", since_date],
        capture_output=True, text=True, timeout=180, env=env,
    )
    if result.returncode != 0:
        return {"error": result.stderr.strip()}
    for line in result.stdout.strip().split("\n"):
        if line.strip().startswith("["):
            start = result.stdout.index("[")
            return json.loads(result.stdout[start:])
    return []


# ── Clean Phase ────────────────────────────────────────────

def clean_tweets(raw_tweets):
    """Deduplicate and filter tweets."""
    seen_ids = set()
    cleaned = []

    for entry in raw_tweets:
        name = entry.get("user_name", entry.get("query", "unknown"))
        tweets = entry.get("tweets", [])
        filtered = []
        for t in tweets:
            tid = t.get("id", "")
            text = t.get("text", "").strip()
            # Skip duplicates
            if tid in seen_ids:
                continue
            if not tid or not text:
                continue
            # Skip pure RT without original content
            if text.startswith("RT @") and len(text) < 140:
                continue
            seen_ids.add(tid)
            filtered.append(t)
        if filtered:
            entry_copy = dict(entry)
            entry_copy["tweets"] = filtered
            entry_copy["count"] = len(filtered)
            cleaned.append(entry_copy)

    return cleaned


def extract_date_tweets(cleaned_tweets, target_date):
    """Extract only tweets from the target date (YYYY-MM-DD pattern in createdAt)."""
    # Convert target_date to month-day format for matching
    # e.g., "2026-05-19" → "May 19"
    try:
        dt = datetime.strptime(target_date, "%Y-%m-%d")
        month_abbr = dt.strftime("%b")  # "May"
        day = str(dt.day)  # "19"
        date_pattern_short = f"{month_abbr} {day}"  # "May 19"
        date_pattern_full = f"{month_abbr} {day:02d}"  # "May 19"
    except ValueError:
        date_pattern_short = date_pattern_full = ""

    result = []
    for entry in cleaned_tweets:
        tweets = entry.get("tweets", [])
        matching = []
        for t in tweets:
            created = t.get("createdAt", "")
            if date_pattern_short in created or date_pattern_full in created:
                matching.append(t)
        if matching:
            entry_copy = dict(entry)
            entry_copy["tweets"] = matching
            entry_copy["count"] = len(matching)
            result.append(entry_copy)
    return result


def merge_data(rss_data, x_data, target_date):
    """Merge RSS and X data into a structured prompt-ready dict."""
    merged = {
        "target_date": target_date,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "rss": {},
        "x_tweets": [],
        "stats": {"rss_sources": 0, "x_accounts": 0, "x_tweets_total": 0},
    }

    if rss_data and "title" in rss_data:
        merged["rss"] = {
            "title": rss_data.get("title", ""),
            "link": rss_data.get("link", ""),
            "pubDate": rss_data.get("pubDate", ""),
            "content": rss_data.get("content", "")[:50000],  # Cap at 50K chars
        }
        merged["stats"]["rss_sources"] = 1

    if x_data and isinstance(x_data, list):
        total = 0
        for entry in x_data:
            tweets = entry.get("tweets", [])
            total += len(tweets)
            merged["x_tweets"].append({
                "source": entry.get("user_name", entry.get("query", "")),
                "group": entry.get("group", ""),
                "tweet_count": len(tweets),
                "tweets": tweets[:20],  # Max 20 per account
            })
        merged["stats"]["x_accounts"] = len(x_data)
        merged["stats"]["x_tweets_total"] = total

    return merged


# ── Generate Phase ─────────────────────────────────────────

def build_generation_prompt(merged_data):
    """Build the prompt for AI generation from merged data."""
    target = merged_data["target_date"]
    dt = datetime.strptime(target, "%Y-%m-%d")
    title_date = f"{dt.year}年{dt.month}月{dt.day}日"

    # Read output format reference
    format_ref = ""
    if os.path.exists(OUTPUT_FORMAT_REF):
        with open(OUTPUT_FORMAT_REF) as f:
            format_ref = f.read()

    prompt = f"""你是一个 AI 资讯日报编辑。根据以下抓取的数据，生成一份符合 Hexo 博客格式的 AI 资讯日报。

## 输出要求

严格按照 output-format.md 定义的格式输出：
- 文件名: AI资讯日报-{target}.md，保存到 source/_posts/
- 完整的 YAML front matter（title, date, update, tags, categories, cover）
- 核心摘要带锚点跳转
- 分类段落带 <span id="..."> 锚点
- 描述性 h3 标题
- X平台动态双语展示（中文翻译 + 原文）
- 数据来源 footer

## 数据源

### RSS (smol.ai)
{json.dumps(merged_data.get('rss', {}), ensure_ascii=False, indent=2)[:30000]}

### X/Twitter 推文 ({merged_data['stats']['x_tweets_total']} 条，来自 {merged_data['stats']['x_accounts']} 个账号)
{json.dumps(merged_data.get('x_tweets', []), ensure_ascii=False, indent=2)[:40000]}

## 格式参考
{format_ref}
"""
    return prompt


def generate_via_api(merged_data, api_key):
    """Generate blog post via Anthropic API."""
    try:
        import anthropic
    except ImportError:
        print("Error: anthropic SDK not installed. Run: pip3 install anthropic", file=sys.stderr)
        return None

    client = anthropic.Anthropic(api_key=api_key)
    prompt = build_generation_prompt(merged_data)

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        system="你是一个 AI 资讯日报编辑，擅长将原始新闻数据整理为结构化的博客推文。输出格式严格遵守提供的模板。",
        messages=[{"role": "user", "content": prompt}],
    )

    return response.content[0].text


# ── Validate Phase ─────────────────────────────────────────

def validate_post(filepath, verbose=True):
    """Validate a generated blog post for format correctness."""
    path = Path(filepath)
    if not path.exists():
        return [f"❌ File not found: {filepath}"]

    content = path.read_text(encoding="utf-8")
    errors = []
    warnings = []

    def log(msg):
        if verbose:
            print(msg)

    # 1. Front matter checks
    fm_match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
    if not fm_match:
        errors.append("Missing YAML front matter")
    else:
        fm = fm_match.group(1)
        # Required fields
        for field in ["title:", "date:", "tags:", "categories:", "cover:"]:
            if field not in fm:
                errors.append(f"Front matter missing: {field[:-1]}")

        if "title:" in fm:
            title_match = re.search(r'title:\s*(.+)', fm)
            if title_match and "AI资讯日报" not in title_match.group(1):
                warnings.append("Title should contain 'AI资讯日报'")

        if "date:" in fm:
            date_match = re.search(r'date:\s*(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})', fm)
            if not date_match:
                errors.append("date format should be YYYY-MM-DD HH:MM:SS")

        if "categories:" in fm:
            if "资讯" not in fm.split("categories:")[1].split("\n")[0]:
                warnings.append("Category should be '资讯'")

        log(f"  Front matter: {'✅' if not [e for e in errors if 'Front matter' in e or 'date format' in e or 'Missing' in e] else '❌'}")

    # 2. Content structure checks
    body = content[fm_match.end():] if fm_match else content

    structure_checks = {
        "核心摘要": "## 核心摘要",
        "分类段落": "## 模型发布" if "## 模型发布" in body else ("## 产品动态" if "## 产品动态" in body else None),
        "关键词": "## 关键词",
        "数据来源 footer": "数据来源:",
    }

    for name, marker in structure_checks.items():
        if marker and marker in body:
            log(f"  {name}: ✅")
        elif marker:
            errors.append(f"Missing section: {marker}")

    # 3. Anchor links in 核心摘要
    if "## 核心摘要" in body:
        summary_section = body.split("## 核心摘要")[1].split("##")[0]
        if "](#" in summary_section:
            log(f"  核心摘要锚点: ✅")
        else:
            warnings.append("核心摘要 should have anchor links like [text](#slug)")

    # 4. Span anchors before h3
    span_count = len(re.findall(r'<span\s+id="[^"]+"></span>', body))
    h3_count = len(re.findall(r'^###\s', body, re.MULTILINE))
    if span_count >= h3_count - (h3_count // 3):  # Allow some slack
        log(f"  Span anchors ({span_count}): ✅")
    elif h3_count > 2:
        warnings.append(f"Span anchors ({span_count}) vs h3 ({h3_count}) — may be insufficient")

    # 5. X平台动态 bilingual check
    if "## X平台动态" in body:
        x_section = body.split("## X平台动态")[1].split("##")[0] if "## " in body.split("## X平台动态")[1] else body.split("## X平台动态")[1]
        has_original = "原文：" in x_section
        has_chinese = bool(re.findall(r'[一-鿿]', x_section))
        if has_chinese and has_original:
            log(f"  X平台双语格式: ✅")
        elif has_chinese:
            warnings.append("X平台动态 should include '原文：' for bilingual format")
        else:
            warnings.append("X平台动态 missing Chinese content")

    # 6. Filename check
    expected_pattern = rf"AI资讯日报-\d{{4}}-\d{{2}}-\d{{2}}\.md"
    if re.match(expected_pattern, path.name):
        log(f"  Filename: ✅")
    else:
        warnings.append(f"Filename should match pattern: AI资讯日报-YYYY-MM-DD.md")

    # 7. Tags check
    if "tags:" in content.split("---")[1] if content.count("---") >= 2 else "":
        fm_section = content.split("---")[1]
        for tag in ["AI", "资讯", "日报"]:
            if tag in fm_section:
                pass  # good
            else:
                warnings.append(f"Tags should include '{tag}'")

    log("")
    if errors:
        log(f"  ❌ {len(errors)} errors:")
        for e in errors:
            log(f"     - {e}")
    if warnings:
        log(f"  ⚠️  {len(warnings)} warnings:")
        for w in warnings:
            log(f"     - {w}")
    if not errors and not warnings:
        log("  ✅ All checks passed!")

    return errors, warnings


# ── Save Phase ─────────────────────────────────────────────

def save_post(target_date, markdown_content, dry_run=False):
    """Save the generated blog post to source/_posts/."""
    filename = f"AI资讯日报-{target_date}.md"
    filepath = POSTS_DIR / filename

    if dry_run:
        print(f"\n[Dry-run] Would save to: {filepath}")
        print(f"[Dry-run] Content length: {len(markdown_content)} chars")
        return str(filepath)

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    filepath.write_text(markdown_content, encoding="utf-8")
    print(f"\n✅ Blog post saved: {filepath}")
    return str(filepath)


# ── Main ───────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="AI Daily News Pipeline")
    parser.add_argument("--date", type=str, help="Target date YYYY-MM-DD (default: yesterday)")
    parser.add_argument("--auto", action="store_true", help="Full auto: fetch → generate → save via API")
    parser.add_argument("--dry-run", action="store_true", help="Fetch only, no file saved")
    parser.add_argument("--validate", type=str, help="Validate existing post at PATH")
    parser.add_argument("--output-json", action="store_true", help="Output structured data as JSON (for Claude Code consumption)")
    parser.add_argument("--skip-x", action="store_true", help="Skip X/Twitter fetch")
    parser.add_argument("--skip-rss", action="store_true", help="Skip RSS fetch")
    args = parser.parse_args()

    # Determine target date
    if args.date:
        target_date = args.date
    else:
        target_date = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")

    print(f"\n{'='*60}")
    print(f"AI Daily News Pipeline — {target_date}")
    print(f"{'='*60}\n")

    # Validate mode
    if args.validate:
        print(f"🔍 Validating: {args.validate}\n")
        errors, warnings = validate_post(args.validate, verbose=True)
        sys.exit(1 if errors else 0)

    # Step 1: Fetch
    print("📡 Phase 1: Fetching data...\n")

    rss_data = None
    if not args.skip_rss:
        print("  Fetching RSS from smol.ai...")
        rss_data = fetch_rss(target_date)
        if rss_data and "error" not in rss_data:
            print(f"  ✅ RSS: {rss_data.get('title', 'N/A')[:80]}")
        else:
            # Try previous day if no content
            prev_date = (datetime.strptime(target_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
            print(f"  ⚠️  No RSS for {target_date}, trying {prev_date}...")
            rss_data = fetch_rss(prev_date)
            if rss_data and "error" not in rss_data:
                print(f"  ✅ RSS (fallback): {rss_data.get('title', 'N/A')[:80]}")
                target_date = prev_date  # Use the date with actual content

    x_data = None
    if not args.skip_x:
        print("\n  Fetching X/Twitter tweets...")
        x_data = fetch_x_tweets(target_date)
        if x_data and isinstance(x_data, list):
            total = sum(len(e.get("tweets", [])) for e in x_data)
            print(f"  ✅ X: {total} tweets from {len(x_data)} sources")
        elif x_data and "error" in x_data:
            print(f"  ⚠️  X fetch error: {x_data['error']}")

    # Step 2: Clean
    print("\n🧹 Phase 2: Cleaning data...\n")
    if x_data and isinstance(x_data, list):
        x_cleaned = clean_tweets(x_data)
        on_date = extract_date_tweets(x_cleaned, target_date)
        total_on_date = sum(len(e.get("tweets", [])) for e in on_date)
        print(f"  X tweets on {target_date}: {total_on_date} (from {len(on_date)} sources)")
    else:
        on_date = []
        total_on_date = 0
        print("  X: No data to clean")

    # Step 3: Merge
    print("\n🔗 Phase 3: Merging structured data...\n")
    merged = merge_data(rss_data, on_date, target_date)
    print(f"  RSS sources: {merged['stats']['rss_sources']}")
    print(f"  X accounts:  {merged['stats']['x_accounts']}")
    print(f"  X tweets:    {merged['stats']['x_tweets_total']}")

    if args.output_json or not args.auto:
        json_path = SKILL_DIR / f"temp_daily_data_{target_date}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(merged, f, ensure_ascii=False, indent=2)
        print(f"\n📦 Structured data saved to: {json_path}")

        if not args.auto:
            print(f"\n{'='*60}")
            print("Pipeline complete — data ready for Claude Code generation.")
            print(f"Data file: {json_path}")
            print(f"\nTo generate the final post, use the Skill workflow with this data.")
            print(f"To validate an existing post: python {__file__} --validate <path>")
            return json_path

    # Step 4: Generate (--auto mode)
    if args.auto:
        print("\n🤖 Phase 4: Generating blog post via Anthropic API...\n")
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            print("❌ ANTHROPIC_API_KEY not set. Cannot auto-generate.", file=sys.stderr)
            print("Set ANTHROPIC_API_KEY env var or run without --auto for Claude Code generation.")
            sys.exit(1)

        markdown = generate_via_api(merged, api_key)
        if not markdown:
            print("❌ Generation failed.", file=sys.stderr)
            sys.exit(1)

        # Step 5: Validate
        print("\n🔍 Phase 5: Validating generated post...\n")
        save_path = save_post(target_date, markdown, dry_run=args.dry_run)
        if not args.dry_run:
            errors, warnings = validate_post(save_path, verbose=True)
            if errors:
                print("\n⚠️  Format errors found — review before publishing.")
            else:
                print("\n✅ Format validation passed!")

        print(f"\n{'='*60}")
        print("Pipeline complete!")
        if not args.dry_run:
            print(f"Post: {save_path}")
            print(f"\nNext: npm run build && npm run deploy")
        return save_path


if __name__ == "__main__":
    main()
