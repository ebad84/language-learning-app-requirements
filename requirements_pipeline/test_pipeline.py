#!/usr/bin/env python3
"""Unit tests for the Reddit r/duolingo extraction and requirements scoring pipeline."""

import unittest

from config import SCORING_WEIGHTS, classify_urd_priority
from reddit_extractor import filter_and_deduplicate, normalize_post
from requirements_analyzer import analyze_posts, compute_weighted_score


class TestRequirementsPipeline(unittest.TestCase):
    def test_normalize_and_filter_4_month_window(self) -> None:
        now = 1_796_500_000
        four_months_ago = now - 120 * 86400
        raw_posts = [
            {
                "id": "p1",
                "title": "Hearts system is frustrating",
                "selftext": "I hate running out of hearts when learning grammar.",
                "created_utc": now - 10 * 86400,
                "score": 120,
                "num_comments": 45,
                "permalink": "/r/duolingo/comments/p1/hearts/",
            },
            # Duplicate with higher score should win
            {
                "id": "p1",
                "title": "Hearts system is frustrating",
                "selftext": "I hate running out of hearts when learning grammar.",
                "created_utc": now - 10 * 86400,
                "score": 150,
                "num_comments": 50,
                "permalink": "/r/duolingo/comments/p1/hearts/",
            },
            # Too old (outside 4 months) -> must be excluded
            {
                "id": "old1",
                "title": "Old post from last year",
                "selftext": "Should not be included.",
                "created_utc": four_months_ago - 86400,
                "score": 999,
                "num_comments": 100,
            },
        ]
        norm = [p for p in (normalize_post(r, "test") for r in raw_posts) if p]
        filtered = filter_and_deduplicate(norm, four_months_ago, now)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["id"], "p1")
        self.assertEqual(filtered[0]["score"], 150)

    def test_weighted_scoring_formula(self) -> None:
        score = compute_weighted_score(100, 80, 90, 60, SCORING_WEIGHTS)
        expected = round(100 * 0.35 + 80 * 0.25 + 90 * 0.25 + 60 * 0.15, 2)
        self.assertEqual(score, expected)
        self.assertEqual(classify_urd_priority(score)["tier_en"], "Mandatory")
        self.assertEqual(classify_urd_priority(65.0)["tier_en"], "Desirable")
        self.assertEqual(classify_urd_priority(58.0)["tier_en"], "Optional")
        self.assertEqual(classify_urd_priority(54.0)["tier_en"], "Future Enhancement")

    def test_analyzer_classifies_and_ranks(self) -> None:
        sample_posts = [
            {
                "id": "a1",
                "title": "Why did they replace hearts with energy? So frustrating and greedy",
                "selftext": "Paywall makes the free version unusable. I want to cancel my subscription.",
                "flair": "Vent",
                "score": 450,
                "num_comments": 120,
                "created_utc": 1_796_000_000,
                "created_iso": "2026-11-30T10:00:00Z",
                "month": "2026-11",
                "permalink": "https://www.reddit.com/r/duolingo/comments/a1/",
                "source": "test",
            },
            {
                "id": "a2",
                "title": "App keeps freezing and crashing after latest update bug",
                "selftext": "Blank screen glitch on lesson end.",
                "flair": "Bug",
                "score": 85,
                "num_comments": 20,
                "created_utc": 1_796_100_000,
                "created_iso": "2026-12-01T10:00:00Z",
                "month": "2026-12",
                "permalink": "https://www.reddit.com/r/duolingo/comments/a2/",
                "source": "test",
            },
        ]
        report = analyze_posts(sample_posts, {"subreddit": "duolingo", "lookback_days": 120})
        self.assertEqual(report["summary"]["total_posts_analyzed"], 2)
        self.assertEqual(report["summary"]["posts_matched_to_requirements"], 2)
        ranks = [r["rank"] for r in report["requirements"]]
        self.assertEqual(ranks, list(range(1, len(ranks) + 1)))
        # Ensure descending score order
        scores = [r["scores"]["weighted_score"] for r in report["requirements"]]
        self.assertEqual(scores, sorted(scores, reverse=True))


if __name__ == "__main__":
    unittest.main()
