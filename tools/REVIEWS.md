# REVIEWS: how to find and record them (owner's request, Dec 25, 2026)

Two groups, always kept apart. On the site they are called **המבקרים** and **המעריצים**.
- CRITIC: a person who reviews TV professionally, or for an outlet with an editor. Newspapers, magazines, culture sites, radio, and known critics with their own newsletter.
- FAN: everyone else who watched and gives an opinion: YouTube channels, fan podcasts, Reddit, personal blogs, fan sites.
If unsure, it is a fan. A news report about reactions is neither: use it only as a lead to the reviews behind it.

## What counts
Only an opinion on aired episodes, by someone who says they watched them, published after the episode came out (episodes 1 and 2: Dec 25, 10:00 Israel time; HBO sent no advance copies to most critics). Not trailers, not premiere-night tweets, not previews, recaps without an opinion, or AI-made summary sites and channels. One author counts once per episode, also when the text is republished (Yahoo, AOL, MSN: record the original).

## Search order: critics
1. Aggregators, for the list of links and the scores:
   - https://www.rottentomatoes.com/tv/harry_potter_and_the_philosophers_stone/s01
   - https://www.metacritic.com/tv/harry-potter/ and /tv/harry-potter/critic-reviews/
   - Rotten Tomatoes editorial, "first reviews" article (search: Harry Potter Philosopher's Stone first reviews Rotten Tomatoes)
2. Hebrew review pages (open each one, do not wait for search):
   - ynet: https://www.ynet.co.il/entertainment/category/568 (עינב שיף, סמדר שילוני)
   - mako / TVbee: https://www.mako.co.il/tvbee-tv-review
   - הארץ: https://www.haaretz.co.il/gallery/television/tv-review (חן חדד and others; mostly subscribers only)
   - וואלה תרבות (e.walla.co.il), ישראל היום (עידו ישעיהו), טיים אאוט, מעריב
   - Specialised: seret.co.il/critics/seriesreviews.asp, comicon.co.il, fisheye.co.il (עין הדג)
   Queries: "הארי פוטר ואבן החכמים" ביקורת סדרה · הארי פוטר HBO ביקורת פרק ראשון · הארי פוטר עינב שיף · הארי פוטר ביקורת וואלה / מאקו / הארץ / טיים אאוט
3. World critics (search name + "Harry Potter review"): Alison Herman (Variety), Daniel Fienberg (The Hollywood Reporter), Ben Travers (IndieWire), Alan Sepinwall (What's Alan Watching), Glen Weldon (NPR). By outlet: The Guardian, BBC, The Independent, The Telegraph, The Times, Empire, Radio Times, NME, The New York Times, Washington Post, TIME, Rolling Stone, Vulture, The A.V. Club, TV Insider, TVLine, IGN, Collider, GamesRadar+.
   Queries: "Harry Potter and the Philosopher's Stone" HBO review episode 1 · Harry Potter HBO review "two episodes" · Harry Potter series review <outlet>

## Search order: fans
1. YouTube: MuggleCast, Super Carlin Brothers, Harry Potter Theory, and open search: Harry Potter HBO episode 1 review · honest review · book fan reaction. Hebrew: הארי פוטר סדרה ביקורת / פרק 1.
2. Podcasts, Hebrew: פוטרקאסט, אקספקטו פודקאסטו, חוזרים לרציף ¾9 (Bepo / ynet).
3. Reddit (r/harrypotter, r/HarryPotteronHBO): the episode discussion threads. A thread is not one review; count only separate comments that give a clear opinion, and record at most 10 per thread, taken from both the top and the critical ones.
4. Blogs and Letterboxd-style posts, when a real person stands behind them.
Look for both praise and criticism on purpose. If the first ten are all positive, search once for "disappointed" / "מאכזב" (and the other way round), so the picture is not tilted.

## Paywalls and closed pages
Do not go around a paywall, a login or a block. Record what is openly visible: headline, sub-headline, opening lines, star rating, and the summary line on Rotten Tomatoes or Metacritic. Mark "read":"partial". A partial review counts for the percentage only when its verdict is clear from the open part. On the site add "(למנויים)" to the link.

## Freshness
WebFetch may serve a stored copy, sometimes weeks old: look at retrieved_at in the answer. If it is older than the episode, add ?n=<number> to the address and fetch again; if it is still old, use search with mode "extended".

## Scores: the site itself wins (owner, 26.12.2026)
A Rotten Tomatoes or Metacritic number is taken only from that site's own page. When an article about the score says something else, the site's own page wins, even if the article looks newer. Open both the series page (/tv/harry_potter_and_the_philosophers_stone) and the season page (/s01), and use the copy with the latest retrieved_at. Link that page as the source. If neither opens, keep the last number taken from the site, with its date, and tell the owner; do not replace it with a number from an article.

## Record every review in data/reviews.json
A list, newest first; create it if missing. One object per review:
{"ep":[1,2],"side":"critic|fan","outlet":"ynet","author":"עינב שיף","lang":"he","url":"...","date":"2026-12-25","verdict":"pos|mix|neg","score":"4/5 or empty","read":"full|partial","line":"what it says, in our own Hebrew words, up to 20 words, no spoilers","spoiler":false,"book":"read|not|unknown"}
- verdict is about the whole review, not one sentence. If its own score exists: 60% and up is pos, 40-59% mix, below 40% neg. Without a score, decide from its conclusion; if two readings are possible, it is mix.
- "book": whether the writer says they read the books. Never guess.
- Never invent an entry, a name or a number. Before adding, check that the url is not already there.

## Percentages (like Rotten Tomatoes, but ours)
percent = pos / all recorded reviews of that side for that episode. Always written with the number of reviews and the date beside it, visible without hovering: "82% · 17 ביקורות · נכון ל-26.12".
Do not show a percentage below 5 critics or below 10 fans; until then write "X מתוך Y". Scores of Rotten Tomatoes and Metacritic are shown separately, under their own names.
Next to the numbers, one or two sentences: what the two groups agree on and where they split.

## Until the owner approves the design
Collect into data/reviews.json from the premiere on, and use the reviews in EPISODES and ITEMS as EDITOR.md says. Do NOT build or publish a "המבקרים מול המעריצים" block, and do not put a fan percentage on the site, before he sees an example and approves it.
