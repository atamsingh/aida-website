#!/usr/bin/env python3
"""Checks run before a post is published. Exits 1 if anything fails.

- every internal link and asset on every built page resolves
- every post body uses only the allowed tags, names no employer, has no em dashes,
  and is a sensible length
Usage: python3 tools/check_site.py [--strict-slug SLUG]
With --strict-slug, that post must also contain no <mark class="todo"> passages.

Charts and diagrams (see tools/visuals.py): a post may hold up to two
<figure data-visual="SLUG-N"></figure> placeholders, each backed by a valid
posts/visuals/SLUG-N.json whose chart source is linked in the post. With
--fetch-sources, every number in that post's charts must also appear on its
source page, fetched now.
"""
import glob
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import visuals  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
problems, notes = [], []

for f in glob.glob("**/index.html", recursive=True) + ["404.html"]:
    s = open(f, encoding="utf-8").read()
    d = os.path.dirname(f)
    for u in re.findall(r'(?:href|src)="([^"#]+)', s):
        if u.startswith(("http", "mailto:", "data:")):
            continue
        u = u.split("?")[0]
        t = os.path.normpath(os.path.join(d, u)) if not u.startswith("/") else u.lstrip("/")
        if u.endswith("/") or u in (".", "..") or os.path.isdir(t):
            t = os.path.join(t, "index.html")
        if not os.path.exists(t):
            problems.append(f"broken link in {f}: {u}")

strict = sys.argv[sys.argv.index("--strict-slug") + 1] if "--strict-slug" in sys.argv else None
ALLOWED = {"figure", "p", "h2", "h3", "ul", "ol", "li", "strong", "em", "a", "blockquote", "mark"}
EMPLOYERS = r"Stripe|Shopify|Fullscript|IRCC|EDC|Canadian Heritage|Export Development|Immigration, Refugees"
for f in sorted(glob.glob("posts/*.html")):
    slug = os.path.basename(f)[:-5]
    s = open(f, encoding="utf-8").read()
    words = len(re.sub(r"<[^>]+>", " ", s).split())
    bad_tags = set(re.findall(r"</?([a-zA-Z0-9]+)", s)) - ALLOWED
    if bad_tags:
        problems.append(f"{slug}: tags not allowed: {sorted(bad_tags)}")
    if re.search(EMPLOYERS, s):
        problems.append(f"{slug}: names an employer in the post body")
    if re.search("[—–]", s):
        problems.append(f"{slug}: contains an em or en dash")
    if not 800 <= words <= 1250:
        problems.append(f"{slug}: {words} words (expected 850 to 1,100)")
    if not s.lstrip().startswith('<p class="lead">'):
        problems.append(f"{slug}: must start with <p class=\"lead\">")
    todo = s.count('class="todo"')
    if todo and slug == strict:
        problems.append(f"{slug}: has {todo} highlighted passage(s); a new post must have none")
    elif todo:
        notes.append(f"{slug}: {todo} highlighted passage(s) still waiting for Atam to vet")
    vids = visuals.ids_in(s)
    if s.count("<figure") != len(vids):
        problems.append(f'{slug}: a <figure> must be exactly <figure data-visual="{slug}-N"></figure>')
    if len(vids) > visuals.MAX_PER_POST:
        problems.append(f"{slug}: {len(vids)} visuals; at most {visuals.MAX_PER_POST} per post")
    for vid in vids:
        if not vid.startswith(slug + "-"):
            problems.append(f"{slug}: visual id {vid} must start with {slug}-")
        if not (visuals.VISUALS / f"{vid}.json").exists():
            problems.append(f"{slug}: posts/visuals/{vid}.json not found")
            continue
        try:
            spec = visuals.load(vid)
        except ValueError as err:
            problems.append(f"{slug}: posts/visuals/{vid}.json is not valid JSON: {err}")
            continue
        problems.extend(f"{slug}: {m}" for m in visuals.problems(vid, spec, s))
        if spec.get("type") == "chart" and slug == strict and "--fetch-sources" in sys.argv:
            url = spec.get("source", {}).get("url", "")
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh) aidaconsulting-site-check"})
                page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
                text = " ".join(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", page)).split())
                for ser in spec.get("series", []):
                    for v in ser.get("values", []):
                        if visuals.fmt(v) not in text and visuals.fmt(v).replace(",", "") not in text:
                            problems.append(f"{slug}: visual {vid}: {visuals.fmt(v)} ({ser.get('name')}) not found on {url}")
            except Exception as err:  # noqa: BLE001
                problems.append(f"{slug}: visual {vid}: could not open {url} to confirm its numbers ({err})")
    built = f"blog/{slug}/index.html"
    if vids and os.path.exists(built) and open(built, encoding="utf-8").read().count('<figure class="viz') != len(vids):
        problems.append(f"{slug}: built page does not show all {len(vids)} visuals (run python3 build.py)")
    if f'"slug": "{slug}"' not in open("build.py", encoding="utf-8").read():
        problems.append(f"{slug}: not listed in POSTS in build.py")
    if not os.path.exists(f"blog/{slug}/index.html"):
        problems.append(f"{slug}: page not built (run python3 build.py)")

# Structured data (JSON-LD): every block must parse; every post needs a BlogPosting
# with author and dates; FAQPage only where the page shows the same questions.
import json  # noqa: E402
for f in sorted(glob.glob("**/index.html", recursive=True)):
    s = open(f, encoding="utf-8").read()
    found = []
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, flags=re.S):
        try:
            data = json.loads(block)
        except ValueError as err:
            problems.append(f"{f}: JSON-LD does not parse: {err}")
            continue
        found += data.get("@graph", [data])
    types = {d.get("@type") for d in found}
    if f.startswith("blog/") and f != "blog/index.html":
        post = next((d for d in found if d.get("@type") == "BlogPosting"), None)
        if not post:
            problems.append(f"{f}: no BlogPosting structured data")
        elif not (post.get("author", {}).get("name") and post.get("datePublished") and post.get("dateModified")):
            problems.append(f"{f}: BlogPosting needs author, datePublished and dateModified")
    if f == "index.html" and "ProfessionalService" not in types:
        problems.append("index.html: no Organization (ProfessionalService) structured data")
    for d in found:
        if d.get("@type") == "FAQPage":
            for q in d.get("mainEntity", []):
                if q["name"].replace("’", "'") not in re.sub(r"<[^>]+>", "", s).replace("&amp;", "&").replace("’", "'"):
                    problems.append(f"{f}: FAQPage question not shown on the page: {q['name']}")

sitemap = open("sitemap.xml", encoding="utf-8").read()
if sitemap.count("<url>") != sitemap.count("<lastmod>"):
    problems.append("sitemap.xml: every <url> needs a <lastmod> (run python3 build.py)")

# Industry pages name no employer at all (their text, not the shared header and footer).
industries = re.search(r'<nav class="footer-sectors".*?</nav>', open("index.html", encoding="utf-8").read(), flags=re.S)
for href in re.findall(r'href="([^"#]+/)"', industries.group(0) if industries else ""):
    f = f"{href}index.html"
    if os.path.exists(f):
        main = re.search(r"<main\b.*?</main>", open(f, encoding="utf-8").read(), flags=re.S).group(0)
        if re.search(EMPLOYERS, main):
            problems.append(f"{f}: an industry page names an employer")

used = {v for f in glob.glob("posts/*.html") for v in visuals.ids_in(open(f, encoding="utf-8").read())}
for j in sorted(visuals.VISUALS.glob("*.json")):
    if j.stem not in used:
        notes.append(f"posts/visuals/{j.name} is not used by any post")

for n in notes:
    print("note:", n)
if problems:
    print("FAILED")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("OK")
