"""Find helpdesk knowledge-base articles that need a review, from a CSV.

Usage: python3 main.py sample-articles.csv [--as-of YYYY-MM-DD]
The CSV holds: article_id, title, category, last_updated,
views_last_90_days. Age is counted from --as-of (default: today). An
article is STALE when it was last updated more than 180 days ago,
REVIEW when it is 91 to 180 days old, and CURRENT at 90 days or less.
A stale article with 100 or more views in the last 90 days is flagged
as heavily read. Articles are listed oldest first. Rows with a bad
date are reported and skipped.
"""
import argparse
import csv
import sys
from datetime import date

STALE_DAYS = 180
REVIEW_DAYS = 90
HIGH_TRAFFIC_VIEWS = 100


def load_articles(path):
    articles = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                updated = date.fromisoformat(row["last_updated"].strip())
                views = int(row["views_last_90_days"])
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            articles.append({
                "article_id": row["article_id"], "title": row["title"],
                "category": row["category"], "updated": updated,
                "views": views,
            })
    return articles, skipped


def days_old(article, as_of):
    return (as_of - article["updated"]).days


def verdict(article, as_of):
    days = days_old(article, as_of)
    if days > STALE_DAYS:
        if article["views"] >= HIGH_TRAFFIC_VIEWS:
            return ("STALE", f"last updated {days} days ago, heavily read "
                             f"({article['views']} views in 90 days)")
        return ("STALE", f"last updated {days} days ago")
    if days > REVIEW_DAYS:
        return ("REVIEW", f"last updated {days} days ago")
    return ("CURRENT", f"last updated {days} days ago")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="KB articles CSV file")
    parser.add_argument("--as-of", default=None,
                        help="reference date YYYY-MM-DD (default: today)")
    args = parser.parse_args(argv)
    as_of = date.fromisoformat(args.as_of) if args.as_of else date.today()
    articles, skipped = load_articles(args.path)
    results = [(a, days_old(a, as_of), *verdict(a, as_of)) for a in articles]
    results.sort(key=lambda r: (-r[1], r[0]["article_id"]))
    print(f"Knowledge-base freshness as of {as_of.isoformat()}: "
          f"{len(results)} articles")
    for article, days, label, detail in results:
        print(f"{article['article_id']} {article['title']} "
              f"({article['category']}): {detail} - {label}")
    counts = {v: sum(1 for _, _, label, _ in results if label == v)
              for v in ("STALE", "REVIEW", "CURRENT")}
    print(f"{counts['STALE']} stale, {counts['REVIEW']} due for review, "
          f"{counts['CURRENT']} current.")
    if skipped:
        print(f"Skipped {skipped} row(s) with an unreadable date.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
