#!/usr/bin/env python3
"""מערכת החדשות של "קוסם לך?".

שלושה תפקידים בריצה אחת, מהזול ליקר:
1. סורקים (בלי בינה מלאכותית): גוגל חדשות, הזנות של אתרי חדשות, ערוצי יוטיוב,
   ואינסטגרם (רק אם יש מפתח APIFY_TOKEN). מכל כתבה נשלפים גם פוסטים מוטמעים
   (X, אינסטגרם, טיקטוק, יוטיוב) עם שם החשבון — אלה מקור ראשוני.
2. דסק הקליטה (ג'מיני קל): ציון חדש/חשוב/מעניין, רמה, ומחזורים.
3. כתב (ג'מיני): טיוטה בעברית רק לידיעות שעברו את הדסק.

הפלט: data/desk.json. את הכותרת הראשית ואת הפרסום מחליט העורך (Claude) ובעל האתר.
הרצה ללא בינה מלאכותית (לבדיקה): python3 tools/newsroom/newsroom.py --no-ai
"""
import html as H, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
DESK = os.path.join(ROOT, "data", "desk.json")
STATE = os.path.join(ROOT, "data", "newsroom_state.json")
SOURCES = json.load(open(os.path.join(HERE, "sources.json"), encoding="utf-8"))
KEY = os.environ.get("GEMINI_API_KEY", "")
APIFY = os.environ.get("APIFY_TOKEN", "")
DESK_MODELS = ["gemini-flash-lite-latest", "gemini-flash-latest"]
WRITER_MODELS = ["gemini-flash-latest", "gemini-flash-lite-latest"]
MAX_AGE = timedelta(hours=48)
MAX_ARTICLES = 40
READ_BUDGET = 420  # שניות לקריאת כתבות לפני הדירוג
UA = {"User-Agent": "Mozilla/5.0 (compatible; kosem-lach-newsroom/2.0; +https://paperkite-lab.github.io/kosem-lach/)"}
NOW = datetime.now(timezone.utc)
KW = [k.lower() for k in SOURCES["keywords"]]
ATOM = "{http://www.w3.org/2005/Atom}"


def log(*a):
    print(*a, flush=True)


def fetch(url, data=None, headers=None, timeout=30):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return default


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def text_of(s):
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s or "", flags=re.S | re.I)
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def relevant(*parts):
    t = " ".join(p or "" for p in parts).lower()
    return any(k in t for k in KW)


def when_of(s):
    if not s:
        return None
    try:
        d = parsedate_to_datetime(s)
    except Exception:
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def key_of(title):
    return re.sub(r"\W+", "", (title or "").lower())[:80]


# ---------- 1. הסורקים ----------

def google_news():
    out = []
    for n, (q, hl, gl, ceid) in enumerate(SOURCES["google_news"]):
        if n:
            time.sleep(4)  # בלי הפסקה גוגל חוסם חלק מהחיפושים (429)
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
            {"q": q + " when:2d", "hl": hl, "gl": gl, "ceid": ceid})
        try:
            try:
                root = ET.fromstring(fetch(url))
            except urllib.error.HTTPError as e:
                if e.code != 429:
                    raise
                time.sleep(20)  # ניסיון שני אחרי חסימה זמנית
                root = ET.fromstring(fetch(url))
        except Exception as e:
            log("google news failed:", q, e); continue
        for it in root.iter("item"):
            src = it.find("source")
            name = src.text.strip() if src is not None and src.text else ""
            title = (it.findtext("title") or "").strip()
            if name:
                title = re.sub(r"\s+-\s+" + re.escape(name) + r"$", "", title)
            out.append({"title": title, "link": (it.findtext("link") or "").strip(), "source": name,
                        "source_home": src.get("url", "") if src is not None else "",
                        "published": it.findtext("pubDate"), "via": "גוגל חדשות"})
    return out


def feeds():
    out = []
    for name, url in SOURCES["feeds"]:
        try:
            root = ET.fromstring(fetch(url))
        except Exception as e:
            log("feed failed:", name, str(e)[:120]); continue
        items = list(root.iter("item")) or list(root.iter(ATOM + "entry"))
        n = 0
        for it in items:
            title = text_of(it.findtext("title") or it.findtext(ATOM + "title"))
            link = (it.findtext("link") or "").strip()
            if not link:
                l = it.find(ATOM + "link")
                link = l.get("href", "") if l is not None else ""
            desc = text_of(it.findtext("description") or it.findtext(ATOM + "summary") or "")
            cats = " ".join(c.text or "" for c in it.findall("category"))
            if not relevant(title, desc, cats):
                continue
            n += 1
            out.append({"title": title, "link": link, "source": name, "teaser": desc[:400],
                        "published": it.findtext("pubDate") or it.findtext(ATOM + "updated")
                        or it.findtext(ATOM + "published"), "via": "הזנת האתר"})
        log(f"feed {name}: {len(items)} items, {n} relevant")
    return out


def youtube(state):
    ids, out = state.setdefault("yt_ids", {}), []
    for name, handle in SOURCES["youtube"]:
        cid = ids.get(handle)
        if not cid:
            try:
                page = fetch("https://www.youtube.com/" + handle, headers={"Accept-Language": "en"}).decode("utf-8", "ignore")
                m = re.search(r'"(?:channelId|externalId)":"(UC[\w-]{22})"', page)
                cid = ids[handle] = m.group(1) if m else ""
            except Exception as e:
                log("youtube handle failed:", handle, str(e)[:100]); continue
        if not cid:
            continue
        try:
            root = ET.fromstring(fetch("https://www.youtube.com/feeds/videos.xml?channel_id=" + cid))
        except Exception as e:
            log("youtube feed failed:", handle, str(e)[:100]); continue
        hp_channel = handle.lower() in ("@harrypotter", "@wizardingworld")
        for e in root.iter(ATOM + "entry"):
            title = e.findtext(ATOM + "title") or ""
            desc = ""
            for d in e.iter("{http://search.yahoo.com/mrss/}description"):
                desc = d.text or ""
            if not hp_channel and not relevant(title, desc):
                continue
            l = e.find(ATOM + "link")
            out.append({"title": title, "link": l.get("href", "") if l is not None else "",
                        "source": name + " (יוטיוב)", "teaser": desc[:400],
                        "published": e.findtext(ATOM + "published"), "via": "יוטיוב", "primary": True})
    return out


def instagram(state):
    if not APIFY:
        log("instagram: אין APIFY_TOKEN, מדלג"); return []
    # המסלול החינמי של Apify הוא 5 דולר בחודש: אינסטגרם נסרק לכל היותר פעם ב-8 שעות (כ-3 ביום),
    # בכל סוג הרצה (מתוזמנת או ידנית). INSTAGRAM=force עוקף את המגבלה בהרצה ידנית.
    # (בעבר נבדקה שעה קבועה, אבל GitHub מאחר בהרצות המתוזמנות ולכן הסריקה כמעט לא קרתה.)
    last = state.get("instagram_last")
    if os.environ.get("INSTAGRAM") != "force" and last:
        try:
            if NOW - datetime.fromisoformat(last) < timedelta(hours=8):
                log("instagram: נסרק ב-" + last + ", מדלג"); return []
        except Exception:
            pass
    state["instagram_last"] = NOW.isoformat(timespec="minutes")
    log("instagram: סורק", len(SOURCES["instagram"]["accounts"]), "חשבונות")
    accts = SOURCES["instagram"]["accounts"]
    body = json.dumps({"directUrls": [f"https://www.instagram.com/{a}/" for a in accts],
                       "resultsType": "posts", "resultsLimit": 3, "onlyPostsNewerThan": "2 days"}).encode()
    try:
        rows = json.loads(fetch("https://api.apify.com/v2/acts/apify~instagram-scraper/run-sync-get-dataset-items?token="
                                + APIFY, body, {"Content-Type": "application/json"}, timeout=280))
    except Exception as e:
        log("instagram failed:", str(e)[:150]); return []
    out = []
    for r in rows:
        cap = (r.get("caption") or "").strip()
        user = r.get("ownerUsername") or ""
        if not user or not r.get("url"):
            continue
        if user.lower() not in ("harrypotter", "wizardingworld", "potterkast") and not relevant(cap):
            continue
        out.append({"title": (cap.split("\n")[0] or "פוסט חדש")[:160], "link": r.get("url", ""),
                    "source": "@" + user + " (אינסטגרם)", "teaser": cap[:600],
                    "published": r.get("timestamp"), "via": "אינסטגרם", "primary": True,
                    "stats": {"likes": r.get("likesCount"), "comments": r.get("commentsCount"),
                              "views": r.get("videoViewCount")}})
    return out


EMBED_PATTERNS = [
    ("X", r"https?://(?:www\.|mobile\.)?(?:twitter|x)\.com/(\w{1,15})/status(?:es)?/(\d{6,25})"),
    ("אינסטגרם", r"https?://(?:www\.)?instagram\.com/(?:[\w.]+/)?(?:p|reel|tv)/([\w-]{5,})"),
    ("טיקטוק", r"https?://(?:www\.)?tiktok\.com/@([\w.]+)/video/(\d+)"),
    ("יוטיוב", r"https?://(?:www\.)?youtube(?:-nocookie)?\.com/embed/([\w-]{11})"),
    ("בלוסקיי", r"https?://bsky\.app/profile/([\w.:-]+)/post/(\w+)"),
]


def embeds(page):
    """פוסטים מוטמעים בכתבה. החיפוש רק בתוך בלוקי הטמעה (blockquote/iframe) כדי לא לתפוס
    קישורים כלליים של האתר עצמו בתחתית העמוד."""
    found, seen = [], set()
    blocks = re.findall(r"<blockquote[^>]*(?:twitter-tweet|instagram-media|tiktok-embed|bluesky-embed)[^>]*>.*?</blockquote>",
                        page, flags=re.S | re.I)
    blocks += re.findall(r"<iframe[^>]+src=\"[^\"]*(?:youtube|twitter|x\.com|instagram|tiktok)[^\"]*\"[^>]*>", page, flags=re.I)
    blocks += re.findall(r"data-(?:tweet-id|instgrm-permalink|embed-url|url)=\"[^\"]+\"", page, flags=re.I)
    for b in blocks:
        for plat, pat in EMBED_PATTERNS:
            for m in re.finditer(pat, b):
                url = m.group(0)
                k = (plat, m.groups()[-1])
                if k in seen:
                    continue
                seen.add(k)
                e = {"platform": plat, "url": url, "text": text_of(b)[:500]}
                if plat in ("X", "טיקטוק", "בלוסקיי"):
                    e["account"] = "@" + m.group(1)
                if plat == "אינסטגרם":
                    h = re.search(r"\(@([\w.]+)\)|shared by .*?@([\w.]+)", text_of(b))
                    if h:
                        e["account"] = "@" + (h.group(1) or h.group(2))
                if plat == "X" and "account" in e:
                    m2 = re.search(r"&mdash;\s*([^(<]+)\(@", b) or re.search(r"—\s*([^(]+)\(@", text_of(b))
                    if m2:
                        e["name"] = m2.group(1).strip()
                found.append(e)
    for e in found:
        if e["platform"] == "X" and len(e.get("text", "")) < 20:
            try:
                o = json.loads(fetch("https://publish.twitter.com/oembed?omit_script=1&url=" + urllib.parse.quote(e["url"]), timeout=15))
                e["name"] = o.get("author_name", e.get("name", ""))
                e["text"] = text_of(o.get("html", ""))[:500]
            except Exception:
                pass
    return found


def gn_decode(link):
    """קישור של גוגל חדשות מוצפן. מפענחים אותו לכתובת הכתבה האמיתית בשתי בקשות."""
    m = re.search(r"/articles/([\w-]+)", link)
    if not m:
        return ""
    gid = m.group(1)
    page = fetch("https://news.google.com/rss/articles/" + gid, timeout=20).decode("utf-8", "ignore")
    sg, ts = re.search(r'data-n-a-sg="([^"]+)"', page), re.search(r'data-n-a-ts="([^"]+)"', page)
    if not sg or not ts:
        return ""
    inner = ('["garturlreq",[["X","X",["X","X"],null,null,1,1,"US:en",null,1,null,null,null,null,null,0,1],'
             '"X","X",1,[1,1,1],1,1,null,0,0,null,0],"%s",%s,"%s"]') % (gid, ts.group(1), sg.group(1))
    body = urllib.parse.urlencode({"f.req": json.dumps([[["Fbv4je", inner, None, "generic"]]])}).encode()
    r = fetch("https://news.google.com/_/DotsSplashUi/data/batchexecute", body,
              {"Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"}, timeout=20).decode("utf-8", "ignore")
    u = re.search(r'garturlres\\",\\"(https?://[^"\\]+)', r)
    return u.group(1) if u else ""


def article_text(page):
    """טקסט הכתבה בלבד: בלי קוד, תפריטים, כותרות עליונות ותחתונות, ורק תגי <p> אמיתיים (לא <path> או <picture>)."""
    page = re.sub(r"<!--.*?-->", " ", page, flags=re.S)
    page = re.sub(r"<(script|style|svg|noscript|nav|header|footer|aside|form|button|template)\b[^>]*>.*?</\1\s*>", " ", page, flags=re.S | re.I)

    def body(chunk):
        ps = [text_of(x) for x in re.findall(r"<p(?:\s[^>]*)?>(.*?)</p\s*>", chunk, flags=re.S | re.I)]
        out = []
        for t in ps:
            if len(t) > 40 and t not in out and not re.search(r"[{};]\s*[\w-]+\s*:|function\s*\(|var\(--", t):
                out.append(t)
        return " ".join(out)
    arts = [body(a) for a in re.findall(r"<article\b[^>]*>(.*?)</article\s*>", page, flags=re.S | re.I)]
    best = max(arts, key=len, default="")
    return best if len(best) > 400 else body(page)


def tier_of(url, name=""):
    """דרגת אמינות של אתר לפי sources.json: א, ב, סינדיקציה (לפי הכלי המקורי) או ג."""
    host = urllib.parse.urlparse(url or "").netloc.lower()
    if host == "news.google.com":  # הקישור לא פוענח: מזהים לפי שם הכלי
        for t, names in SOURCES.get("tier_names", {}).items():
            if (name or "").strip().lower() in [x.lower() for x in names]:
                return t
        return "ג"
    for t, hosts in SOURCES.get("tiers", {}).items():
        if any(host == h or host.endswith("." + h) for h in hosts):
            return t
    return "ג"


def read_article(item):
    """שולף טקסט ופוסטים מוטמעים מהכתבה עצמה."""
    if item.get("via") in ("יוטיוב", "אינסטגרם"):
        return
    if "news.google.com" in item["link"]:
        time.sleep(2)
        try:
            real = gn_decode(item["link"])
        except Exception as e:
            real = ""; log("gn decode failed:", str(e)[:80])
        if not real:
            return
        item["link"] = real
    try:
        page = fetch(item["link"], timeout=25).decode("utf-8", "ignore")
    except Exception as e:
        log("article failed:", item["source"], str(e)[:80]); return
    item["excerpt"] = article_text(page)[:3000]
    em = embeds(page)
    if em:
        item["embeds"] = em
        item["primary"] = True


REVIEW = re.compile(r"\breviews?\b|\breviewed\b|rotten tomatoes|metacritic|critics?\b|\brecap\b|ביקורת|ביקורות|מבקרי", re.I)


def collect(state):
    raw = feeds() + youtube(state) + instagram(state) + google_news()
    seen_links, seen_keys = set(state.get("seen_links", [])), set(state.get("seen_keys", []))
    fresh, keys = [], set()
    for x in raw:
        d = when_of(x.get("published"))
        if not x["title"] or not x["link"] or (d and NOW - d > MAX_AGE):
            continue
        k = key_of(x["title"])
        if x["link"] in seen_links or k in seen_keys or k in keys:
            continue
        keys.add(k)
        x["published"] = d.isoformat(timespec="minutes") if d else ""
        fresh.append(x)
    # בימי פרקים מגיעות יותר מ-40 כתבות בבת אחת: ביקורות וציונים נכנסים לדסק ראשונים (הסדר הפנימי נשמר).
    fresh.sort(key=lambda x: 0 if REVIEW.search(x["title"]) else 1)
    log(f"collected {len(raw)} raw, {len(fresh)} new, {sum(1 for x in fresh if REVIEW.search(x['title']))} reviews")
    return fresh


# ---------- 2+3. דסק וכתב (ג'מיני) ----------

def gemini(models, prompt):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}).encode()
    for attempt in range(6):
        model = models[attempt % len(models)]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            r = json.loads(fetch(url, body, {"Content-Type": "application/json", "x-goog-api-key": KEY}, timeout=90))
            log("answered by", model)
            return json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
        except Exception as e:
            log("gemini", model, "failed:", str(e)[:200]); time.sleep(15 * (attempt + 1) if attempt < 5 else 0)
    return None


def site_titles():
    try:
        s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    except FileNotFoundError:
        return []
    t = re.findall(r'\bt:"([^"]{8,200})"', s)
    return t[:80]


DESK_PROMPT = """אתה דסק הקליטה של מערכת חדשות בעברית לאתר מעריצים ישראלי על סדרת הארי פוטר של HBO.
האתר מסקר את הסדרה כולה, כל העונות, ולא רק את העונה הראשונה (בכורה 25.12.2026), וגם את עולם הארי פוטר בישראל
(קהילות מעריצים, פוטרקאסט, אירועים, דיבוב). אתה לא כותב ולא מחליט על כותרת ראשית — אתה ממיין ומדרג בשביל העורך.

לכל מועמד תן ציון 0-2 לכל אחד משלושה:
- "new" (חדש): לא מופיע ברשימת "כבר באתר" למטה, ולא סיפור ישן שחוזר לסבב (ראיון ישן, מכתב שכבר דווח). אם זה סיפור ישן — 0.
- "important" (חשוב): משנה משהו לצופה או לסדרה: ליהוק (ליהוק שקובע את הסדרה כולה, כמו וולדמורט הבוגר או דמות ראשית בכל עונה = 2),
  מועדים ודרכי צפייה, טריילר, ביקורות וציונים, החלטות של HBO (עונות, תקציב), שינוי מהספרים, הצהרה רשמית.
- "interesting" (מעניין): מפתיע, מרגש, מאחורי הקלעים, שיחת מעריצים, פוסט של רולינג/יוצר/שחקן, זווית ישראלית.

כלל: ידיעה ראויה רק אם לפחות שניים מהשלושה גדולים מ-0.
דרג לפי תוכן הכתבה ("teaser"), לא לפי הכותרת: כתבה שנשמעת כמו השקה או מדריך יכולה להכיל פרט חדש.
סצנה, דמות או עלילה שלא היו בספר, או שינוי מהספר, שיוצרי הסדרה או HBO מסרו = "important" 2 ו-"level" "כותרת", אלא אם אותה סצנה עצמה כבר באתר.
"כבר באתר" פירושו שאותה עובדה עצמה מופיעה שם, לא רק אותו נושא כללי.
פרסומי שגרה של HBO שלא מוסרים מידע (סרטוני אווירה כמו אח בוערת/Yule Log, גרפיקות ספירה לאחור, קישוטים) — "לא".
כתבת דעה, רשימה, מדריך צפייה או סיכום בלי מידע חדש — לכל היותר "ידיעה", ולרוב "דואר".
דיווח שמסתמך על "מקורות" או "לפי דיווח" בלי הודעה רשמית — ציין זאת ב-why.
"level" אחד מ:
 "קריטי" — נדיר מאוד, רק אחד מאלה: ליהוק שקובע את הסדרה כולה (כמו וולדמורט הבוגר או דמות ראשית), טריילר רשמי ראשי,
   מועד שידור שהשתנה, ביקורות המבקרים הראשונות עם ציונים, חידוש או ביטול עונה, הצהרה אישית של רולינג או של היוצרים שמעוררת סערה.
   תקציב, תוכניות עתידיות, רשימות שינויים וראיונות — אינם "קריטי".
 "כותרת" — ראויה לכותרת ראשית ביום רגיל (חדש+חשוב, או פוסט משמעותי של רולינג/יוצר/שחקן).
 "ידיעה" — ראויה לרשימת החדשות.
 "דואר" — שורה קצרה בפס המתגלגל בלבד (טרי וקשור לסדרה, אבל קטן).
 "לא" — לא נכנס (לא קשור לסדרה של HBO או לעולם הארי פוטר בישראל, ממוחזר, שמועה בלי מקור, משחקים/פארקים/סחורה בלי חדשות).
"cluster": מזהה קצר באנגלית לאותו סיפור, כך שכמה כתבות על אותו אירוע יקבלו אותו מזהה.
"spoiler": true אם יש פרטי עלילה מעבר לספר הראשון.
"why": משפט אחד בעברית — למה הרמה הזאת.
החזר JSON בלבד: רשימה של {"i","new","important","interesting","level","cluster","spoiler","why"}.

כבר באתר (כותרות אחרונות):
{SITE}

סיפורים שכבר ממתינים בדסק (אם המועמד הוא אותו אירוע, השתמש בדיוק באותו "cluster", גם אם הכותרת מנוסחת אחרת):
{OPEN}

כבר טופלו בדסק בימים האחרונים (אם המועמד הוא אותו אירוע בלי עובדה חדשה: "new" = 0 ו-"level" = "לא"):
{DONE}

מועמדים:
{ITEMS}
"""

WRITER_PROMPT = """אתה כתב באתר מעריצים ישראלי על סדרת הארי פוטר של HBO. כתוב טיוטות בעברית טבעית וקולחת, כמו כתב ולא כמו תרגום.
כללים: רק עובדות שמופיעות בחומר שלפניך — בלי להמציא ובלי להשלים מהזיכרון. אל תעתיק משפטים — נסח מחדש.
ציטוט קצר מותר רק אם הוא מופיע בחומר, עד 12 מילים, ורק כשהניסוח עצמו חשוב. שמות שחקנים בעברית.
בלי ספוילרים מעבר לספר הראשון. אם המקור הוא פוסט מוטמע או פוסט ברשת — ציין את שם החשבון.
אם אין מקור ראשוני (הודעה רשמית, דברי האדם עצמו, פוסט שלו) — הוסף "לפי דיווח ב-<שם האתר>".
סגנון: הכותרת ב"קול חדשות מעריצים" — חמה וחיה אבל מדויקת, נושא ופועל פעיל, מספרת את כל הידיעה, בלי פיתיון ובלי הגזמה
(למשל: "סוף לניחושים: <שחקן> הוא וולדמורט הבוגר של HBO"). הגוף בסגנון חדשותי נקי: המשפט הראשון אומר מי עשה מה ומתי,
אחר כך למה זה חשוב למעריץ, ואז הקשר. פועל לפי הוודאות: הודיעה/חשפה (רשמי), אמר/סיפר/כתב (דברי האדם), "לפי דיווח ב-" (לא מאושר).
לא לשפוט ליהוק או את רולינג, לא לחזור על סופרלטיבים שיווקיים. מונחים מהתרגום של גילי בר-הלל (מוגלגים, סלית'רין, קווידיץ').
לכל ידיעה החזר: {"cluster", "title": כותרת עד 70 תווים, "sum": 3-5 משפטים, "ticker": שורה עד 90 תווים,
"primary": קישור המקור הראשוני אם יש (אחרת ""), "check": מה העורך חייב לאמת לפני פרסום}.
החזר JSON בלבד: רשימה.

חומר:
{ITEMS}
"""


# רשת ביטחון (22.12.2026): חידוש בעלילה לעומת הספר הוא תמיד "כותרת", גם אם המודל דירג נמוך או פסל.
# בודקים את הכותרת, ובגוף הכתבה רק ניסוחים חד-משמעיים.
CHANGE_TITLE = re.compile(r"new scenes?|adds? scenes?|scenes? (?:hbo|the books?|not in)|(?:not|never|aren.t|weren.t) in the books?|what (?:the )?books? didn|books?[- ]plus"
                          r"|(?:changes?|departs?|differs?) from the books?|new (?:storylines?|subplots?)|סצנות? חדש|לא (?:היו|היה|הופיעו?) בספר|שינוי(?:ים)? מהספר|עלילות? חדש", re.I)
CHANGE_TEXT = re.compile(r"books?[- ]plus|scenes? (?:that )?(?:aren.t|weren.t|not|never) in the (?:book|novel)|phone book", re.I)


def safety_net(x):
    d = x.setdefault("desk", {})
    if "potter" not in (x["title"] + (x.get("excerpt") or "")).lower() and "פוטר" not in x["title"]:
        return
    if CHANGE_TITLE.search(x["title"]) or CHANGE_TEXT.search(x.get("excerpt") or ""):
        if d.get("level") not in ("קריטי", "כותרת"):
            d["why"] = "רשת ביטחון: תוספת או שינוי לעומת הספר. " + (d.get("why") or "")
            d["level"] = "כותרת"
            d["cluster"] = d.get("cluster") or "book-additions"


def desk_and_write(fresh, waiting=(), done=()):
    # קודם קוראים את הכתבות ורק אחר כך מדרגים: כותרת לבדה מסתירה חדשות.
    t0 = time.time()
    for x in fresh[:MAX_ARTICLES]:
        if time.time() - t0 > READ_BUDGET:
            log("נגמר הזמן לקריאת כתבות"); break
        read_article(x)
    log("נקראו כתבות:", sum(1 for x in fresh if x.get("excerpt")), "מתוך", len(fresh[:MAX_ARTICLES]))
    site = "\n".join("- " + t for t in site_titles())
    brief = [{"i": n, "title": x["title"], "source": x["source"], "via": x["via"],
              "teaser": (x.get("excerpt") or x.get("teaser") or "")[:900],
              "embeds": [f'{e["platform"]} {e.get("account", "")}' for e in x.get("embeds", [])]}
             for n, x in enumerate(fresh[:40])]
    verdicts = gemini(DESK_MODELS, DESK_PROMPT.replace("{SITE}", site)
                      .replace("{OPEN}", "\n".join(f'- {s["cluster"]}: {(s.get("draft") or {}).get("title", "") or (s["sources"] or [{}])[0].get("title", "")}' for s in waiting) or "אין")
                      .replace("{DONE}", "\n".join("- " + ((s.get("draft") or {}).get("title", "") or s["cluster"]) for s in done) or "אין").replace("{ITEMS}", json.dumps(brief, ensure_ascii=False)))
    if verdicts is None:
        return None
    for v in verdicts:
        try:
            fresh[int(v["i"])]["desk"] = {k: v.get(k) for k in ("new", "important", "interesting", "level", "cluster", "spoiler", "why")}
        except Exception:
            pass
    for x in fresh:
        safety_net(x)
    groups = {}
    for x in fresh:
        d = x.get("desk") or {}
        if d.get("level") in ("קריטי", "כותרת", "ידיעה", "דואר"):
            groups.setdefault(d.get("cluster") or key_of(x["title"]), []).append(x)
    if not groups:
        return []
    material = []
    for c, xs in groups.items():
        material.append({"cluster": c, "level": xs[0]["desk"]["level"], "sources": [
            {"source": x["source"], "link": x["link"], "title": x["title"],
             "text": (x.get("excerpt") or x.get("teaser") or "")[:1200], "embeds": x.get("embeds", [])} for x in xs[:3]]})
    by = {}
    for b in range(0, len(material), 5):
        drafts = gemini(WRITER_MODELS, WRITER_PROMPT.replace("{ITEMS}", json.dumps(material[b:b + 5], ensure_ascii=False))) or []
        by.update({d.get("cluster"): d for d in drafts if isinstance(d, dict)})
    out = []
    for c, xs in groups.items():
        lead = max(xs, key=lambda x: (x["desk"].get("important") or 0) + (x["desk"].get("interesting") or 0))
        out.append({"cluster": c, "found": NOW.isoformat(timespec="minutes"), "status": "new",
                    "level": lead["desk"]["level"], "scores": {k: lead["desk"].get(k) for k in ("new", "important", "interesting")},
                    "why": lead["desk"].get("why", ""), "spoiler": bool(lead["desk"].get("spoiler")),
                    "draft": by.get(c, {}),
                    "_material": None if by.get(c) else next(m for m in material if m["cluster"] == c),
                    "sources": [{"name": x["source"], "url": x["link"], "title": x["title"], "published": x["published"],
                                 "via": x["via"], "primary": bool(x.get("primary")), "stats": x.get("stats"),
                                 "tier": "א" if x["via"] in ("יוטיוב", "אינסטגרם") and x.get("primary") else tier_of(x["link"], x["source"]),
                                 "excerpt": (x.get("excerpt") or "")[:2000]} for x in xs],
                    "embeds": [e for x in xs for e in x.get("embeds", [])]})
    return out


def shabbat(il=None):
    """שבת (השעות של איתמר, 24.12.2026): משישי 16:00 ועד שהשבת יוצאת, שעון ישראל, המערכת לא פועלת בכלל.
    מוצאי שבת: 17:30 בדצמבר, 18:10 בינואר ובפברואר (השבת יוצאת מאוחר יותר)."""
    from zoneinfo import ZoneInfo
    il = il or datetime.now(ZoneInfo("Asia/Jerusalem"))
    out = (17, 30) if il.month == 12 else (18, 10)
    return (il.weekday() == 4 and il.hour >= 16) or (il.weekday() == 5 and (il.hour, il.minute) < out)


def main():
    if shabbat():
        log("שבת — המערכת לא פועלת")
        return
    no_ai = "--no-ai" in sys.argv
    state = load(STATE, {})
    fresh = collect(state)
    for x in fresh[:60]:
        em = "; ".join(f'{e["platform"]} {e.get("account", "")} {e["url"]}' for e in x.get("embeds", []))
        log(f'- [{x["via"]}] {x["source"]}: {x["title"][:110]}' + (f"  ⟵ מוטמע: {em}" if em else ""))
    if no_ai:
        for x in [y for y in fresh if y["via"] != "גוגל חדשות"][:3] + [y for y in fresh if y["via"] == "גוגל חדשות"][:6]:
            read_article(x)
            log("  ->", x["link"][:120], "| embeds:", [(e["platform"], e.get("account")) for e in x.get("embeds", [])],
                "| excerpt chars:", len(x.get("excerpt", "")))
        save(STATE, state)
        return
    if not KEY:
        sys.exit("GEMINI_API_KEY חסר")
    desk = load(DESK, {"stories": [], "dropped": []})
    fresh = fresh[:40]  # השאר נשאר לריצה הבאה
    if fresh:
        stories = desk_and_write(fresh, [s for s in desk["stories"] if s["status"] == "new"],
                                 [s for s in desk["stories"] if s["status"] in ("used", "dup", "skipped")][-70:])
        if stories is None:
            # תקלה זמנית אצל גוגל: הפריטים לא סומנו כנראו, אז הם ייבדקו שוב בריצה הבאה.
            # מתריעים (ריצה אדומה ומייל) רק אחרי 3 כישלונות רצופים, כדי לא להציף במיילים.
            # בינתיים לא מחכים לו: מה שרשת הביטחון מזהה כחידוש לעומת הספר נכנס לדסק מיד, בלי דירוג ובלי טיוטה.
            state["gemini_fails"] = state.get("gemini_fails", 0) + 1
            urgent = []
            for x in fresh:
                safety_net(x)
                if (x.get("desk") or {}).get("level") == "כותרת":
                    urgent.append(x)
            known = {y["url"] for s in desk["stories"] for y in s["sources"]}
            for x in urgent:
                if x["link"] in known:
                    continue
                desk["stories"].append({"cluster": "net-" + re.sub(r"\W+", "-", x["title"].lower())[:40].strip("-"),
                    "found": NOW.isoformat(timespec="minutes"), "status": "new", "level": "כותרת", "scores": {},
                    "why": "רשת ביטחון, בלי דירוג (ג'מיני לא ענה)", "spoiler": False, "draft": {}, "_material": None,
                    "sources": [{"name": x["source"], "url": x["link"], "title": x["title"], "published": x["published"],
                                 "via": x["via"], "primary": bool(x.get("primary")), "stats": x.get("stats"),
                                 "tier": tier_of(x["link"], x["source"]), "excerpt": (x.get("excerpt") or "")[:2000]}],
                    "embeds": x.get("embeds", [])})
                state["seen_links"] = (state.get("seen_links", []) + [x["link"]])[-3000:]
                state["seen_keys"] = (state.get("seen_keys", []) + [key_of(x["title"])])[-3000:]
            log("רשת הביטחון הכניסה:", len(urgent))
            # כל השאר מוצגים לעורך כרשימה גולמית, כדי שיעבור עליהם בעצמו
            desk["raw"] = [{"title": x["title"], "source": x["source"], "url": x["link"], "excerpt": (x.get("excerpt") or "")[:600]} for x in fresh]
            save(DESK, desk)
            save(STATE, state)
            if state["gemini_fails"] >= 3:
                sys.exit(f"ג'מיני לא עונה כבר {state['gemini_fails']} ריצות ברציפות")
            print(f"::warning::ג'מיני לא ענה (פעם {state['gemini_fails']} ברציפות), ננסה בריצה הבאה")
            return
        state["gemini_fails"] = 0
        desk["raw"] = []
        old = {s["cluster"]: s for s in desk["stories"]}
        for s in stories:
            if s["cluster"] in old and old[s["cluster"]]["status"] == "new":
                o = old[s["cluster"]]
                o["sources"] += [x for x in s["sources"] if x["url"] not in {y["url"] for y in o["sources"]}]
                o["embeds"] += s["embeds"]
                o["updated"] = s["found"]
            else:
                desk["stories"].append(s)
        desk["dropped"] = (desk.get("dropped", []) + [
            {"title": x["title"], "source": x["source"], "why": (x.get("desk") or {}).get("why", "")}
            for x in fresh if (x.get("desk") or {}).get("level") in (None, "לא")])[-60:]
        log("stories:", len(stories))
    retry = [s for s in desk["stories"] if s.get("_material") and s["status"] == "new"][:5]
    if retry and KEY:
        got = gemini(WRITER_MODELS, WRITER_PROMPT.replace("{ITEMS}", json.dumps([s["_material"] for s in retry], ensure_ascii=False))) or []
        by = {d.get("cluster"): d for d in got if isinstance(d, dict)}
        for s in retry:
            if by.get(s["cluster"]):
                s["draft"], s["_material"] = by[s["cluster"]], None
        log("drafts retried:", len(retry), "filled:", sum(1 for s in retry if not s.get("_material")))
    # ידיעה שלא טופלה תוך 3 ימים כבר לא חדשות: מסמנים אותה כפגת תוקף, כדי שהעורך יתמקד בחדש.
    for s in desk["stories"]:
        if s["status"] == "new":
            try:
                t = datetime.fromisoformat(s.get("updated") or s["found"])
                if NOW - t > timedelta(days=3):
                    s["status"] = "expired"
            except Exception:
                pass
    keep_new = [s for s in desk["stories"] if s["status"] == "new"]
    rest = [s for s in desk["stories"] if s["status"] != "new"]
    desk["stories"] = (rest[-max(0, 150 - len(keep_new)):] if len(keep_new) < 150 else []) + keep_new[-150:]
    desk["updated"] = NOW.isoformat(timespec="minutes")
    state["seen_links"] = (state.get("seen_links", []) + [x["link"] for x in fresh])[-3000:]
    state["seen_keys"] = (state.get("seen_keys", []) + [key_of(x["title"]) for x in fresh])[-3000:]
    save(DESK, desk)
    save(STATE, state)
    crit = [s for s in desk["stories"] if s["status"] == "new" and s["level"] == "קריטי" and s["found"] == desk["updated"]]
    if crit:
        log("CRITICAL:", "; ".join(s["draft"].get("title", s["cluster"]) for s in crit))


if __name__ == "__main__":
    main()
