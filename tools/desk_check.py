#!/usr/bin/env python3
"""בדיקת סיום לעורך: אסור לסיים ריצה כשידיעות ברמת "קריטי" או "כותרת" עוד ממתינות בלי טיפול.
הרצה: python3 tools/desk_check.py   (קוד יציאה 1 = יש עוד עבודה)"""
import json, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = [s for s in json.load(open(os.path.join(root, "data", "desk.json"), encoding="utf-8"))["stories"] if s["status"] == "new"]
rank = {"קריטי": 0, "כותרת": 1, "ידיעה": 2, "דואר": 3}
best = lambda s: min((x.get("tier", "ג") for x in s["sources"]), key=["א", "ב", "סינדיקציה", "ג"].index, default="ג")
S.sort(key=lambda s: (rank.get(s["level"], 9), ["א", "ב", "סינדיקציה", "ג"].index(best(s))))
for s in S:
    print(f'{s["level"]} | דרגה {best(s)} | {s["cluster"]} | {(s.get("draft") or {}).get("title", "")} | {s.get("note", "")}')
stuck = [s for s in S if s["level"] in ("קריטי", "כותרת") and (not s.get("note") or s["note"].startswith(("לא נפתח", "עוד לא נקרא")))]
print(f"ממתינות: {len(S)}. מתוכן קריטי/כותרת בלי טיפול: {len(stuck)}")
if stuck:
    sys.exit('עוד לא לסיים: אסור לכתוב "אין חדש" עד שכל אלה טופלו.')
