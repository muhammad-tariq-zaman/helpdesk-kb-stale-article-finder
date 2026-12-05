import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from datetime import date
from main import days_old, load_articles, verdict


class TestHelpdeskKbStaleArticleFinder(unittest.TestCase):
    AS_OF = date(2026, 11, 20)

    def article(self, updated, views=10):
        return {"article_id": "KB-1", "title": "T", "category": "C",
                "updated": updated, "views": views}

    def test_days_old_counts_calendar_days(self):
        self.assertEqual(days_old(self.article(date(2026, 11, 19)), self.AS_OF), 1)
        self.assertEqual(days_old(self.article(date(2026, 11, 20)), self.AS_OF), 0)

    def test_stale_over_180_days(self):
        self.assertEqual(verdict(self.article(date(2026, 5, 22)), self.AS_OF)[0],
                         "STALE")

    def test_180_days_is_review_not_stale(self):
        self.assertEqual(verdict(self.article(date(2026, 5, 24)), self.AS_OF)[0],
                         "REVIEW")

    def test_91_days_is_review(self):
        self.assertEqual(verdict(self.article(date(2026, 8, 21)), self.AS_OF)[0],
                         "REVIEW")

    def test_90_days_is_current(self):
        self.assertEqual(verdict(self.article(date(2026, 8, 22)), self.AS_OF)[0],
                         "CURRENT")

    def test_heavily_read_stale_flagged(self):
        label, detail = verdict(self.article(date(2026, 2, 1), views=240),
                                self.AS_OF)
        self.assertEqual(label, "STALE")
        self.assertIn("heavily read", detail)
        self.assertIn("240 views", detail)

    def test_stale_low_traffic_not_flagged_heavily_read(self):
        _, detail = verdict(self.article(date(2026, 2, 1), views=5), self.AS_OF)
        self.assertNotIn("heavily read", detail)

    def test_invalid_date_row_skipped(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("article_id,title,category,last_updated,views_last_90_days\n"
                    "KB-1,T,C,soon,10\nKB-2,T,C,2026-10-20,5\n")
            path = f.name
        articles, skipped = load_articles(path)
        self.assertEqual(len(articles), 1)
        self.assertEqual(skipped, 1)
        os.unlink(path)


if __name__ == "__main__":
    unittest.main()
