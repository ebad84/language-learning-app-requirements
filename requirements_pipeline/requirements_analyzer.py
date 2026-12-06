#!/usr/bin/env python3
"""
Requirements Elicitation & Weighted Scoring Analyzer for r/duolingo
===================================================================
Analyzes extracted 4-month r/duolingo Reddit posts to:
  1. Map user discussions, complaints, and feature requests to Software Requirements
     (Functional, Non-Functional, and Domain).
  2. Measure empirical demand (mentions, monthly spread, upvotes, comments) and
     pain severity (frustration/churn/bug cues).
  3. Compute the Weighted Prioritization Score (0-100) and assign URD Priority Tiers
     (Slide 153) & QFD Categories (Slide 36).
  4. Export JSON, CSV scoring table, and Persian Markdown report.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from config import (
    PAIN_KEYWORDS,
    REQUEST_KEYWORDS,
    REQUIREMENT_CATALOG,
    SCORING_WEIGHTS,
    RequirementDefinition,
    classify_urd_priority,
)


def compile_patterns() -> Dict[str, List[re.Pattern[str]]]:
    return {
        req.req_id: [re.compile(pat, re.IGNORECASE) for pat in req.patterns]
        for req in REQUIREMENT_CATALOG
    }


def detect_pain_and_request(text_lower: str) -> Tuple[bool, bool, int]:
    """Return (has_pain, has_request, pain_cue_hits)."""
    pain_hits = sum(1 for kw in PAIN_KEYWORDS if kw in text_lower)
    req_hits = sum(1 for kw in REQUEST_KEYWORDS if kw in text_lower)
    return (pain_hits > 0, req_hits > 0, pain_hits)


def compute_weighted_score(
    reddit_demand: float,
    pain_severity: float,
    educational_value: float,
    feasibility: float,
    weights: Dict[str, float] = SCORING_WEIGHTS,
) -> float:
    """Compute weighted priority score on a 0-100 scale."""
    total_w = sum(weights.values())
    if total_w <= 0:
        return 0.0
    score = (
        reddit_demand * weights["reddit_demand"]
        + pain_severity * weights["pain_severity"]
        + educational_value * weights["educational_value"]
        + feasibility * weights["feasibility"]
    ) / total_w
    return round(max(0.0, min(100.0, score)), 2)


def analyze_posts(
    posts: List[Dict[str, Any]],
    metadata: Dict[str, Any],
) -> Dict[str, Any]:
    """Run full empirical requirements extraction and scoring over Reddit posts."""
    compiled = compile_patterns()
    buckets: Dict[str, List[Dict[str, Any]]] = {r.req_id: [] for r in REQUIREMENT_CATALOG}
    req_pain_counts: Dict[str, int] = {r.req_id: 0 for r in REQUIREMENT_CATALOG}
    req_request_counts: Dict[str, int] = {r.req_id: 0 for r in REQUIREMENT_CATALOG}
    req_monthly: Dict[str, Dict[str, int]] = {r.req_id: {} for r in REQUIREMENT_CATALOG}

    matched_post_ids = set()
    pain_post_total = 0
    request_post_total = 0

    for post in posts:
        combined = f"{post.get('title', '')}\n{post.get('flair', '')}\n{post.get('selftext', '')}"
        lowered = combined.lower()
        has_pain, has_request, pain_hits = detect_pain_and_request(lowered)
        if has_pain:
            pain_post_total += 1
        if has_request:
            request_post_total += 1

        for req in REQUIREMENT_CATALOG:
            if any(rx.search(combined) for rx in compiled[req.req_id]):
                matched_post_ids.add(post["id"])
                engagement = max(1, int(post.get("score", 0)) + 2 * int(post.get("num_comments", 0)))
                buckets[req.req_id].append(
                    {
                        "id": post["id"],
                        "title": post["title"],
                        "snippet": (post.get("selftext") or "")[:220].replace("\n", " ").strip(),
                        "date": post["created_iso"][:10],
                        "month": post["month"],
                        "flair": post.get("flair", ""),
                        "score": int(post.get("score", 0)),
                        "num_comments": int(post.get("num_comments", 0)),
                        "engagement": engagement,
                        "has_pain": has_pain,
                        "has_request": has_request,
                        "pain_hits": pain_hits,
                        "permalink": post["permalink"],
                    }
                )
                if has_pain:
                    req_pain_counts[req.req_id] += 1
                if has_request:
                    req_request_counts[req.req_id] += 1
                m = post["month"]
                req_monthly[req.req_id][m] = req_monthly[req.req_id].get(m, 0) + 1

    # Compute raw demand index = mentions * 0.65 + log-weighted engagement * 0.35
    raw_demand_values: Dict[str, float] = {}
    for req in REQUIREMENT_CATALOG:
        items = buckets[req.req_id]
        mentions = len(items)
        total_eng = sum(i["engagement"] for i in items)
        raw_demand_values[req.req_id] = mentions + 0.35 * math.log1p(total_eng) * 12.0

    max_raw_demand = max(raw_demand_values.values()) if raw_demand_values else 1.0
    max_raw_demand = max(max_raw_demand, 1.0)
    total_matched_mentions = max(1, sum(len(v) for v in buckets.values()))

    results: List[Dict[str, Any]] = []
    for req in REQUIREMENT_CATALOG:
        items = buckets[req.req_id]
        mentions = len(items)
        pain_mentions = req_pain_counts[req.req_id]
        request_mentions = req_request_counts[req.req_id]
        total_upvotes = sum(i["score"] for i in items)
        total_comments = sum(i["num_comments"] for i in items)

        # Normalize reddit_demand across [0, 100] with concave power curve (0.78)
        # so top high-frequency themes separate clearly from niche topics.
        demand_ratio = raw_demand_values[req.req_id] / max_raw_demand
        reddit_demand_score = round(100.0 * (demand_ratio ** 0.78), 1) if mentions > 0 else 0.0

        # Pain severity blends % of posts expressing pain/bugs + explicit request density
        pain_ratio = (pain_mentions / mentions) if mentions > 0 else 0.0
        request_ratio = (request_mentions / mentions) if mentions > 0 else 0.0
        pain_severity_score = round(
            min(100.0, 10.0 + pain_ratio * 80.0 + request_ratio * 20.0), 1
        ) if mentions > 0 else 10.0

        weighted = compute_weighted_score(
            reddit_demand=reddit_demand_score,
            pain_severity=pain_severity_score,
            educational_value=float(req.educational_value),
            feasibility=float(req.feasibility),
        )
        urd = classify_urd_priority(weighted)

        # Select top 4 evidence posts (prioritize posts with selftext/pain + high engagement)
        evidence_sorted = sorted(
            items,
            key=lambda x: (x["has_pain"], x["engagement"], len(x["snippet"])),
            reverse=True,
        )[:4]

        results.append(
            {
                "req_id": req.req_id,
                "title_fa": req.title_fa,
                "title_en": req.title_en,
                "category": req.category,
                "category_fa": req.category_fa,
                "qfd_type": req.qfd_type,
                "qfd_type_fa": req.qfd_type_fa,
                "epic_fa": req.epic_fa,
                "description_fa": req.description_fa,
                "user_story_fa": req.user_story_fa,
                "story_points": req.story_points,
                "estimated_hours": req.estimated_hours,
                "sla_metric_fa": req.sla_metric_fa,
                "mentions": mentions,
                "mention_share_pct": round((mentions / total_matched_mentions) * 100.0, 1),
                "pain_mentions": pain_mentions,
                "pain_ratio_pct": round(pain_ratio * 100.0, 1),
                "request_mentions": request_mentions,
                "total_upvotes": total_upvotes,
                "total_comments": total_comments,
                "monthly_counts": dict(sorted(req_monthly[req.req_id].items())),
                "scores": {
                    "reddit_demand": reddit_demand_score,
                    "pain_severity": pain_severity_score,
                    "educational_value": req.educational_value,
                    "feasibility": req.feasibility,
                    "weighted_score": weighted,
                },
                "urd_priority": urd,
                "sample_posts": [
                    {
                        "id": p["id"],
                        "title": p["title"],
                        "snippet": p["snippet"],
                        "date": p["date"],
                        "flair": p["flair"],
                        "score": p["score"],
                        "num_comments": p["num_comments"],
                        "has_pain": p["has_pain"],
                        "permalink": p["permalink"],
                    }
                    for p in evidence_sorted
                ],
            }
        )

    # Sort descending by weighted_score, then mentions
    results.sort(key=lambda r: (r["scores"]["weighted_score"], r["mentions"]), reverse=True)
    for rank, item in enumerate(results, start=1):
        item["rank"] = rank

    summary = {
        "total_posts_analyzed": len(posts),
        "posts_matched_to_requirements": len(matched_post_ids),
        "match_coverage_pct": round((len(matched_post_ids) / max(1, len(posts))) * 100.0, 1),
        "total_pain_posts": pain_post_total,
        "total_request_posts": request_post_total,
        "total_requirements": len(results),
        "mandatory_count": sum(1 for r in results if r["urd_priority"]["tier_en"] == "Mandatory"),
        "desirable_count": sum(1 for r in results if r["urd_priority"]["tier_en"] == "Desirable"),
        "optional_count": sum(1 for r in results if r["urd_priority"]["tier_en"] == "Optional"),
        "future_count": sum(1 for r in results if r["urd_priority"]["tier_en"] == "Future Enhancement"),
        "avg_weighted_score": round(
            sum(r["scores"]["weighted_score"] for r in results) / max(1, len(results)), 1
        ),
        "weights": SCORING_WEIGHTS,
    }

    return {
        "metadata": metadata,
        "summary": summary,
        "requirements": results,
    }


def export_csv(requirements: List[Dict[str, Any]], csv_path: Path) -> None:
    fieldnames = [
        "rank", "req_id", "title_fa", "category_fa", "qfd_type_fa",
        "mentions", "pain_ratio_pct", "total_upvotes", "total_comments",
        "reddit_demand", "pain_severity", "educational_value", "feasibility",
        "weighted_score", "urd_priority_fa", "moscow", "story_points", "estimated_hours",
    ]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in requirements:
            writer.writerow(
                {
                    "rank": r["rank"],
                    "req_id": r["req_id"],
                    "title_fa": r["title_fa"],
                    "category_fa": r["category_fa"],
                    "qfd_type_fa": r["qfd_type_fa"],
                    "mentions": r["mentions"],
                    "pain_ratio_pct": r["pain_ratio_pct"],
                    "total_upvotes": r["total_upvotes"],
                    "total_comments": r["total_comments"],
                    "reddit_demand": r["scores"]["reddit_demand"],
                    "pain_severity": r["scores"]["pain_severity"],
                    "educational_value": r["scores"]["educational_value"],
                    "feasibility": r["scores"]["feasibility"],
                    "weighted_score": r["scores"]["weighted_score"],
                    "urd_priority_fa": r["urd_priority"]["tier_fa"],
                    "moscow": r["urd_priority"]["moscow"],
                    "story_points": r["story_points"],
                    "estimated_hours": r["estimated_hours"],
                }
            )


def generate_markdown_scoring_doc(report: Dict[str, Any], md_path: Path) -> None:
    meta = report["metadata"]
    summary = report["summary"]
    reqs = report["requirements"]

    lines: List[str] = [
        "# جدول امتیازدهی و اولویت‌بندی نیازمندی‌های نرم‌افزار آموزش زبان",
        "",
        "> این سند به‌صورت خودکار از تحلیل داده‌های واقعی ۴ ماه اخیر انجمن `r/duolingo` در ردیت توسط اسکریپت `requirements_analyzer.py` تولید شده است.",
        "",
        "## ۱. خلاصه آماری استخراج داده‌ها (مهندسی نرم‌افزار داده‌محور)",
        "",
        f"- **بازه زمانی استخراج:** `{meta.get('window_start_utc', '')[:10]}` تا `{meta.get('window_end_utc', '')[:10]}` ({meta.get('lookback_days', 120)} روز / ۴ ماه اخیر)",
        f"- **منبع داده:** Reddit `r/{meta.get('subreddit', 'duolingo')}` (`{meta.get('source', '')}`)",
        f"- **تعداد کل پست‌های استخراج و تحلیل‌شده:** {summary['total_posts_analyzed']} پست یکتا",
        f"- **پست‌های مرتبط با نیازمندی‌های شناسایی‌شده:** {summary['posts_matched_to_requirements']} پست ({summary['match_coverage_pct']}٪ پوشش)",
        f"- **تعداد نیازمندی‌های استخراج‌شده:** {summary['total_requirements']} نیازمندی (اجباری: {summary['mandatory_count']} | مطلوب: {summary['desirable_count']} | اختیاری: {summary['optional_count']} | آینده: {summary['future_count']})",
        "",
        "## ۲. فرمول امتیازدهی وزن‌دار (Weighted Scoring Model)",
        "",
        "برای پرهیز از اولویت‌بندی سلیقه‌ای، امتیاز نهایی هر نیازمندی در مقیاس **۰ تا ۱۰۰** با ترکیب چهار معیار کمی محاسبه می‌شود:",
        "",
        "$$\\text{Weighted Score} = 0.35 \\times \\text{Reddit Demand} + 0.25 \\times \\text{Pain Severity} + 0.25 \\times \\text{Educational Value} + 0.15 \\times \\text{Feasibility}$$",
        "",
        "| معیار | وزن | نحوه محاسبه |",
        "| :--- | :---: | :--- |",
        "| **تقاضای کاربران ردیت (Reddit Demand)** | 35% | نرمال‌سازی فراوانی تکرار موضوع و نرخ تعامل (Upvotes + Comments) در پست‌های ۴ ماه اخیر `r/duolingo` |",
        "| **شدت مشکل و نارضایتی (Pain Severity)** | 25% | نسبت پست‌های حاوی شکایت، باگ، خطا یا ریسک ترک اپلیکیشن (Churn) و درخواست تغییر |",
        "| **ارزش آموزشی و کسب‌وکار (Educational Value)** | 25% | ارزیابی اثرگذاری مستقیم بر یادگیری واقعی زبان و ماندگاری کاربر |",
        "| **سهولت و امکان‌پذیری پیاده‌سازی (Feasibility)** | 15% | امکان‌پذیری فنی، هزینه توسعه و ریسک پیاده‌سازی در نسخه اول (MVP) |",
        "",
        "### نگاشت امتیاز به سطوح اولویت URD (اسلاید ۱۵۳ جزوه درس)",
        "- **امتیاز ≥ 70:** `نیاز اجباری` (Must-have) — این امکان **باید** در سیستم نهایی وجود داشته باشد.",
        "- **امتیاز 61 تا 69.9:** `نیاز مطلوب` (Should-have) — بهتر است در سیستم وجود داشته باشد مگر آنکه هزینه آن بسیار بالا باشد.",
        "- **امتیاز 56 تا 60.9:** `نیاز اختیاری` (Could-have) — می‌تواند در سیستم وجود داشته باشد.",
        "- **امتیاز < 56:** `بهینه‌سازی آینده` (Won't-have v1) — برای نسخه‌های آتی برنامه‌ریزی می‌شود.",
        "",
        "## ۳. جدول کامل امتیازدهی و اولویت‌بندی نیازمندی‌ها",
        "",
        "| رتبه | کد | عنوان نیازمندی | نوع | QFD | تعداد پست | تقاضا (۳۵٪) | شدت درد (۲۵٪) | ارزش آموزشی (۲۵٪) | امکان‌پذیری (۱۵٪) | **امتیاز نهایی** | اولویت URD | Story Points |",
        "| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for r in reqs:
        s = r["scores"]
        lines.append(
            f"| {r['rank']} | `{r['req_id']}` | {r['title_fa']} | {r['category_fa']} | {r['qfd_type_fa']} "
            f"| {r['mentions']} | {s['reddit_demand']} | {s['pain_severity']} | {s['educational_value']} "
            f"| {s['feasibility']} | **{s['weighted_score']}** | {r['urd_priority']['tier_fa']} | {r['story_points']} |"
        )

    lines.extend(
        [
            "",
            "## ۴. شواهد نمونه از پست‌های واقعی کاربران `r/duolingo`",
            "",
        ]
    )
    for r in reqs[:8]:
        lines.append(f"### {r['rank']}. {r['req_id']} — {r['title_fa']} (امتیاز: {r['scores']['weighted_score']})")
        lines.append(f"- **تعداد پست مرتبط:** {r['mentions']} | **نسبت نارضایتی/باگ:** {r['pain_ratio_pct']}٪ | **مجموع نظرات:** {r['total_comments']}")
        for sp in r["sample_posts"][:2]:
            lines.append(
                f"  - [{sp['date']}] «{sp['title']}» (Score: {sp['score']}, Comments: {sp['num_comments']}) — [مشاهده پست]({sp['permalink']})"
            )
        lines.append("")

    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Analyze r/duolingo posts and generate scoring matrix.")
    parser.add_argument("--input", default=str(base_dir / "data" / "raw_duolingo_posts.json"))
    parser.add_argument("--out-json", default=str(base_dir / "data" / "analyzed_requirements.json"))
    parser.add_argument("--out-csv", default=str(base_dir / "data" / "scoring_table.csv"))
    parser.add_argument("--out-md", default=str(base_dir.parent / "docs" / "04_Scoring_and_Prioritization.md"))
    args = parser.parse_args()

    raw_payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    posts = raw_payload.get("posts", [])
    metadata = raw_payload.get("metadata", {})

    report = analyze_posts(posts, metadata)

    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    export_csv(report["requirements"], Path(args.out_csv))
    generate_markdown_scoring_doc(report, Path(args.out_md))

    print(
        f"Analyzed {report['summary']['total_posts_analyzed']} posts -> "
        f"{report['summary']['total_requirements']} prioritized requirements."
    )
    for r in report["requirements"][:5]:
        print(
            f"  #{r['rank']:02d} {r['req_id']} [{r['scores']['weighted_score']:5.1f}] "
            f"({r['mentions']:4d} posts) {r['urd_priority']['tier_en']:10s} - {r['title_en']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
