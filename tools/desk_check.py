#!/usr/bin/env python3
"""בדיקת סיום לעורך: אסור לסיים ריצה כשידיעות ברמת "קריטי" או "כותרת" עוד ממתינות בלי טיפול.
הרצה: python3 tools/desk_check.py   (קוד יציאה 1 = יש עוד עבודה)"""
import json, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = json.load(open(os.path.join(root, "data", "desk.json"), encoding="utf-8"))["stories"]
S = [s for s in ALL if s["status"] == "new"]
from datetime import datetime, timezone
_upd = json.load(open(os.path.join(root, "data", "desk.json"), encoding="utf-8"))["updated"]
_age = (datetime.now(timezone.utc) - datetime.fromisoformat(_upd)).total_seconds() / 3600
_raw = json.load(open(os.path.join(root, "data", "desk.json"), encoding="utf-8")).get("raw") or []
if _raw:
    print(f"ג'מיני לא דירג {len(_raw)} ידיעות. לעבור עליהן בעצמך (desk.json, השדה raw):")
    for x in _raw:
        print("  *", x["source"], "|", x["title"])
if _age > 4:
    print(f"אזהרה: הדסק לא התעדכן כבר {_age:.0f} שעות. אסור להסתמך עליו: לחפש חדשות בעצמך ולדווח על התקלה לאיתמר.")
# בדיקת פסילות (מ-22.12.2026): כפילות חייבת להצביע על ידיעה קיימת באתר, ופסילה חייבת לומר שהכתבה נקראה.
import re
SINCE = "2026-12-22T15:00"
site = open(os.path.join(root, "index.html"), encoding="utf-8").read()
titles = {t.replace('\\"', '"') for t in re.findall(r',t:"((?:[^"\\]|\\.)*)"', site) if t}
clusters = {s["cluster"] for s in ALL}
bad = []
for s in ALL:
    if max(s["found"], s.get("updated") or "") < SINCE:
        continue
    if s["status"] == "dup" and s.get("same_as") not in titles and (s.get("same_as") not in clusters or s.get("same_as") == s["cluster"]):
        bad.append(f'{s["cluster"]}: כפילות בלי same_as שמצביע על כותרת קיימת באתר או על סיפור אחר בדסק')
    if s["status"] == "skipped" and not (s.get("opened") and len(s.get("note") or "") > 8):
        bad.append(f'{s["cluster"]}: נפסלה בלי opened (הכתובת שנקראה, או "excerpt") ובלי נימוק')
rank = {"קריטי": 0, "כותרת": 1, "ידיעה": 2, "דואר": 3}
best = lambda s: min((x.get("tier", "ג") for x in s["sources"]), key=["א", "ב", "סינדיקציה", "ג"].index, default="ג")
S.sort(key=lambda s: (rank.get(s["level"], 9), ["א", "ב", "סינדיקציה", "ג"].index(best(s))))
for s in S:
    print(f'{s["level"]} | דרגה {best(s)} | {s["cluster"]} | {(s.get("draft") or {}).get("title", "")} | {s.get("note", "")}')
stuck = [s for s in S if s["level"] in ("קריטי", "כותרת") and (not s.get("note") or s["note"].startswith(("לא נפתח", "עוד לא נקרא")))]
print(f"ממתינות: {len(S)}. מתוכן קריטי/כותרת בלי טיפול: {len(stuck)}")
if stuck:
    print("\n".join(bad))
    sys.exit('עוד לא לסיים: אסור לכתוב "אין חדש" עד שכל אלה טופלו.')
if bad:
    print("\n".join(bad))
    sys.exit("עוד לא לסיים: יש פסילות בלי בדיקה. לפתוח את הכתבה ולהשלים.")
