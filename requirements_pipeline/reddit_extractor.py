#!/usr/bin/env python3
"""
Reddit r/duolingo 4-Month Post Extractor
========================================
Extracts real posts from https://www.reddit.com/r/duolingo/ over the last 4 months
(120 days) for data-driven Software Requirements Elicitation.

Supported Sources:
  1. Official Reddit API via PRAW (optional — requires REDDIT_CLIENT_ID &
     REDDIT_CLIENT_SECRET in environment/.env).
  2. Arctic Shift Public Reddit Archive API (default when no API keys are provided —
     requires ZERO API keys and uses Python standard library only).

Usage:
  python3 reddit_extractor.py --source auto --days 120 --per-window 200 --windows 12
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import ARCTIC_SHIFT_ENDPOINT, DEFAULT_USER_AGENT, LOOKBACK_DAYS, SUBREDDIT


def utc_iso(ts: float) -> str:
    return dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def utc_month(ts: float) -> str:
    return dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc).strftime("%Y-%m")


def normalize_post(raw: Dict[str, Any], source: str) -> Optional[Dict[str, Any]]:
    """Normalize raw Reddit/Arctic Shift submission payload into a clean schema."""
    post_id = str(raw.get("id") or "").strip()
    created_utc = raw.get("created_utc")
    title = (raw.get("title") or "").strip()
    if not post_id or not created_utc or not title:
        return None

    created_ts = float(created_utc)
    selftext = (raw.get("selftext") or "").strip()
    if selftext in ("[deleted]", "[removed]"):
        selftext = ""

    permalink = raw.get("permalink") or f"/r/{SUBREDDIT}/comments/{post_id}/"
    if not permalink.startswith("http"):
        permalink = f"https://www.reddit.com{permalink}"

    return {
        "id": post_id,
        "subreddit": raw.get("subreddit") or SUBREDDIT,
        "title": title,
        "selftext": selftext[:2500],
        "author": raw.get("author") or "[unknown]",
        "flair": (raw.get("link_flair_text") or "").strip(),
        "score": int(raw.get("score") or 0),
        "num_comments": int(raw.get("num_comments") or 0),
        "upvote_ratio": float(raw.get("upvote_ratio") or 0.0),
        "created_utc": int(created_ts),
        "created_iso": utc_iso(created_ts),
        "month": utc_month(created_ts),
        "permalink": permalink,
        "source": source,
    }


def filter_and_deduplicate(
    posts: List[Dict[str, Any]],
    after_ts: int,
    before_ts: int,
) -> List[Dict[str, Any]]:
    """Keep unique posts strictly inside [after_ts, before_ts], sorted newest-first."""
    seen: Dict[str, Dict[str, Any]] = {}
    for post in posts:
        ts = int(post["created_utc"])
        if ts < after_ts or ts > before_ts:
            continue
        pid = post["id"]
        if pid not in seen or post["score"] > seen[pid]["score"]:
            seen[pid] = post
    return sorted(seen.values(), key=lambda p: p["created_utc"], reverse=True)


def fetch_json_with_retry(url: str, user_agent: str, retries: int = 3) -> Dict[str, Any]:
    """Fetch JSON over HTTPS using Python standard library with exponential backoff."""
    last_err: Optional[Exception] = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": user_agent,
                    "Accept": "application/json",
                },
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
            last_err = exc
            sleep_s = 1.5 * attempt
            print(f"  [retry {attempt}/{retries}] {exc} — sleeping {sleep_s:.1f}s", file=sys.stderr)
            time.sleep(sleep_s)
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def extract_via_arctic_shift(
    subreddit: str,
    after_ts: int,
    before_ts: int,
    windows: int = 12,
    per_window: int = 200,
    delay_sec: float = 0.35,
) -> List[Dict[str, Any]]:
    """
    Extract real r/duolingo posts across the entire 4-month span using stratified
    time windows so every 10-day slice of the 4 months is represented fairly.
    """
    collected: List[Dict[str, Any]] = []
    span = max(1, before_ts - after_ts)
    step = span // windows

    print(
        f"[Arctic Shift] Extracting r/{subreddit} posts from "
        f"{utc_iso(after_ts)} to {utc_iso(before_ts)} "
        f"({windows} windows x up to {per_window} posts)..."
    )

    for idx in range(windows):
        w_start = after_ts + idx * step
        w_end = before_ts if idx == windows - 1 else after_ts + (idx + 1) * step
        cursor_before = w_end
        window_count = 0

        while window_count < per_window and cursor_before > w_start:
            batch_limit = min(100, per_window - window_count)
            params = urllib.parse.urlencode(
                {
                    "subreddit": subreddit,
                    "after": w_start,
                    "before": cursor_before,
                    "limit": batch_limit,
                    "sort": "desc",
                }
            )
            url = f"{ARCTIC_SHIFT_ENDPOINT}?{params}"
            payload = fetch_json_with_retry(url, DEFAULT_USER_AGENT)
            rows = payload.get("data") or []
            if not rows:
                break

            oldest_ts = cursor_before
            for raw in rows:
                norm = normalize_post(raw, source="arctic_shift_reddit_archive")
                if norm:
                    collected.append(norm)
                    window_count += 1
                    if norm["created_utc"] < oldest_ts:
                        oldest_ts = norm["created_utc"]

            if len(rows) < batch_limit or oldest_ts >= cursor_before:
                break
            cursor_before = oldest_ts - 1
            time.sleep(delay_sec)

        print(
            f"  Window {idx + 1:02d}/{windows} "
            f"[{utc_iso(w_start)[:10]} -> {utc_iso(w_end)[:10]}]: "
            f"{window_count} posts fetched"
        )

    return filter_and_deduplicate(collected, after_ts, before_ts)


def extract_via_praw(
    subreddit: str,
    after_ts: int,
    before_ts: int,
    limit: int = 1000,
) -> List[Dict[str, Any]]:
    """
    Extract posts via Reddit's Official OAuth API using PRAW.
    Requires REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in environment variables.
    """
    try:
        import praw  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "PRAW is not installed. Run: pip install praw python-dotenv"
        ) from exc

    client_id = os.getenv("REDDIT_CLIENT_ID", "").strip()
    client_secret = os.getenv("REDDIT_CLIENT_SECRET", "").strip()
    user_agent = os.getenv("REDDIT_USER_AGENT", DEFAULT_USER_AGENT).strip()

    if not client_id or not client_secret:
        raise RuntimeError(
            "Missing REDDIT_CLIENT_ID or REDDIT_CLIENT_SECRET environment variables."
        )

    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
    )
    sub = reddit.subreddit(subreddit)
    collected: List[Dict[str, Any]] = []

    print(f"[PRAW] Fetching posts from r/{subreddit} (new + top/year)...")
    for stream in (sub.new(limit=limit), sub.top(time_filter="year", limit=limit)):
        for submission in stream:
            raw = {
                "id": submission.id,
                "subreddit": subreddit,
                "title": submission.title,
                "selftext": submission.selftext,
                "author": str(submission.author) if submission.author else "[deleted]",
                "link_flair_text": submission.link_flair_text or "",
                "score": submission.score,
                "num_comments": submission.num_comments,
                "upvote_ratio": submission.upvote_ratio,
                "created_utc": submission.created_utc,
                "permalink": submission.permalink,
            }
            norm = normalize_post(raw, source="reddit_official_praw")
            if norm:
                collected.append(norm)

    return filter_and_deduplicate(collected, after_ts, before_ts)


def load_dotenv_if_present(env_path: Path) -> None:
    """Minimal .env loader using stdlib only."""
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


def save_outputs(
    posts: List[Dict[str, Any]],
    out_dir: Path,
    meta: Dict[str, Any],
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "raw_duolingo_posts.json"
    csv_path = out_dir / "raw_duolingo_posts.csv"

    payload = {
        "metadata": meta,
        "posts": posts,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    fieldnames = [
        "id", "created_iso", "month", "author", "flair",
        "score", "num_comments", "title", "permalink", "source",
    ]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for p in posts:
            writer.writerow({k: p.get(k, "") for k in fieldnames})

    print(f"Saved {len(posts)} unique posts to:\n  - {json_path}\n  - {csv_path}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract r/duolingo Reddit posts from the last 4 months."
    )
    parser.add_argument("--subreddit", default=SUBREDDIT, help="Target subreddit name")
    parser.add_argument("--days", type=int, default=LOOKBACK_DAYS, help="Lookback period in days (default: 120 = 4 months)")
    parser.add_argument(
        "--source",
        choices=["auto", "arctic_shift", "praw"],
        default="auto",
        help="Data source: auto (PRAW if credentials set, else Arctic Shift), arctic_shift, or praw",
    )
    parser.add_argument("--windows", type=int, default=12, help="Number of stratified time windows across lookback period")
    parser.add_argument("--per-window", type=int, default=200, help="Max posts per time window (Arctic Shift)")
    parser.add_argument("--out-dir", default=str(Path(__file__).resolve().parent / "data"))
    args = parser.parse_args()

    load_dotenv_if_present(Path(__file__).resolve().parent / ".env")

    now_ts = int(dt.datetime.now(tz=dt.timezone.utc).timestamp())
    after_ts = now_ts - args.days * 86400

    use_praw = args.source == "praw" or (
        args.source == "auto"
        and bool(os.getenv("REDDIT_CLIENT_ID"))
        and bool(os.getenv("REDDIT_CLIENT_SECRET"))
    )

    if use_praw:
        source_used = "reddit_official_praw"
        posts = extract_via_praw(args.subreddit, after_ts, now_ts)
    else:
        source_used = "arctic_shift_reddit_archive"
        posts = extract_via_arctic_shift(
            args.subreddit,
            after_ts,
            now_ts,
            windows=args.windows,
            per_window=args.per_window,
        )

    monthly_counts: Dict[str, int] = {}
    for p in posts:
        monthly_counts[p["month"]] = monthly_counts.get(p["month"], 0) + 1

    meta = {
        "subreddit": args.subreddit,
        "source": source_used,
        "lookback_days": args.days,
        "window_start_utc": utc_iso(after_ts),
        "window_end_utc": utc_iso(now_ts),
        "extracted_at_utc": utc_iso(now_ts),
        "total_posts": len(posts),
        "monthly_post_counts": dict(sorted(monthly_counts.items())),
    }
    save_outputs(posts, Path(args.out_dir), meta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
