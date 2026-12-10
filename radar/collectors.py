"""Live collector: Google News RSS per brand, tagged into trigger types.

Checks robots.txt first, sends a plain User-Agent, waits between calls and caches for a day
under .cache/. Brand-level public news only. No logins, no LinkedIn, no personal data.
New headlines come in unverified (origin 'live_news'): read the source before you pitch on it.
"""
from __future__ import annotations

import hashlib
import time
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

from . import config

UA = "kredence-growth-radar/1.0 (+research; brand-level public data)"
CACHE = Path(__file__).resolve().parent.parent / ".cache"
PAUSE = 1.5
_robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}


def _allowed(url: str) -> bool:
    p = urllib.parse.urlsplit(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser(base + "/robots.txt")
        try:
            rp.read()
        except Exception:
            rp = None
        _robots[base] = rp
    rp = _robots[base]
    return bool(rp) and rp.can_fetch(UA, url)


def fetch(url: str) -> bytes | None:
    CACHE.mkdir(exist_ok=True)
    key = CACHE / hashlib.sha1(url.encode()).hexdigest()
    if key.exists() and time.time() - key.stat().st_mtime < 86400:
        return key.read_bytes()
    if not _allowed(url):
        print(f"  skip (robots.txt): {url}")
        return None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=20) as r:
            body = r.read()
    except Exception as e:
        print(f"  fetch failed: {url} ({e.__class__.__name__})")
        return None
    key.write_bytes(body)
    time.sleep(PAUSE)
    return body


def tag(title: str) -> str | None:
    t = title.lower()
    for kind, words in config.NEWS_RULES:
        if any(w in t for w in words):
            return kind
    return None


def collect(accounts: list[dict], per_account: int = 5) -> list[dict]:
    out = []
    for acc in accounts:
        q = urllib.parse.quote(acc.get("news_query", acc["name"]) + " when:120d")
        body = fetch(f"https://news.google.com/rss/search?q={q}&hl=en-MY&gl=MY&ceid=MY:en")
        if not body:
            continue
        for item in ET.fromstring(body).iter("item"):
            title = item.findtext("title") or ""
            kind = tag(title)
            if not kind:
                continue
            try:
                d = parsedate_to_datetime(item.findtext("pubDate")).date().isoformat()
            except Exception:
                continue
            out.append({"account": acc["id"], "date": d, "type": kind, "title": title,
                        "source": item.findtext("link") or "", "source_name": "Google News",
                        "origin": "live_news"})
            per = sum(1 for o in out if o["account"] == acc["id"])
            if per >= per_account:
                break
    return out
