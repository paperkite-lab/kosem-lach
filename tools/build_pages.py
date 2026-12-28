#!/usr/bin/env python3
"""Builds the search-engine pages of the site from index.html.

index.html is the only file anyone edits. This script copies it into one folder per view
(start/, reviews/, cast/, timeline/), each with its own title, description and address, so
Google can list every view as its own page. It also writes sitemap.xml with today's date.

Run from the repository root after every change to index.html:
    python3 tools/build_pages.py
"""
import datetime
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://paperkite-lab.github.io/kosem-lach/"

PAGES = {
    "start": ("הארי פוטר למתחילים: מה צריך לדעת לפני סדרת HBO | קוסם לך?",
              "פעם ראשונה בעולם של הארי פוטר? הדמויות, המושגים והבתים של הוגוורטס, ומה צריך לדעת לפני הצפייה בסדרה של HBO, בלי ספוילרים."),
    "reviews": ("ביקורות על סדרת הארי פוטר של HBO | קוסם לך?",
                "כל הביקורות והתגובות לסדרת הארי פוטר של HBO בעברית: טריילרים, ליהוקים, המוזיקה, המחלוקת סביב רולינג והשינויים מהספר. מתעדכן כמה פעמים ביום."),
    "cast": ("מי זה מי בהארי פוטר של HBO? הדמויות והשחקנים | קוסם לך?",
             "שמונה דמויות מסדרת הארי פוטר של HBO, לפי הסדר שהארי פוגש אותן בספר, ומי משחק כל אחת. בלי ספוילרים למה שקורה בפרקים."),
    "timeline": ("ציר הזמן של סדרת הארי פוטר של HBO | קוסם לך?",
                 "מההכרזה ב-2023 ועד הבכורה ב-25.12.2026: כל האירועים, הטריילרים והליהוקים של סדרת הארי פוטר של HBO, ותאריכי שידור הפרקים."),
}


def set_meta(doc, attr, key, value):
    """Replace the content of <meta attr="key" content="..."> (it must exist once)."""
    pat = re.compile(r'(<meta %s="%s" content=")[^"]*(">)' % (attr, re.escape(key)))
    doc, n = pat.subn(lambda m: m.group(1) + html.escape(value, quote=True) + m.group(2), doc, count=1)
    if n != 1:
        raise SystemExit(f"meta {attr}={key} not found")
    return doc


def build():
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    for view, (title, desc) in PAGES.items():
        url = SITE + view + "/"
        doc = src
        doc, n = re.subn(r"<title>[^<]*</title>", "<title>" + html.escape(title) + "</title>", doc, count=1)
        assert n == 1
        # files load from the site root, and the page opens on its own view
        doc = doc.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../">', 1)
        doc = re.sub(r"(<html\b[^>]*?)>", r'\1 data-view0="%s">' % view, doc, count=1)
        doc = set_meta(doc, "name", "description", desc)
        doc = set_meta(doc, "property", "og:title", title)
        doc = set_meta(doc, "property", "og:description", desc)
        doc = set_meta(doc, "property", "og:url", url)
        doc, n = re.subn(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, doc, count=1)
        assert n == 1
        out = ROOT / view / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(doc, encoding="utf-8")

    today = datetime.date.today().isoformat()
    urls = [SITE] + [SITE + v + "/" for v in PAGES] + [SITE + "articles/"] + [SITE + "articles/" + p.parent.name + "/" for p in sorted((ROOT / "articles").glob("*/index.html"))] + [SITE + "review/" + p.parent.name + "/" for p in sorted((ROOT / "review").glob("*/index.html"))]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls]
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    print("built:", ", ".join(PAGES), "+ sitemap.xml")


if __name__ == "__main__":
    build()
