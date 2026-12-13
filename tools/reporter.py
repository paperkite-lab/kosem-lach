#!/usr/bin/env python3
"""כתב החדשות האוטומטי של "קוסם לך?".
קורא חדשות מגוגל חדשות, מסנן את מה שכבר ראינו, ומבקש מג'מיני טיוטה בעברית.
כותב רק טיוטות לקובץ data/drafts.json. העורך (Claude) בודק ומפרסם."""
import json, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAFTS = os.path.join(ROOT, "data", "drafts.json")
KEY = os.environ.get("GEMINI_API_KEY", "")
MODELS = [m for m in os.environ.get("GEMINI_MODEL", "gemini-flash-latest,gemini-flash-lite-latest,gemini-2.5-flash").split(",") if m]
QUERIES = [
    ("HBO Harry Potter series", "en-US", "US", "US:en"),
    ("Harry Potter HBO episode", "en-US", "US", "US:en"),
    ("Harry Potter HBO cast", "en-GB", "GB", "GB:en"),
    ("הארי פוטר HBO", "he", "IL", "IL:he"),
]
MAX_AGE = timedelta(hours=48)
UA = {"User-Agent": "Mozilla/5.0 (kosem-lach news reporter)"}

def fetch(url, data=None, headers=None, timeout=40):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def news():
    now, out = datetime.now(timezone.utc), {}
    for q, hl, gl, ceid in QUERIES:
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
            {"q": q + " when:2d", "hl": hl, "gl": gl, "ceid": ceid})
        try:
            root = ET.fromstring(fetch(url))
        except Exception as e:
            print("rss failed:", q, e); continue
        for it in root.iter("item"):
            title = (it.findtext("title") or "").strip()
            link = (it.findtext("link") or "").strip()
            src = it.find("source")
            try:
                when = parsedate_to_datetime(it.findtext("pubDate"))
            except Exception:
                continue
            if not title or now - when > MAX_AGE:
                continue
            name = src.text.strip() if src is not None and src.text else ""
            title = re.sub(r"\s+-\s+" + re.escape(name) + r"$", "", title) if name else title
            key = re.sub(r"\W+", "", title.lower())[:80]
            out.setdefault(key, {"title": title, "link": link, "source": name,
                                 "source_url": src.get("url", "") if src is not None else "",
                                 "published": when.astimezone(timezone.utc).isoformat()})
    return list(out.values())

def load():
    try:
        with open(DRAFTS, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"seen": [], "drafts": []}

PROMPT = """אתה כתב חדשות לאתר מעריצים בעברית על סדרת הארי פוטר של HBO (העונה הראשונה, בכורה 25.12.2026).
לפניך כותרות חדשות מהיומיים האחרונים (JSON). לכל כותרת החלט אם היא חדשה אמיתית על הסדרה של HBO
(ליהוק, צילומים, טריילר, תאריכים, ביקורות, צפייה, פרקים, הצהרות של היוצרים). ספרים, משחקים, פארקים, הצגות, הסרטים הישנים ורכילות לא קשורה — לא רלוונטי.
אל תמציא שום פרט שלא מופיע בכותרת. אל תעתיק משפטים מהכותרת — נסח מחדש בעברית טבעית וקולחת.
החזר JSON בלבד: רשימה של אובייקטים {"i": מספר הכותרת, "relevant": true/false, "importance": 1-3 (3 = חדשה גדולה שראויה לכותרת ראשית),
"topic": אחד מ-"ליהוק","טריילרים","צילומים","תאריכים","ביקורות","פרקים","אחר",
"ticker": שורה אחת בעברית עד 90 תווים לפס החדשות, "summary": עד שני משפטים בעברית, "needs_check": מה העורך צריך לאמת}.
ללא ספוילרים מעבר למה שבכותרת. כותרות:
"""

def gemini(items):
    body = json.dumps({
        "contents": [{"parts": [{"text": PROMPT + json.dumps(
            [{"i": n, "title": x["title"], "source": x["source"]} for n, x in enumerate(items)],
            ensure_ascii=False)}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3},
    }).encode()
    for attempt in range(4):
        model = MODELS[attempt % len(MODELS)]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            r = json.loads(fetch(url, body, {"Content-Type": "application/json", "x-goog-api-key": KEY}, timeout=150))
            text = r["candidates"][0]["content"]["parts"][0]["text"]
            print("answered by", model)
            return json.loads(text)
        except Exception as e:
            print("gemini", model, "failed:", str(e)[:200]); time.sleep(15)
    return None

def main():
    if not KEY:
        sys.exit("GEMINI_API_KEY חסר")
    store = load()
    seen = set(store["seen"])
    fresh = [x for x in news() if x["link"] not in seen][:25]
    print("new headlines:", len(fresh))
    if not fresh:
        return
    verdicts = gemini(fresh)
    if verdicts is None:
        sys.exit("ג'מיני לא ענה, ננסה בריצה הבאה")
    stamp = datetime.now(timezone.utc).isoformat(timespec="minutes")
    added = 0
    for v in verdicts:
        try:
            x = fresh[int(v["i"])]
        except Exception:
            continue
        if v.get("relevant"):
            store["drafts"].append({**x, "found": stamp, "status": "new",
                                    "importance": v.get("importance", 1), "topic": v.get("topic", "אחר"),
                                    "ticker": v.get("ticker", ""), "summary": v.get("summary", ""),
                                    "needs_check": v.get("needs_check", "")})
            added += 1
    store["seen"] = (store["seen"] + [x["link"] for x in fresh])[-1500:]
    store["drafts"] = store["drafts"][-200:]
    store["updated"] = stamp
    os.makedirs(os.path.dirname(DRAFTS), exist_ok=True)
    with open(DRAFTS, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=1)
    print("drafts added:", added)

if __name__ == "__main__":
    main()
