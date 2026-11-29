"""Check candidate news feeds before any is added to config/sources.yaml (no model, no key, no cost).

Prints, for each candidate RSS feed: HTTP status, number of items, how many carry a summary, the newest date.
Also tries a few GDELT DOC query forms once each (5 s apart) to see which return on-topic headlines.
Run by the source-check workflow; nothing is stored.
"""
from __future__ import annotations

import json
import re
import time
import xml.etree.ElementTree as ET  # noqa: S405 - public news feeds, parsed for counts only

import httpx

UA = "Masader/1.0 (research brief generator; course project)"
FEEDS = {
    "bbc.business": "https://feeds.bbci.co.uk/news/business/rss.xml",
    "bbc.world": "https://feeds.bbci.co.uk/news/world/rss.xml",
    "aljazeera.all": "https://www.aljazeera.com/xml/rss/all.xml",
    "arabnews.all": "https://www.arabnews.com/rss.xml",
    "arabnews.economy": "https://www.arabnews.com/cat/4/rss.xml",
    "thenational.business": "https://www.thenationalnews.com/arc/outboundfeeds/rss/category/business/?outputType=xml",
    "gulfnews": "https://gulfnews.com/feed",
    "khaleejtimes": "https://www.khaleejtimes.com/rss",
    "middleeasteye": "https://www.middleeasteye.net/rss",
    "dailysabah.economy": "https://www.dailysabah.com/rssFeed/economy",
    "hurriyet.economy": "https://www.hurriyetdailynews.com/rss/economy",
    "alarabiya.business": "https://english.alarabiya.net/feed/rss2/en/business.xml",
    "almonitor": "https://www.al-monitor.com/rss",
    "un.middleeast": "https://news.un.org/feed/subscribe/en/news/region/middle-east/feed/rss.xml",
    "un.africa": "https://news.un.org/feed/subscribe/en/news/region/africa/feed/rss.xml",
    "gulftimes": "https://www.gulf-times.com/rssFeed/1",
    "trtworld": "https://www.trtworld.com/rss",
    "aa.economy": "https://www.aa.com.tr/en/rss/default?cat=economy",
    "guardian.middleeast": "https://www.theguardian.com/world/middleeast/rss",
    "guardian.business": "https://www.theguardian.com/uk/business/rss",
    "france24.middleeast": "https://www.france24.com/en/middle-east/rss",
    "dw.business": "https://rss.dw.com/rdf/rss-en-bus",
    "npr.world": "https://feeds.npr.org/1004/rss.xml",
    "thehindu.business": "https://www.thehindu.com/business/feeder/default.rss",
    "dawn": "https://www.dawn.com/feeds/home",
    "africanews": "https://www.africanews.com/feed/rss",
    "saudigazette": "https://saudigazette.com.sa/rssFeed/74",
    "zawya": "https://www.zawya.com/en/rss",
    "wam": "https://www.wam.ae/en/rss/feed/all",
    "spa": "https://www.spa.gov.sa/en/rss",
}
GDELT = "https://api.gdeltproject.org/api/v2/doc/doc"
QUERIES = [
    'Turkey (inflation OR "central bank" OR lira) sourcelang:english',
    '(Turkish OR Turkiye) (inflation OR lira) sourcelang:english',
    'near10:"Turkey inflation" sourcelang:english',
    'repeat3:"lira" sourcelang:english',
    'Somalia ("al-Shabaab" OR Mogadishu) sourcelang:english',
    '(solar OR renewable) (Saudi OR UAE OR Oman) project sourcelang:english',
    'repeat3:"solar" (Saudi OR UAE OR Oman) sourcelang:english',
    '(Tadawul OR "Dubai Financial Market" OR ADX) (IPO OR shares) sourcelang:english',
]


def feed(client: httpx.Client, url: str) -> dict:
    try:
        r = client.get(url, headers={"User-Agent": UA}, timeout=20.0, follow_redirects=True)
    except httpx.HTTPError as e:
        return {"error": type(e).__name__}
    out: dict = {"status": r.status_code}
    if r.status_code != 200:
        return out
    try:
        root = ET.fromstring(r.content)  # noqa: S314
    except ET.ParseError:
        return dict(out, error="not XML")
    items = [e for e in root.iter() if e.tag.split("}")[-1] in ("item", "entry")]
    def text(e, names):
        for c in e:
            if c.tag.split("}")[-1] in names and (c.text or "").strip():
                return re.sub(r"<[^>]+>", " ", c.text).strip()
        return ""
    summ = [text(e, ("description", "summary")) for e in items]
    dates = sorted(text(e, ("pubDate", "date", "updated", "published")) for e in items)
    return dict(out, items=len(items), with_summary=sum(len(s) > 40 for s in summ),
                median_summary_chars=sorted(len(s) for s in summ)[len(summ) // 2] if summ else 0,
                sample_title=text(items[0], ("title",))[:80] if items else None, a_date=dates[-1][:31] if dates else None)


def main() -> None:
    with httpx.Client() as client:
        for name, url in FEEDS.items():
            print("FEED", name, json.dumps(feed(client, url), ensure_ascii=False), flush=True)
        for q in QUERIES:
            time.sleep(8)
            try:
                r = client.get(GDELT, params={"query": q, "mode": "artlist", "format": "json", "maxrecords": 50, "timespan": "7d"},
                               headers={"User-Agent": UA}, timeout=30.0)
                try:
                    arts = r.json().get("articles", [])
                    out = {"status": r.status_code, "n": len(arts), "titles": [a.get("title", "")[:70] for a in arts[:6]]}
                except ValueError:
                    out = {"status": r.status_code, "text": r.text[:120]}
            except httpx.HTTPError as e:
                out = {"error": type(e).__name__}
            print("GDELT", json.dumps({"q": q, **out}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
