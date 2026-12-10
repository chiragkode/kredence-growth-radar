# Kredence Growth Radar

A new-business tool for Kredence Creative Solutions. It ranks 23 Malaysian brands by **fit** and **timing** for Kredence, then gives each one a big idea, the Kredence case study to show, who to meet (by title) and a first move.

Built by Chirag Kode as part of my application for the Senior / Lead Business Development Strategist (Agency Sales) role in Kuala Lumpur.

**Live page:** open `index.html` (a copy of `site/index.html`). One self-contained file.

## What it shows

- **Three lanes:** grow an existing client, brands new to Malaysia, and Malaysian brands on the move.
- **A score out of 100** split into seven factors you can re-weight live on the page.
- **Why now:** each trigger with its public source and date. Triggers lose half their value every 90 days. An opening day or the end of an agency term counts as the peak.
- **The Q1 2027 brief calendar:** CNY (6 Feb) and Ramadan (from about 8 Feb) start two days apart, so festive briefs land in December and January.
- **Pipeline maths:** indicative fees x win rate, both editable.
- **A partner channel** and a **90-day plan** (also in `docs/PLAN.md`).

## Run it

Python 3.10+, standard library only.

```bash
python -m radar.build                      # seed brands + verified triggers
python -m radar.build --live               # also pull recent public news per brand
python -m radar.build --today 2026-12-10   # score as of a fixed date
```

Writes `data/radar.json`, `data/radar.csv` (CRM import), `site/index.html` and `index.html`.

## Scoring

score = sector fit 20 + timing 25 + festive season 10 + service breadth 15 + Kredence proof 10 + access 10 + budget 10. Every weight is in `radar/config.py`.

## Data rules

- Brand-level public data only: press, news feeds, company announcements.
- No LinkedIn scraping, no personal emails or phone numbers. Contacts are titles, not names.
- robots.txt is respected by the live collector.
- Scale bands, access scores and fees are planning assumptions, marked as such.
