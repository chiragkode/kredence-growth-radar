"""Build the radar: python -m radar.build [--live] [--today YYYY-MM-DD]

Offline (default): scores the seed brands and the verified triggers in data/seed_accounts.json.
--live: also pulls recent public news per brand and merges new triggers (marked unverified).
Writes data/radar.json, data/radar.csv and site/index.html (open it in any browser).
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import shutil
from datetime import date, datetime, timezone
from pathlib import Path

from . import config, score

ROOT = Path(__file__).resolve().parent.parent


def md_to_html(md: str) -> str:
    """Small Markdown subset: headings, bullets, numbered lists, bold, links, paragraphs."""
    out, mode = [], None

    def inline(t: str) -> str:
        t = html.escape(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        return re.sub(r"\[(.+?)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)

    def close():
        nonlocal mode
        if mode:
            out.append(f"</{mode}>")
            mode = None

    for line in md.splitlines():
        s = line.rstrip()
        if not s:
            close(); continue
        m = re.match(r"^(#{1,4})\s+(.*)", s)
        if m:
            close(); n = len(m.group(1)) + 1
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); continue
        for tag, pat in (("ul", r"^[-*]\s+"), ("ol", r"^\d+\.\s+")):
            if re.match(pat, s):
                if mode != tag:
                    close(); out.append(f"<{tag}>"); mode = tag
                out.append(f"<li>{inline(re.sub(pat, '', s))}</li>")
                break
        else:
            close(); out.append(f"<p>{inline(s)}</p>")
    close()
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--live", action="store_true", help="pull recent public news per brand")
    ap.add_argument("--today", default=None, help="score as of this date (YYYY-MM-DD)")
    args = ap.parse_args()

    seed = json.loads((ROOT / "data" / "seed_accounts.json").read_text())
    accounts = seed["accounts"]
    triggers = [dict(t, origin=t.get("origin", "verified_seed")) for t in seed["triggers"]]
    if args.live:
        from . import collectors
        seen = {(t["account"], t["title"].lower()) for t in triggers}
        for t in collectors.collect(accounts):
            if (t["account"], t["title"].lower()) not in seen:
                triggers.append(t); seen.add((t["account"], t["title"].lower()))

    today = date.fromisoformat(args.today) if args.today else date.today()
    rows = score.rank(accounts, triggers, today)
    meta = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "as_of": today.isoformat(),
        "mode": "live" if args.live else "offline (seed + verified triggers)",
        "weights": config.WEIGHTS,
        "half_life_days": config.HALF_LIFE_DAYS,
        "tiers": config.TIERS,
        "lanes": config.LANES,
        "sectors": config.SECTOR_LABEL,
        "services": config.SERVICES,
        "win_rate": config.DEFAULT_WIN_RATE,
    }
    out = {"meta": meta, "accounts": rows}
    (ROOT / "data" / "radar.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    with open(ROOT / "data" / "radar.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank", "brand", "lane", "sector", "tier", "score", "why_now", "trigger_date", "source",
                    "big_idea", "first_move", "meet_first", "fee_estimate_rm"])
        for r in rows:
            t = r["triggers"][0] if r["triggers"] else {}
            w.writerow([r["rank"], r["name"], r["lane_label"], r["sector_label"], r["tier"], r["score"],
                        t.get("title", "Q1 festive window"), t.get("date", ""), t.get("source", ""),
                        r["idea"], r["first_move"], r["personas"][0], r["fee_estimate"]])

    plan = md_to_html((ROOT / "docs" / "PLAN.md").read_text())
    tpl = (ROOT / "radar" / "template.html").read_text()
    page = (tpl.replace("/*__DATA__*/null", json.dumps(out, ensure_ascii=False).replace("</", "<\\/"))
               .replace("<!--__PLAN__-->", plan))
    (ROOT / "site").mkdir(exist_ok=True)
    (ROOT / "site" / "index.html").write_text(page)
    shutil.copy(ROOT / "site" / "index.html", ROOT / "index.html")

    tiers = {t: sum(1 for r in rows if r["tier"] == t) for _, t in config.TIERS}
    print(f"scored {len(rows)} brands as of {today}: tiers {tiers}")
    for r in rows[:8]:
        print(f"  {r['rank']:>2}. {r['name']:<40} {r['tier']} {r['score']:>5}")
    print("wrote data/radar.json, data/radar.csv, site/index.html, index.html")


if __name__ == "__main__":
    main()
