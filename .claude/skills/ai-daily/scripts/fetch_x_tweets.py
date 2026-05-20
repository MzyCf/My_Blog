#!/usr/bin/env python3
"""
Fetch recent tweets from tracked X accounts via twitterapi.io.
Outputs structured JSON for the ai-daily skill pipeline.

Requires: TWITTERAPI_IO_KEY environment variable
Usage:
  python fetch_x_tweets.py                     # fetch from all tracked accounts
  python fetch_x_tweets.py --since 2026-05-19  # only tweets from this date onward
  python fetch_x_tweets.py --account karpathy  # single account
"""

import os
import sys
import json
import argparse
from datetime import datetime, timezone, timedelta

try:
    import requests
except ImportError:
    print("Error: requests package not installed. Run: pip3 install requests")
    sys.exit(1)

BASE_URL = "https://api.twitterapi.io"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(os.path.dirname(SCRIPT_DIR), "x_accounts.json")


def load_accounts():
    """Load tracked accounts from x_accounts.json"""
    if not os.path.exists(CONFIG_PATH):
        print(json.dumps({"error": f"Config not found: {CONFIG_PATH}"}))
        sys.exit(1)
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)


def get_api_key():
    """Read API key from environment"""
    key = os.environ.get("TWITTERAPI_IO_KEY")
    if not key:
        print(json.dumps({"error": "TWITTERAPI_IO_KEY environment variable not set"}))
        sys.exit(1)
    return key


def fetch_user_tweets(api_key, user_name, since_date=None):
    """Fetch recent tweets for a single user"""
    headers = {"x-api-key": api_key}
    params = {"userName": user_name}

    try:
        r = requests.get(
            f"{BASE_URL}/twitter/user/last_tweets",
            headers=headers,
            params=params,
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as e:
        return {"user_name": user_name, "error": str(e), "tweets": []}

    tweets = data.get("data", {}).get("tweets", [])
    if not tweets:
        return {"user_name": user_name, "tweets": [], "count": 0}

    # Optionally filter by date
    if since_date:
        filtered = []
        for t in tweets:
            created = t.get("createdAt", "")
            if created >= since_date:
                filtered.append(t)
        tweets = filtered

    # Extract only the fields we need for summarization
    cleaned = []
    for t in tweets:
        cleaned.append({
            "id": t.get("id", ""),
            "text": t.get("text", ""),
            "createdAt": t.get("createdAt", ""),
            "likes": t.get("likes", 0),
            "retweets": t.get("retweets", 0),
            "replies": t.get("replies", 0),
            "views": t.get("views", 0),
            "url": f"https://x.com/{user_name}/status/{t.get('id', '')}" if t.get("id") else "",
        })

    return {
        "user_name": user_name,
        "tweets": cleaned,
        "count": len(cleaned),
    }


def fetch_search_tweets(api_key, query, since_date=None):
    """Fetch tweets matching a search query"""
    headers = {"x-api-key": api_key}
    params = {"query": query}

    try:
        r = requests.get(
            f"{BASE_URL}/twitter/tweet/advanced_search",
            headers=headers,
            params=params,
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as e:
        return {"query": query, "error": str(e), "tweets": []}

    tweets = data.get("tweets", [])

    if since_date:
        filtered = []
        for t in tweets:
            created = t.get("createdAt", "")
            if created >= since_date:
                filtered.append(t)
        tweets = filtered

    cleaned = []
    for t in tweets:
        user_info = t.get("user", {})
        cleaned.append({
            "id": t.get("id", ""),
            "text": t.get("text", ""),
            "createdAt": t.get("createdAt", ""),
            "likes": t.get("likes", 0),
            "retweets": t.get("retweets", 0),
            "user": user_info.get("userName", ""),
            "url": f"https://x.com/{user_info.get('userName', '')}/status/{t.get('id', '')}" if t.get("id") else "",
        })

    return {
        "query": query,
        "tweets": cleaned,
        "count": len(cleaned),
    }


def main():
    parser = argparse.ArgumentParser(description="Fetch X/Twitter content for ai-daily")
    parser.add_argument("--since", type=str, help="Only include tweets from this date (YYYY-MM-DD)")
    parser.add_argument("--account", type=str, help="Fetch single account only")
    parser.add_argument("--type", type=str, choices=["official", "researchers", "builders", "search", "all"],
                        default="all", help="Account group to fetch")
    args = parser.parse_args()

    api_key = get_api_key()
    config = load_accounts()
    results = []

    def fetch_group(accounts, group_label):
        for name in accounts:
            r = fetch_user_tweets(api_key, name, args.since)
            r["group"] = group_label
            results.append(r)

    if args.account:
        # Single account mode
        r = fetch_user_tweets(api_key, args.account, args.since)
        results.append(r)
    else:
        if args.type in ("all", "official"):
            fetch_group(config.get("official_accounts", []), "official")
        if args.type in ("all", "researchers"):
            fetch_group(config.get("researchers", []), "researchers")
        if args.type in ("all", "builders"):
            fetch_group(config.get("builders", []), "builders")
        if args.type in ("all", "search"):
            for q in config.get("search_queries", []):
                r = fetch_search_tweets(api_key, q, args.since)
                r["group"] = "search"
                results.append(r)

    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
