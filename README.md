# helpdesk-kb-stale-article-finder

Find helpdesk knowledge-base articles that need a review from a CSV: STALE over 180 days old, REVIEW 91-180 days, CURRENT 90 days or less, oldest first.

Sample input is included (sample-articles.csv).

## How to run

```sh
python3 main.py sample-articles.csv --as-of 2026-11-20
```

## Example output

```
Knowledge-base freshness as of 2026-11-20: 6 articles
KB-106 Old VPN client guide (VPN): last updated 345 days ago - STALE
KB-101 Reset your VPN password (VPN): last updated 292 days ago, heavily read (240 views in 90 days) - STALE
KB-102 Printer jam quick fix (Printers): last updated 189 days ago - STALE
KB-104 Wi-Fi troubleshooting (Network): last updated 142 days ago - REVIEW
KB-103 Set up email on iPhone (Email): last updated 87 days ago - CURRENT
KB-105 Request a new laptop (Hardware): last updated 31 days ago - CURRENT
3 stale, 1 due for review, 2 current.
```

Standard library only. Run the tests with `python3 -m unittest discover`.
