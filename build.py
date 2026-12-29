#!/usr/bin/env python3
"""Generates the static pages for aidaconsulting.ca.

Edit the content in this file, then run:  python3 build.py
It rewrites index.html, the landing pages and sitemap.xml. No dependencies.
"""
import hashlib
import html as html_lib
import re
from pathlib import Path
from urllib.parse import urljoin
import sys

sys.path.insert(0, str(Path(__file__).parent / "tools"))
import visuals  # noqa: E402  charts and diagrams in posts: see tools/visuals.py

ROOT = Path(__file__).parent
SITE = "https://www.aidaconsulting.ca"
# The contact form posts straight into this Google Form, so replies land in its
# existing responses sheet. The entry.* ids below are that form's field ids.
FORM_ID = "1FAIpQLSd4dWFzGbmAxxguMpqVNaVb6ff8SF5sv4adQ7LhOCOJPltsIQ"
FORM = f"https://docs.google.com/forms/d/e/{FORM_ID}/viewform"
FORM_POST = f"https://docs.google.com/forms/d/e/{FORM_ID}/formResponse"
# Web3Forms emails each enquiry to the address registered for this access key and
# tells the page whether it was accepted. The key is meant to be public.
# The Google Form above is kept as a silent backup copy of every enquiry.
WEB3FORMS_URL = "https://api.web3forms.com/submit"
WEB3FORMS_KEY = "3863af07-c2ec-4dc7-83ae-d8c8f4347ba2"
FIELD = {"name": "entry.2005620554", "email": "entry.1045781291", "phone": "entry.1166974658", "comments": "entry.839337160"}
TOPICS = ["AI strategy: where to start", "AI agents and assistants", "Data engineering and pipelines",
          "Data quality and governance", "Public-sector project", "Something else"]
LINKEDIN = "https://www.linkedin.com/in/atamsingh"
# Paste a Calendly or Google Calendar booking link here and every main button
# becomes "Book a 30-minute call". Leave empty to send people to the contact form.
BOOKING_URL = "https://calendly.com/atamsingh-aidaconsulting/30min"
BOOKING_LABEL = "Book a 30-minute call"

# Google tag, as supplied by Google Ads. Leave GOOGLE_TAG_ID empty to load no tracking.
# It can be a Tag Manager container id ("GTM-...") or a Google Ads tag id ("AW-...").
# The site sends two events to it: "contact_form_submit" when an enquiry is confirmed
# sent, and "booking_link_click" when a booking button is clicked. Create the
# conversions in Google Ads from those events.
# Optional: if Google Ads gives you send_to values of the form "AW-123/AbCdEf", put the
# "AW-..." id in GOOGLE_ADS_ID and the part after the "/" in the two labels, and the
# site will also report those conversions directly.
GOOGLE_ADS_ACCOUNT = "923-620-7990"   # account number, for reference only
GOOGLE_TAG_ID = "GTM-WK8PRBZP"
GOOGLE_ADS_ID = ""
GOOGLE_ADS_LEAD_LABEL = ""
GOOGLE_ADS_BOOKING_LABEL = ""
PRIVACY_UPDATED = "November 25, 2026"


def google_tag():
    if not GOOGLE_TAG_ID:
        return ""
    src = "gtm.js" if GOOGLE_TAG_ID.startswith("GTM-") else "gtag/js"
    config = "" if GOOGLE_TAG_ID.startswith("GTM-") else f"\n    gtag('config', '{GOOGLE_TAG_ID}');"
    return f"""  <script async src="https://www.googletagmanager.com/{src}?id={GOOGLE_TAG_ID}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());{config}
  </script>
"""


def conv(label):
    """send_to value for a conversion, or empty when tracking is not set up."""
    return f"{GOOGLE_ADS_ID}/{label}" if GOOGLE_ADS_ID and label else ""
LOGO = (ROOT / "partials/logo-mark.svg").read_text().strip()


def version(name):
    """Short content hash, appended to asset URLs so browsers pick up changes."""
    return hashlib.md5((ROOT / name).read_bytes()).hexdigest()[:8]

# Sources for the market figures quoted on the pages.
SRC_STATCAN = "https://www150.statcan.gc.ca/n1/daily-quotidien/260831/dq260831a-eng.htm"
SRC_GARTNER = "https://www.gartner.com/en/newsroom/press-releases/2025-02-26-lack-of-ai-ready-data-puts-ai-projects-at-risk"
SRC_GC_AI = "https://www.canada.ca/en/government/system/digital-government/digital-government-innovations/responsible-use-ai/gc-ai-strategy-overview.html"

# (link, label, shown in the header menu). Everything is shown in the footer.
NAV = [
    ("small-business/", "Small business", True),
    ("ai-consulting/", "AI consulting", True),
    ("ai-agents/", "AI agents", True),
    ("data-engineering/", "Data engineering", True),
    ("ai-ready-data/", "AI-ready data", False),
    ("blog/", "Blog", True),
]

ICONS = {
    "ai": '<circle cx="24" cy="24" r="5"/><circle cx="9" cy="11" r="3"/><circle cx="39" cy="11" r="3"/><circle cx="9" cy="37" r="3"/><circle cx="39" cy="37" r="3"/><path d="M11.5 13l8.5 7.5M36.5 13 28 20.5M11.5 35l8.5-7.5M36.5 35 28 27.500"/>',
    "compass": '<circle cx="24" cy="24" r="18"/><path d="M31 17l-4 10-10 4 4-10z"/>',
    "pipes": '<path d="M6 14h14v8H6zM28 26h14v8H28zM6 30h8M20 18h6a4 4 0 0 1 4 4v4M14 30h14"/>',
    "shield": '<path d="M24 5l15 6v11c0 10-6.5 17-15 21C15.5 39 9 32 9 22V11z"/><path d="M17 24l5 5 9-11"/>',
    "chart": '<path d="M6 40h36M8 34l9-10 8 6 14-18"/><circle cx="17" cy="24" r="2.5" fill="currentColor"/><circle cx="25" cy="30" r="2.5" fill="currentColor"/><circle cx="39" cy="12" r="2.5" fill="currentColor"/>',
    "screen": '<rect x="6" y="8" width="36" height="28" rx="4"/><path d="M18 42h12M14 28v-6M22 28V16M30 28v-9M36 28v-4"/>',
    "chat": '<path d="M8 10h32v22H22l-9 8v-8H8z"/><path d="M16 18h16M16 25h10"/>',
    "check": '<circle cx="24" cy="24" r="18"/><path d="M15 24l6 6 12-13"/>',
    "people": '<circle cx="17" cy="17" r="6"/><circle cx="34" cy="20" r="4.5"/><path d="M5 40c0-7 5-12 12-12s12 5 12 12M31 30c6 0 11 4 11 10"/>',
    "db": '<ellipse cx="24" cy="12" rx="14" ry="5"/><path d="M10 12v24c0 2.8 6.3 5 14 5s14-2.2 14-5V12M10 24c0 2.8 6.3 5 14 5s14-2.2 14-5"/>',
    "doc": '<path d="M14 6h14l8 8v28H14z"/><path d="M28 6v8h8M19 24h12M19 31h12M19 17h5"/>',
    "cloud": '<path d="M14 36a9 9 0 0 1-1-18 12 12 0 0 1 23 3 7.500 7.500 0 0 1-1 15z"/><path d="M24 23v9M20 28l4 4 4-4"/>',
}


def icon(name):
    return ('<svg class="card-icon" viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + ICONS[name].replace(".500", ".5") + "</svg>")


def ul(items, indent="              "):
    return "\n".join(f"{indent}<li>{i}</li>" for i in items)


# ---------------------------------------------------------------- layout

def layout(path, title, description, body, base, extra_head=""):
    """path: '' for home or 'slug/'. base: '' for home or '../' for subpages."""
    def links(header_only):
        return "\n".join(
            '        <a href="%s%s"%s>%s</a>' % (base, href, ' aria-current="page"' if path.startswith(href) else "", label)
            for href, label, in_header in NAV if in_header or not header_only
        )
    nav, footer_nav = links(True), links(False)
    footer_nav += '\n        <a href="%sprivacy/"%s>Privacy</a>' % (base, ' aria-current="page"' if path == "privacy/" else "")
    about = "#about" if path == "" else f"{base}#about"
    return f"""<!doctype html>
<html lang="en-CA">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{SITE}/{path}">
  <link rel="alternate" type="text/markdown" href="{SITE}/{path}index.md" title="Plain-text version of this page, for AI agents">
  <meta name="theme-color" content="#2a3060">

  <meta property="og:type" content="website">
  <meta property="og:url" content="{SITE}/{path}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{SITE}/assets/og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">

  <link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{base}assets/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{base}styles.css?v={version("styles.css")}">
{google_tag()}{extra_head}
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "ProfessionalService",
    "name": "AIDA Consulting Solutions",
    "url": "{SITE}/",
    "description": "AI and data consulting: AI strategy, AI agents and assistants, data engineering and data quality.",
    "founder": {{ "@type": "Person", "name": "Atam Singh", "sameAs": "{LINKEDIN}" }},
    "areaServed": "CA",
    "address": {{ "@type": "PostalAddress", "addressLocality": "Ottawa", "addressRegion": "ON", "addressCountry": "CA" }},
    "knowsAbout": ["Artificial intelligence consulting", "Generative AI", "AI agents", "Retrieval-augmented generation", "Data engineering", "Data quality", "Data governance"]
  }}
  </script>
</head>
<body>
  <a class="skip" href="#main">Skip to main content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="{base or './'}" aria-label="AIDA Consulting Solutions, home">
        {LOGO}
        <span>AIDA <span class="brand-sub">Consulting Solutions</span></span>
      </a>
      <nav class="main-nav" aria-label="Primary">
{nav}
        <a href="{about}">About</a>
      </nav>
      <details class="menu">
        <summary>Menu</summary>
        <nav aria-label="Mobile">
{nav}
          <a href="{about}">About</a>
        </nav>
      </details>
      <a class="btn btn-small" href="#contact">Get in touch</a>
    </div>
  </header>

  <main id="main">
{body}
  </main>

  <footer class="site-footer">
    <div class="wrap footer-inner">
      <p>© <span id="year">2026</span> AIDA Consulting Solutions · Ottawa, Canada</p>
      <nav aria-label="Footer">
{footer_nav}
        <a href="{about}">About</a>
      </nav>
    </div>
  </footer>

  <div class="reader" role="group" aria-label="Who this page is shown for">
    <a class="reader-opt is-on" href="#main" data-view="human" aria-current="true">Human</a>
    <a class="reader-opt" href="index.md" data-view="machine" type="text/markdown" title="See the plain-text version of this page that AI agents read">Machine</a>
  </div>

  <script>document.getElementById('year').textContent = new Date().getFullYear();</script>
  <script src="{base}assets/contact.js?v={version("assets/contact.js")}" defer></script>
  <script src="{base}assets/reader.js?v={version("assets/reader.js")}" defer></script>
</body>
</html>
"""


def booking_block():
    if not BOOKING_URL:
        return ""
    return f'''          <p class="contact-book"><a class="btn btn-accent js-booking" data-conv="{conv(GOOGLE_ADS_BOOKING_LABEL)}" href="{BOOKING_URL}" target="_blank" rel="noopener">{BOOKING_LABEL}</a><span>or send a message with the form</span></p>
'''


def primary_cta(label):
    """Main call-to-action button: the booking link if set, else the contact form."""
    if BOOKING_URL:
        return f'<a class="btn js-booking" data-conv="{conv(GOOGLE_ADS_BOOKING_LABEL)}" href="{BOOKING_URL}" target="_blank" rel="noopener">{BOOKING_LABEL}</a>'
    return f'<a class="btn" href="#contact">{label}</a>'


def contact(heading="Have an AI or data challenge? Let’s talk it through.",
            text="No pitch deck. Tell us what you are dealing with and we will tell you honestly whether we can help.",
            topic=None, page="Home", base=""):
    options = "\n".join(
        '                <option%s>%s</option>' % (" selected" if t == topic else "", t) for t in TOPICS)
    placeholder = "" if topic else '                <option value="" selected disabled>Choose one</option>\n'
    return f"""    <section class="section contact" id="contact">
      <div class="wrap contact-grid">
        <div class="contact-copy">
          <p class="eyebrow">Get in touch</p>
          <h2>{heading}</h2>
          <p>{text}</p>
          <ol class="next">
            <li><span>1</span>You tell us about your challenge</li>
            <li><span>2</span>We talk it through together</li>
            <li><span>3</span>You get a proposed plan and scope</li>
          </ol>
{booking_block()}          <p class="contact-alt">Prefer LinkedIn? <a href="{LINKEDIN}" target="_blank" rel="noopener">Message Atam directly</a>.</p>
        </div>

        <div class="form-card">
          <form class="contact-form" action="{WEB3FORMS_URL}" method="post" data-page="{page}" data-backup="{FORM_POST}" data-conv="{conv(GOOGLE_ADS_LEAD_LABEL)}"
                data-name="{FIELD["name"]}" data-email="{FIELD["email"]}" data-phone="{FIELD["phone"]}" data-comments="{FIELD["comments"]}">
            <input type="hidden" name="access_key" value="{WEB3FORMS_KEY}">
            <input type="hidden" name="from_name" value="AIDA Consulting website">
            <input type="hidden" name="subject" value="New enquiry from the website">
            <div class="field-row">
              <label>Name
                <input type="text" name="name" autocomplete="name" required>
              </label>
              <label>Work email
                <input type="email" name="email" autocomplete="email" required>
              </label>
            </div>
            <div class="field-row">
              <label><span>Organization <span class="optional">optional</span></span>
                <input type="text" name="company" autocomplete="organization">
              </label>
              <label><span>Phone <span class="optional">optional</span></span>
                <input type="tel" name="phone" autocomplete="tel">
              </label>
            </div>
            <label>What do you need help with?
              <select name="topic" required>
{placeholder}{options}
              </select>
            </label>
            <label>Tell us a little about it
              <textarea name="message" rows="5" required placeholder="What are you trying to achieve, and what is getting in the way?"></textarea>
            </label>
            <label class="hp" aria-hidden="true">Leave this field empty
              <input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off">
            </label>
            <button class="btn btn-accent" type="submit">Send message</button>
            <p class="form-note">We only use your details to reply to you. <a href="{base}privacy/">Privacy</a></p>
            <p class="form-error" role="alert" hidden>Something went wrong sending your message. Please try again, or <a href="{LINKEDIN}" target="_blank" rel="noopener">message us on LinkedIn</a>.</p>
          </form>
          <div class="form-done" role="status" tabindex="-1" hidden>
            <svg viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="24" cy="24" r="20"/><path d="M15 24l6 6 12-13"/></svg>
            <h3>Thanks, your message is on its way.</h3>
            <p>We will read it and reply by email.</p>
          </div>
        </div>
      </div>
    </section>"""


def results(items, heading, intro):
    tiles = "\n".join(f"          <div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in items)
    return f"""    <section class="section results" id="results">
      <div class="wrap">
        <p class="eyebrow">Results</p>
        <h2>{heading}</h2>
        <p class="section-intro">{intro}</p>
        <dl class="results-grid">
{tiles}
        </dl>
      </div>
    </section>"""


R = {
    "ai": ("AI in production", "Thousands of results interpreted by AI for practitioners, with human review and automated judges keeping quality in check."),
    "chatbot": ("Answers on demand", "An internal retrieval chatbot giving senior leaders context-specific answers with minimal manual work."),
    "team": ("10-person team", "Data scientists, developers and DevOps engineers led through the build of a tool used by 3,500+ people."),
    "fast": ("3× faster", "A business-critical pipeline processing 80 million rows an hour, re-engineered to run in a third of the time."),
    "saved": ("~$1M saved", "Cloud spend cut through automated cost and usage auditing after an on-prem migration."),
    "pb": ("5 PB", "Of unstructured data brought into privacy compliance, on a fixed regulatory deadline."),
    "rules": ("200+ rules", "Automated data quality checks running across more than 30 datasets."),
    "users": ("3,500+ users", "Serving themselves on a tool that monitors 3.2 million business time series a day."),
    "models": ("~300 models", "An enterprise data repository designed to model an entire programme’s data, with a team mentored to build it."),
    "release": ("2 hours back", "Every release cycle, after deployment preparation for a data team was automated."),
    "trained": ("Team trained", "Architecture documented and developers trained to maintain, test and extend the pipelines after hand-over."),
}

# ---------------------------------------------------------------- blog
# The body of each post is an HTML fragment in posts/<slug>.html.
# "featured" posts are the ones shown on the home page.
AUTHOR = "Atam Singh"
# Every post's "tag" must be one of these; they are the filter buttons on /blog/.
CATEGORIES = ["Getting started", "AI agents and assistants", "Data foundations", "Cost and payoff", "Privacy and risk", "News"]
POSTS = [
    {"slug": "how-to-check-ai-answers", "tag": "AI agents and assistants", "featured": True, "date": "2026-12-29",
     "title": "How to tell if an AI answer is right",
     "summary": "Wrong AI answers look just like right ones. A short answer key and a well-placed human check will catch the ones that matter.",
     "description": "How to tell if an AI answer is right: build a small answer key, match human review to the risk, and keep testing after launch. No technical skills needed."},
    {"slug": "what-drives-ai-project-cost", "tag": "Cost and payoff", "featured": True, "date": "2026-12-21",
     "title": "What drives the cost of an AI project",
     "summary": "The AI model is rarely the expensive part. Four things move the price of an AI project, and how to shrink each before you ask.",
     "description": "What drives the cost of an AI project: the state of your data, the systems it touches, how much checking it needs, and running costs after launch."},
    {"slug": "buy-or-build-ai-tools", "tag": "Getting started", "featured": True, "date": "2026-12-15",
     "title": "Buy an AI tool or build your own? A decision guide for owners",
     "summary": "Most businesses should buy their first AI tool. When building pays off, the questions that decide it, and the costs people forget.",
     "description": "Buy an AI tool or build your own? When buying is right, when building pays off, the questions that decide it, and the ongoing costs of each path."},
    {"slug": "what-ai-ready-data-means", "tag": "Data foundations", "featured": True, "date": "2026-12-10",
     "title": "What AI-ready data means for a 30-person company",
     "summary": "You do not need all your data ready for AI, only the data behind one task. Four steps, in order, and how to keep it ready.",
     "description": "What AI-ready data means for a smaller business: the four signs data is ready, the steps in order, the usual problems, and how to keep it ready."},
    {"slug": "let-ai-read-the-paperwork", "tag": "AI agents and assistants", "featured": False, "date": "2026-12-07",
     "title": "Let AI read the paperwork, and decide where a person checks",
     "summary": "AI can now read invoices, forms and long documents. The value comes from deciding which details a person still checks.",
     "description": "How AI can read invoices, forms and long documents for you, where a person still needs to check, and simple rules that catch most errors."},
    {"slug": "using-ai-only-at-the-edges", "tag": "News", "featured": False, "date": "2026-12-03",
     "title": "Small businesses are using AI, but only at the edges",
     "summary": "A new CFIB survey finds 21% of small businesses use AI, but only 1% use it across most of their operations.",
     "description": "CFIB's November 2026 survey shows AI use is spreading but shallow. What it takes to move AI from one-off tasks into the work your business relies on."},
    {"slug": "chatbot-that-knows-your-business", "tag": "AI agents and assistants", "featured": False, "date": "2026-11-25",
     "title": "A chatbot that actually knows your business",
     "summary": "How an AI assistant can answer from your own documents and show its sources, and what has to be true for it to work.",
     "description": "Generic chatbots know the internet, not your business. How an assistant can answer from your own documents, what makes it work, and when to skip it."},
    {"slug": "weekly-report-that-builds-itself", "tag": "Data foundations", "featured": False, "date": "2026-11-25",
     "title": "The weekly report that builds itself",
     "summary": "The hours spent copying numbers into a weekly report can be automated, and it is mostly plumbing, not AI.",
     "description": "How to automate the weekly report someone builds by hand: pull the numbers, agree the definitions, deliver on a schedule. No data team needed."},
    {"slug": "why-ai-projects-fail", "tag": "Getting started", "featured": False, "date": "2026-11-25",
     "title": "Why most AI projects fail, and the boring fix",
     "summary": "AI projects rarely fail because of the AI. They fail on scattered, untrusted information, and the fix is boring.",
     "description": "Most AI projects fail on the information underneath, not the AI. Here are the six steps, the boring fix, and how to tell where you are stuck."},
    {"slug": "is-your-business-ready-for-ai", "tag": "Getting started", "featured": False, "date": "2026-11-25",
     "title": "Five signs your business is ready for AI, and three signs it isn’t",
     "summary": "Eight quick tests to tell whether a first AI project will pay off, or whether “not yet” is the smarter answer.",
     "description": "A practical self-check: five signs your business is ready for a first AI project, three signs it is not yet, and what to do about each."},
    {"slug": "three-versions-of-every-customer", "tag": "Data foundations", "featured": False, "date": "2026-11-25",
     "title": "Why you have three versions of every customer",
     "summary": "The same customer, spelled three ways in three systems: why it happens, what it costs, and the fix that comes before AI.",
     "description": "Why the same customer shows up three ways in your accounting system, CRM and spreadsheets, what it costs, and how to fix it before any AI project."},
    {"slug": "is-your-data-safe-with-ai", "tag": "Privacy and risk", "featured": False, "date": "2026-11-25",
     "title": "Is your data safe with AI? Questions every Canadian business should ask",
     "summary": "Seven plain questions to ask before business information goes into an AI tool, and three habits that lower risk.",
     "description": "Seven plain questions to ask any AI vendor before your business information goes in, plus three simple habits that lower the risk today."},
]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def post_body(post):
    f = ROOT / "posts" / f"{post['slug']}.html"
    return f.read_text(encoding="utf-8").strip() if f.exists() else None


def available_posts():
    """Posts that have a body file, newest first."""
    return sorted((p for p in POSTS if post_body(p)), key=lambda p: p["date"], reverse=True)


def short_date(post):
    y, m, d = post["date"].split("-")
    return f"{MONTHS[int(m) - 1][:3]} {int(d)}, {y}"


def post_meta(post):
    y, m, d = post["date"].split("-")
    words = len(re.sub(r"<[^>]+>", " ", post_body(post)).split())
    return f"{MONTHS[int(m) - 1]} {int(d)}, {y}", max(1, round(words / 220))


def post_cards(posts, base):
    cards = []
    for p in posts:
        text = f"{p['title']} {p['summary']} {p['tag']}".lower().replace('"', "")
        cards.append(f"""          <a class="post-card" href="{base}blog/{p['slug']}/" data-tag="{p['tag']}" data-text="{text}">
            <span class="post-card-meta">{p['tag']} · {short_date(p)}</span>
            <strong>{p['title']}</strong>
            <span class="post-card-summary">{p['summary']}</span>
            <span class="post-card-more">Read the post</span>
          </a>""")
    return "\n".join(cards)


def home_blog():
    posts = [p for p in available_posts() if p["featured"]][:4]  # newest first
    if not posts:
        return ""
    return f"""    <section class="section" id="blog">
      <div class="wrap">
        <p class="eyebrow">From the blog</p>
        <h2>Plain answers to the questions owners ask.</h2>
        <div class="post-cards post-cards-4">
{post_cards(posts, "")}
        </div>
        <p class="examples-more"><a class="link-arrow" href="blog/">All posts</a></p>
      </div>
    </section>

"""


def blog_index():
    posts = available_posts()
    used = [c for c in CATEGORIES if any(p["tag"] == c for p in posts)]
    chips = "\n".join(f'            <button type="button" class="chip" data-filter="{c}">{c}</button>' for c in used)
    body = f"""    <section class="hero hero-blog" id="top">
      <div class="wrap">
        <p class="eyebrow">Blog</p>
        <h1>Plain answers about <em>AI and data.</em></h1>
        <p class="lede">Written for people who run a business, not a data team. No jargon, no hype, and honest about when AI is the wrong tool.</p>
      </div>
    </section>

    <section class="section section-alt blog-list">
      <div class="wrap">
        <div class="blog-tools">
          <div class="blog-filters" role="group" aria-label="Filter posts by topic">
            <button type="button" class="chip is-active" data-filter="">All</button>
{chips}
          </div>
          <label class="blog-search"><span class="visually-hidden">Search posts</span>
            <input type="search" placeholder="Search posts" autocomplete="off">
          </label>
        </div>
        <div class="post-cards">
{post_cards(posts, "../")}
        </div>
        <p class="blog-empty" hidden>No posts match. Try another topic or a different search.</p>
      </div>
    </section>

{contact(base="../")}
    <script src="../assets/blog.js?v={version("assets/blog.js")}" defer></script>"""
    return layout("blog/", "Blog: Plain Answers About AI and Data | AIDA Consulting",
                  "Plain-language posts about putting AI and data to work in a business, by Atam Singh of AIDA Consulting.",
                  body, "../")


def post_page(post):
    date, minutes = post_meta(post)
    others = [p for p in available_posts() if p["slug"] != post["slug"]][:3]
    more = f"""
    <section class="section section-alt">
      <div class="wrap">
        <p class="eyebrow">Keep reading</p>
        <div class="post-cards">
{post_cards(others, "../../")}
        </div>
      </div>
    </section>
""" if others else ""
    body = f"""    <article class="post">
      <header class="post-header">
        <div class="wrap post-wrap">
          <p class="eyebrow"><a href="../">Blog</a></p>
          <h1>{post['title']}</h1>
          <p class="post-meta">By <a href="../../#about">{AUTHOR}</a> · {date} · {minutes} min read</p>
        </div>
      </header>
      <div class="wrap post-wrap post-body">
{visuals.expand(post_body(post))}
      </div>
      <div class="wrap post-wrap">
        <aside class="post-author">
          {avatar("../../")}
          <p><strong>{AUTHOR}</strong> is the founder of AIDA Consulting Solutions. He has spent more than 10 years building data and AI systems, at Stripe, Shopify and Fullscript and in the federal public sector.</p>
        </aside>
      </div>
    </article>
{more}
{contact("Want to talk through how this applies to you?", "Tell us what you do and where the time goes. We will tell you honestly whether we can help.", page="Blog: " + post['title'], base="../../")}"""
    ld = f"""  <script type="application/ld+json">
  {{ "@context": "https://schema.org", "@type": "BlogPosting", "headline": "{post['title']}", "datePublished": "{post['date']}",
    "author": {{ "@type": "Person", "name": "{AUTHOR}", "url": "{LINKEDIN}" }},
    "publisher": {{ "@type": "Organization", "name": "AIDA Consulting Solutions" }},
    "mainEntityOfPage": "{SITE}/blog/{post['slug']}/" }}
  </script>
"""
    return layout(f"blog/{post['slug']}/", f"{post['title']} | AIDA Consulting", post["description"], body, "../../", ld)


# ---------------------------------------------------------------- home page

# (name, logo file in assets/logos or None for plain text, title shown on hover)
EXPERIENCE = [
    ("Stripe", "stripe.svg", "Stripe"),
    ("Shopify", "shopify.svg", "Shopify"),
    ("Fullscript", "fullscript.svg", "Fullscript"),
    ("IRCC", None, "Immigration, Refugees and Citizenship Canada"),
    ("EDC", "edc.svg", "Export Development Canada"),
]

# The end-to-end path from raw data to AI in production, in two groups of three
# steps: (icon, title, what it is, where we pitch in, badge or None).
FLOW = [
    ("Data foundations", "The part most AI projects skip.",
     [("data-engineering/", "Data engineering"), ("ai-ready-data/", "AI-ready data")],
     [("db", "Sources", "Apps, databases, documents and events, scattered across the business.",
       "We audit what you have and what is actually usable.", "We start here"),
      ("pipes", "Pipelines", "Data collected, cleaned and moved to where it is needed.",
       "We build pipelines that run on time and recover when they fail.", None),
      ("shield", "Trusted data", "Modelled, tested and monitored, with one answer per question.",
       "We add the models, quality rules and ownership that make it dependable.", None)]),
    ("AI in production", "The part everyone wants to get to.",
     [("ai-agents/", "AI agents &amp; assistants")],
     [("ai", "AI layer", "Retrieval, models and agents grounded in your own data.",
       "We design and build the assistant or agent for your use case.", "Most projects start here"),
      ("check", "Evaluation", "Proof that the answers are accurate, before real users see them.",
       "We test with human reviewers and LLM judges, and add guardrails.", None),
      ("screen", "In use", "Running in the business, monitored, and owned by your team.",
       "We ship it, watch it in production and train your people to run it.", None)]),
]

# Everyday jobs AI can take over. The last field is a blog post slug, or None
# until that post is written; when set, the tile links to the post.
EXAMPLES = [
    ("chat", "Knowledge", "Answers from your own documents",
     "Staff ask a question and get the answer from your policies, manuals and past work, with the source attached.",
     ["Answers with the source attached", "Works on your policies, manuals and files", "Access limited to the right people"], "chatbot-that-knows-your-business"),
    ("chart", "Reporting", "Reports that build themselves",
     "The weekly numbers arrive on Monday morning, without anyone copying and pasting between spreadsheets.",
     ["Numbers pulled from your systems automatically", "One agreed version of each figure", "Delivered on a schedule"], "weekly-report-that-builds-itself"),
    ("doc", "Paperwork", "Paperwork read for you",
     "Invoices, forms and long documents are summarized and sorted, with a person checking what matters.",
     ["Invoices, forms and long documents summarized", "Key details pulled into your systems", "A person reviews what matters"], "let-ai-read-the-paperwork"),
    ("check", "Clean data", "One clean customer list",
     "Duplicates and typos across your systems are found and fixed, so everyone works from the same records.",
     ["Duplicates found and merged", "Names and addresses standardized", "Checks that keep it clean"], "three-versions-of-every-customer"),
]

BIO = [
    "I have spent more than 10 years building data and AI systems: at Stripe, for nearly six years at Shopify, where I went from data engineer to staff data scientist and staff data developer, and on production AI at Fullscript. In the federal public sector I have led data quality and architecture work at IRCC and built master data pipelines at EDC.",
    "I do the work myself, explain it in plain language, and leave your team able to run it.",
]
HOME_LEDE = "Work directly with Atam Singh to choose an AI project, build a useful tool, or fix the data behind it."

# The three services on the home page: (illustration, page, title, one line, link text).
PILLARS = [
    ("plan", "ai-consulting/", "Find where AI can help",
     "Choose one worthwhile project and know what to do first.", "Explore AI planning"),
    ("assist", "ai-agents/", "Automate everyday work",
     "Help staff handle routine paperwork and find answers faster.", "Explore AI assistants"),
    ("data", "data-engineering/", "Get your data in order",
     "Bring scattered records together for reporting you can trust.", "Explore data services"),
]

# Small decorative illustrations, shared by the home cards and the service pages.
ART = {
    "plan": '<strong>Opportunity shortlist</strong><span class="mini-rank">Weekly reporting</span><span class="mini-rank">Document review</span>',
    "assist": '<strong>Team assistant</strong><span>Where is our travel policy?</span><span class="mini-answer">Employee handbook</span>',
    "data": '<strong>Weekly report</strong><span class="mini-bars">'
            + "".join(f'<i style="height:{h}%"></i>' for h in (28, 44, 36, 58, 50, 78, 66, 100)) + "</span>",
}


def art(kind):
    return f'<div class="art art-{kind}" aria-hidden="true"><div class="mini">{ART[kind]}</div></div>'


def steps(items):
    return "\n".join(f"          <li>\n            <h3>{t}</h3>\n            <p>{p}</p>\n          </li>" for t, p in items)


def experience(base=""):
    items = []
    for name, logo, title in EXPERIENCE:
        if logo:
            cls = logo.split(".")[0]
            items.append(f'<li><img class="exp-logo exp-{cls}" src="{base}assets/logos/{logo}" alt="{title}" title="{title}"></li>')
        else:
            items.append(f'<li class="exp-text" title="{title}">{name}</li>')
    return f"""      <div class="wrap exp">
        <p>Where our founder, Atam, has worked</p>
        <ul>
          {(chr(10) + "          ").join(items)}
        </ul>
      </div>"""


def avatar(base=""):
    """Uses assets/atam.jpg as the headshot if that file exists, else initials."""
    if (ROOT / "assets/atam.jpg").exists():
        return f'<img class="avatar" src="{base}assets/atam.jpg" alt="Atam Singh" width="72" height="72">'
    return '<div class="avatar" aria-hidden="true">AS</div>'


def flow(base="", current=""):
    n = 0
    groups = []
    for title, sub_, links, steps_ in FLOW:
        items = []
        for ic, name, what, pitch, badge in steps_:
            n += 1
            badge_html = ""
            if badge:
                cls = "flow-badge" + (" flow-badge-us" if badge.startswith("We") else "")
                badge_html = f'\n                <span class="{cls}">{badge}</span>'
            items.append(f"""              <li class="flow-step">{badge_html}
                <div class="flow-head"><span class="flow-num">{n}</span>{icon(ic)}</div>
                <h4>{name}</h4>
                <p>{what}</p>
                <p class="pitch"><span>Where we pitch in</span>{pitch}</p>
              </li>""")
        link_html = " ".join(f'<a class="link-arrow" href="{base}{h}">{l}</a>' for h, l in links if h != current)
        groups.append(f"""          <div class="flow-group">
            <div class="flow-group-head">
              <div><h3>{title}</h3><p>{sub_}</p></div>
              <div class="flow-links">{link_html}</div>
            </div>
            <ol class="flow-steps" start="{n - 2}">
{chr(10).join(items)}
            </ol>
          </div>""")
    return f"""    <section class="section" id="flow">
      <div class="wrap">
        <p class="eyebrow">The whole picture</p>
        <h2>From raw data to AI in production, and where we pitch in.</h2>
        <p class="section-intro">AI is the visible part. Most of the work, and most of the risk, sits in the steps before it. We cover the whole path, so nothing falls between two firms.</p>

        <div class="flow">
          <a class="flow-strategy" href="{base}ai-consulting/">
            <span class="card-label">Before you build anything</span>
            <strong>Which AI use cases are actually worth it?</strong>
            <span class="flow-strategy-link">We find and rank them with you: AI consulting</span>
          </a>
{chr(10).join(groups)}
          <p class="flow-loop"><span aria-hidden="true">↺</span> What you learn in production feeds back into better data and better AI.</p>
        </div>

        <div class="flow-note">
          <p><strong>Why we start at step 1.</strong> Gartner predicts that 60% of AI projects not supported by AI-ready data will be abandoned.</p>
          <a href="{SRC_GARTNER}" target="_blank" rel="noopener">Source: Gartner, 2025</a>
        </div>
      </div>
    </section>"""


def example_link(slug, base=""):
    if not slug or not (ROOT / "posts" / f"{slug}.html").exists():
        return ""
    return f'\n            <a class="link-arrow card-link" href="{base}blog/{slug}/">Read how it works</a>'


def home():
    pillars = "\n".join(f"""          <a class="pillar" href="{href}">
            {art(kind)}
            <div class="pillar-body">
              <h3>{title}</h3>
              <p>{text}</p>
              <span class="pillar-more">{more}</span>
            </div>
          </a>""" for kind, href, title, text, more in PILLARS)

    body = f"""    <section class="hero hero-home" id="top">
      <div class="wrap">
        <p class="eyebrow">AI &amp; data consulting · Ottawa</p>
        <div class="hero-home-grid">
          <h1>You run the business.<br><em>We handle the AI.</em></h1>
          <div class="hero-side">
            <p class="lede">{HOME_LEDE}</p>
            <div class="actions">
              {primary_cta("Tell us about your challenge")}
            </div>
          </div>
        </div>

        <h2 class="eyebrow pillars-head" id="services">How we can help</h2>
        <div class="pillars">
{pillars}
        </div>
      </div>
{experience()}
    </section>

    <section class="section section-alt" id="about">
      <div class="wrap about">
        <div>
          <p class="eyebrow">Who you’ll work with</p>
          <h2>I’m Atam. When you hire AIDA, you work with me.</h2>
        </div>
        <article class="person">
          {avatar()}
          <div>
            <h3>Atam Singh</h3>
            <p class="role">Principal Engineer and Founder</p>
            <p>{BIO[0]}</p>
            <p>{BIO[1]}</p>
            <a class="link-arrow" href="{LINKEDIN}" target="_blank" rel="noopener">Connect on LinkedIn</a>
          </div>
        </article>
      </div>
    </section>

{home_blog()}{contact()}"""
    return layout("", "AI & Data Consulting in Ottawa, Canada | AIDA Consulting Solutions",
                  "You run the business, we handle the AI. Senior AI and data consulting, based in Ottawa: we find where AI pays off, build it properly, and fix the data it depends on.",
                  body, "")


# ---------------------------------------------------------------- privacy page

def privacy_page():
    ads = """
        <h2>Advertising measurement</h2>
        <p>Every page of this site loads a Google tag. It lets Google Ads measure whether someone who saw one of our ads went on to send the contact form or click the booking link, so we can tell which ads are useful. To do this, Google receives your IP address and details of the page you are on, and may set cookies in your browser. Google handles that information under its own privacy policy. We see totals only, and do not use this to identify you.</p>""" if GOOGLE_TAG_ID else ""
    cookies = ("This site sets no cookies of its own and runs no analytics. The one tracking tool it uses is the Google advertising tag described below."
               if GOOGLE_TAG_ID else "This site sets no cookies of its own and runs no analytics or advertising trackers.")
    ads_company = ("""
          <li><strong>Google Ads</strong> measures the results of our advertising, as described under "Advertising measurement" below.</li>"""
                   if GOOGLE_TAG_ID else "")
    body = f"""    <article class="post">
      <header class="post-header">
        <div class="wrap post-wrap">
          <p class="eyebrow">Privacy</p>
          <h1>How we handle your information</h1>
          <p class="post-meta">Last updated {PRIVACY_UPDATED}</p>
        </div>
      </header>
      <div class="wrap post-wrap post-body privacy">
        <p class="lead">This page explains, in plain language, what personal information this website collects, why, and who handles it.</p>

        <h2>Who we are</h2>
        <p>AIDA Consulting Solutions is an AI and data consultancy based in Ottawa, Ontario. Atam Singh, the founder, is responsible for how personal information is handled.</p>

        <h2>What we collect, and why</h2>
        <ul>
          <li><strong>When you send the contact form:</strong> your name, your email address, the topic you choose and your message, plus your organization and phone number if you add them. We use these only to reply to you and to discuss possible work with you.</li>
          <li><strong>When you book a call:</strong> the booking is made through Calendly, which asks for your name, your email address and anything you choose to add.</li>
          <li><strong>When you contact us another way,</strong> such as on LinkedIn: whatever you choose to send.</li>
        </ul>
        <p>We do not sell personal information, and we do not add you to a mailing list.</p>

        <h2>Other companies that handle it for us</h2>
        <p>We rely on a small number of services to run this site and answer you. Each handles information under its own privacy policy.</p>
        <ul>
          <li><strong>Web3Forms</strong> delivers contact form messages to us by email.</li>
          <li><strong>Google</strong> provides our email, and a backup copy of each contact form message is kept in Google Forms.</li>
          <li><strong>Calendly</strong> handles call bookings.</li>
          <li><strong>GitHub</strong> hosts this website. Like any web host, it receives your IP address and basic browser details when you load a page.</li>
          <li><strong>Google Fonts</strong> supplies the typefaces, so your browser requests them from Google when a page loads.</li>{ads_company}
        </ul>
        <p>Some of these companies store or process information outside Canada, including in the United States.</p>

        <h2>Cookies and tracking</h2>
        <p>{cookies}</p>{ads}

        <h2>How long we keep it</h2>
        <p>We keep enquiries for as long as we are in contact with you, and afterwards as part of our business records. You can ask us to delete yours at any time.</p>

        <h2>Your choices</h2>
        <p>You can ask to see the personal information we hold about you, to have it corrected, or to have it deleted. Send the request through the <a href="../#contact">contact form</a> or to Atam on <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>, and we will respond.</p>
        <p>If you are not satisfied with how we handle a request, you can contact the Office of the Privacy Commissioner of Canada.</p>

        <h2>Changes to this page</h2>
        <p>If we change how we handle personal information, we will update this page and the date at the top.</p>
      </div>
    </article>
"""
    return layout("privacy/", "Privacy | AIDA Consulting Solutions",
                  "What personal information the AIDA Consulting website collects, why, and who handles it.",
                  body, "../")


# ---------------------------------------------------------------- landing pages

def bridge(b):
    """Optional call-out linking one service to another."""
    if not b:
        return ""
    source = f' <a class="src" href="{b["src"][1]}" target="_blank" rel="noopener">{b["src"][0]}</a>' if b.get("src") else ""
    return f"""    <section class="bridge">
      <div class="wrap bridge-inner">
        <div>
          <p class="eyebrow">{b["eyebrow"]}</p>
          <h2>{b["heading"]}</h2>
        </div>
        <div>
          <p>{b["text"]}{source}</p>
          <a class="link-arrow" href="../{b["href"]}">{b["link"]}</a>
        </div>
      </div>
    </section>
"""


def example_block(e):
    """A worked example on a service page. Illustrative, not a client story."""
    if not e:
        return ""
    rows = "\n".join(f"            <li><span>{label}</span><p>{text}</p></li>" for label, text in e["rows"])
    links = "\n            ".join(f'<a class="link-arrow" href="../blog/{slug}/">{label}</a>'
                                 for slug, label in e["links"] if (ROOT / "posts" / f"{slug}.html").exists())
    return f"""    <section class="section section-alt" id="example">
      <div class="wrap example-block">
        {art(e["art"])}
        <div>
          <p class="eyebrow">An example</p>
          <h2>{e["heading"]}</h2>
          <p class="section-intro">{e["text"]}</p>
          <ol class="ba">
{rows}
          </ol>
          <p class="example-links">
            {links}
          </p>
        </div>
      </div>
    </section>

"""


def landing(p):
    pains = "\n".join(f"          <li>“{x}”</li>" for x in p["pains"])
    offers = "\n".join(f"""          <article class="card">
            <div class="card-head">{icon(ic)}<span class="card-label">{label}</span></div>
            <h3>{title}</h3>
            <p>{text}</p>
            <p class="gets-label">What you get</p>
            <ul>
{ul(gets)}
            </ul>{example_link(o[5], "../") if len(o) > 5 else ""}
          </article>""" for o in p["offers"] for ic, label, title, text, gets in [o[:5]])
    faq = "\n".join(f"""          <details>
            <summary>{q}</summary>
            <p>{a}</p>
          </details>""" for q, a in p["faq"])
    points = "\n".join(f"            <li>{x}</li>" for x in p["points"])
    fact = p.get("fact")
    fact_html = f"""
        <aside class="fact">
          <p class="market-num">{fact[0]}</p>
          <p>{fact[1]}</p>
          <a href="{fact[3]}"{'' if fact[3].startswith('#') else ' target="_blank" rel="noopener"'}>{fact[2]}</a>
        </aside>""" if fact else ""

    body = f"""    <section class="hero hero-landing" id="top">
      <div class="wrap hero-grid">
        <div>
          <p class="eyebrow">{p["eyebrow"]}</p>
          <h1>{p["h1"]}</h1>
          <p class="lede">{p["lede"]}</p>
          <div class="actions">
            {primary_cta(p.get("cta", "Tell us about your challenge"))}
            <a class="link-arrow" href="#offer">See what you get</a>
          </div>
        </div>
        <ul class="points">
{points}
        </ul>
      </div>
{experience("../")}
    </section>

    <section class="section section-alt" id="problem">
      <div class="wrap split">
        <div>
          <p class="eyebrow">Sound familiar?</p>
          <h2>{p["pain_heading"]}</h2>{fact_html}
        </div>
        <ul class="pains">
{pains}
        </ul>
      </div>
    </section>

    <section class="section" id="offer">
      <div class="wrap">
        <p class="eyebrow">What we do</p>
        <h2>{p["offer_heading"]}</h2>
        <div class="cards cards-{len(p["offers"])}">
{offers}
        </div>
      </div>
    </section>

{example_block(p.get("example"))}{flow("../", p["path"]) + chr(10) + chr(10) if p.get("flow") else ""}    <section class="section{"" if p.get("example") and not p.get("flow") else " section-alt"}" id="how">
      <div class="wrap">
        <p class="eyebrow">How it works</p>
        <h2>{p["steps_heading"]}</h2>
        <ol class="steps">
{steps(p["steps"])}
        </ol>
      </div>
    </section>

{bridge(p.get("bridge"))}
{results([R[k] for k in p["results"]], p["results_heading"],
         "Results our founder, Atam Singh, has led or delivered.")}

    <section class="section" id="faq">
      <div class="wrap split">
        <div>
          <p class="eyebrow">Questions</p>
          <h2>What people ask us first.</h2>
          <p class="section-intro">Led by <a href="../#about">Atam Singh</a>, a principal engineer with 10+ years in data and AI and experience at Stripe, Shopify and Fullscript. You work with him directly.</p>
        </div>
        <div class="faq">
{faq}
        </div>
      </div>
    </section>

{contact(p["contact_heading"], p["contact_text"], p["topic"], p["eyebrow"].replace("&amp;", "&"), base="../")}"""
    return layout(p["path"], p["title"], p["description"], body, "../")


PAGES = [
    {
        "path": "small-business/",
        "topic": "AI strategy: where to start",
        "title": "AI for Small & Medium Businesses in Canada | AIDA Consulting",
        "description": "You run the business, we handle the AI. Practical AI for small and medium-sized Canadian businesses: fixed scope, fixed fee, and no AI team required.",
        "eyebrow": "AI for small and medium businesses",
        "h1": "You run the business. <em>We handle the AI.</em>",
        "lede": "You don’t need an AI team, a data team or a big budget to get real value from AI. You need someone senior who has done it before, who will tell you plainly what is worth doing, and who will build it for you.",
        "cta": "Start a conversation",
        "points": ["No AI or data team needed", "Plain language, no jargon", "Fixed scope and fee, quoted up front", "You work with Atam directly"],
        "pain_heading": "You know AI matters. You don’t have time to become an expert.",
        "fact": ("1 in 4", "Canadian businesses plan to use AI in the next 12 months, up from 1 in 7 a year earlier.", "Statistics Canada, Q3 2026", SRC_STATCAN),
        "pains": [
            "Everyone says we should be using AI. Nobody can tell me what for.",
            "We tried a chatbot tool and it knew nothing about our business.",
            "My team spends hours every week copying numbers between spreadsheets.",
            "I can’t hire an AI specialist for one project.",
        ],
        "offer_heading": "Four jobs AI can take off your plate.",
        "offers": EXAMPLES,
        "steps_heading": "Start small. Prove it. Then grow.",
        "steps": [
            ("Talk", "A 30-minute conversation about your business and where the time goes. No preparation needed."),
            ("Assess", "A short assessment with a fixed scope and a fixed fee, quoted before we start. You get a ranked list of what is worth doing."),
            ("Build", "We build the first one, show you it works, and train your team to use it."),
        ],
        "bridge": {
            "eyebrow": "How it is priced",
            "heading": "Fixed scope. Fixed fee. Quoted before we start.",
            "text": "Every engagement begins with a written scope and a fixed fee, so you know what you are getting and what it costs before you commit. If the honest answer is that AI is not worth it for you yet, we will tell you.",
            "href": "ai-consulting/", "link": "See how the assessment works",
        },
        "results": ["chatbot", "ai", "saved"],
        "results_heading": "Built by someone who has done it at scale.",
        "faq": [
            ("We are a small company. Is this really for us?", "Yes. The most useful first projects are small: one repetitive job that eats hours every week. If we can’t see a clear return, we will say so."),
            ("Do we need to have our data organized first?", "No. Most businesses don’t. Finding out what you have and what shape it is in is part of the assessment."),
            ("How much does it cost?", "It depends on the scope, which is why we agree a written scope and a fixed fee before any work starts, so there are no surprises."),
            ("Will our information stay private?", "We design around your privacy obligations from the start, and we explain plainly where your data goes and who can see it before anything is built."),
            ("Who does the work?", "Atam does. He has built data and AI systems at Stripe, Shopify and Fullscript, and you deal with him directly from the first call."),
        ],
        "contact_heading": "Not sure where AI fits in your business?",
        "contact_text": "Tell us what you do and where the time goes. We will tell you honestly whether AI can help.",
    },
    {
        "path": "ai-consulting/",
        "topic": "AI strategy: where to start",
        "title": "AI Consulting in Ottawa & Across Canada | AIDA Consulting",
        "description": "AI consulting for Canadian organizations. Find the AI use cases that will pay off, prove them with a pilot, and take them to production, with your data ready to support them.",
        "eyebrow": "AI consulting · Ottawa &amp; across Canada",
        "h1": "AI consulting for organizations that want <em>results, not experiments.</em>",
        "lede": "Not sure where AI fits, or stuck after a promising demo? We help you find the use cases that will pay off, build them properly, and make sure your data can support them.",
        "cta": "Book an AI conversation",
        "points": ["Senior consultant, hands-on from day one", "Vendor-neutral advice on tools and models", "Privacy and data residency designed in", "Plain-language findings, not jargon"],
        "pain_heading": "Everyone is talking about AI. Few know what to do on Monday.",
        "fact": ("1 in 4", "Canadian businesses plan to use AI in the next 12 months, up from 1 in 7 a year earlier. Among those with no plans, 79% say they don’t see how it is relevant to them.", "Statistics Canada, Q3 2026", SRC_STATCAN),
        "pains": [
            "Leadership wants an AI plan, and nobody knows where to start.",
            "We bought the licences, but nothing has changed in how we work.",
            "Our pilot works in a demo and nowhere else.",
            "We’re worried about privacy, accuracy, and where our data goes.",
        ],
        "offer_heading": "From “where do we start?” to AI running in your business.",
        "offers": [
            ("compass", "Step 1", "AI opportunity assessment", "We review how your organization works and identify where AI will genuinely save time or grow revenue.",
             ["Use cases ranked by value and feasibility", "A data-readiness check for each", "Risks, costs and a phased roadmap", "Fixed scope and fee, quoted before we start"]),
            ("ai", "Step 2", "Pilot to production", "We build your highest-value use case end to end, with the testing needed to trust it with real users.",
             ["A working, tested AI solution", "Measured accuracy and quality", "Your team trained to run it"]),
            ("people", "Ongoing", "AI advisor", "A senior AI and data lead alongside your team, part-time, for as long as you need direction.",
             ["Tool and vendor decisions", "Design and architecture reviews", "Mentoring for your staff"]),
        ],
        "example": {
            "art": "plan",
            "heading": "A ranked shortlist, not a strategy deck.",
            "text": "A typical assessment, for a firm that suspects AI could help but cannot say where.",
            "rows": [
                ("Before", "A dozen ideas from staff and vendors, and no way to compare them."),
                ("What we do", "Sit with the people doing the work, measure where the hours go, and check what information each idea depends on."),
                ("After", "One page with the projects worth doing, in order: which is ready now, which needs a clean-up first, and which to leave alone."),
            ],
            "links": [("is-your-business-ready-for-ai", "Check whether you are ready"),
                      ("why-ai-projects-fail", "Why most AI projects fail")],
        },
        "steps_heading": "Find it. Prove it. Scale it.",
        "steps": [
            ("Find", "We talk to the people doing the work, look at your data, and shortlist the use cases worth pursuing."),
            ("Prove", "We build one use case properly and measure whether it delivers, before you commit to more."),
            ("Scale", "We harden what works, hand it over to your team, and move to the next use case."),
        ],
        "bridge": {
            "eyebrow": "One firm, both halves",
            "heading": "Most AI projects turn into data projects.",
            "text": "Gartner predicts that 60% of AI projects not supported by AI-ready data will be abandoned. When your AI work runs into a pipeline or data quality problem, we fix that too, so you don’t need a second firm.",
            "src": ("Gartner, 2025", SRC_GARTNER),
            "href": "data-engineering/", "link": "See our data engineering work",
        },
        "results": ["ai", "chatbot", "pb"],
        "results_heading": "AI delivered where accuracy matters.",
        "faq": [
            ("We’re a small team. Is AI consulting worth it for us?", "Often the best first project is a small one: a single repetitive process that eats hours every week. The assessment tells you whether there is a real return. If the honest answer is “not yet”, we will say so."),
            ("Does our data need to be in good shape first?", "No. Finding out what state your data is in is part of the assessment. If it needs work before AI will succeed, we will tell you exactly what, and we can do that work too."),
            ("Which AI tools and models do you use?", "We are vendor-neutral. We have built with OpenAI models, open-source models from Hugging Face, and frameworks such as LangGraph, LangChain and Pydantic AI, and we recommend what fits your needs and budget."),
            ("How do you handle privacy and sensitive data?", "Privacy and data-residency requirements are designed in from the start. Atam has delivered data systems under Canada–US data residency restrictions and large-scale privacy compliance programmes."),
        ],
        "contact_heading": "Wondering where AI fits in your organization?",
        "contact_text": "Tell us what you do and where the time goes. We will tell you honestly whether AI can help.",
    },
    {
        "path": "ai-agents/",
        "topic": "AI agents and assistants",
        "title": "Custom AI Agents, Assistants & RAG Development | AIDA Consulting",
        "description": "Custom AI agents, assistants and RAG systems grounded in your own data, built with the evaluation and guardrails needed for production. Based in Ottawa, serving Canada.",
        "eyebrow": "AI agents, assistants &amp; RAG",
        "h1": "AI assistants and agents that are <em>ready for real users.</em>",
        "lede": "Anyone can build a demo in an afternoon. We build AI assistants, retrieval (RAG) systems and agent workflows grounded in your own data, with the testing and guardrails needed to put them in front of staff and customers.",
        "cta": "Talk about your AI project",
        "points": ["Grounded in your documents and data", "Accuracy measured, not assumed", "Human review where it matters", "Built to be maintained by your team"],
        "pain_heading": "The demo was the easy part.",
        "pains": [
            "It answers confidently, and sometimes wrongly.",
            "It works on ten test questions and fails on the eleventh.",
            "We can’t tell whether a change made it better or worse.",
            "Legal and compliance won’t sign off on it.",
        ],
        "offer_heading": "What we build.",
        "offers": [
            ("chat", "Assistants", "Knowledge assistants", "Chat over your own documents, policies and data, with answers that cite where they came from.",
             ["Retrieval (RAG) tuned to your content", "Source citations on answers", "Access rules respected"]),
            ("ai", "Agents", "Agent workflows", "Multi-step processes automated by AI agents, with a person approving the steps that matter.",
             ["Agents connected to your systems", "Human-in-the-loop approvals", "Clear logs of every action"]),
            ("check", "Quality", "Evaluation &amp; guardrails", "The part most demos skip: proving it is accurate, and keeping it that way after launch.",
             ["Test sets built from real questions", "Human review plus LLM judges", "Monitoring in production"]),
            ("pipes", "Rescue", "Pilot rescue", "Already have a prototype that isn’t good enough to ship? We find out why and fix it.",
             ["A diagnosis of what is failing", "Fixes to retrieval, prompts and data", "A path to production"]),
        ],
        "example": {
            "art": "assist",
            "heading": "“Where is our travel policy?” Answered in seconds, with the source.",
            "text": "A typical first assistant, for a team that loses time searching shared drives and asking whoever has been there longest.",
            "rows": [
                ("Before", "Routine questions interrupt your most experienced people, and the answer depends on who was asked."),
                ("What we build", "An assistant that reads your handbook, policies and past work, answers in plain language, and links to the page it used. People only see what they are allowed to see."),
                ("After", "Staff get the same answer every time and can check it against the source. Your experienced people get their time back."),
            ],
            "links": [("chatbot-that-knows-your-business", "Read how it works"),
                      ("let-ai-read-the-paperwork", "See AI reading the paperwork")],
        },
        "steps_heading": "Ground it. Test it. Ship it.",
        "steps": [
            ("Ground", "We connect the AI to the right data and documents, so it answers from your facts, not its imagination."),
            ("Test", "We build an evaluation set and measure quality with human reviewers and automated judges, before and after every change."),
            ("Ship", "We deploy with monitoring and guardrails, document everything, and train your team to run it."),
        ],
        "results": ["ai", "chatbot", "team"],
        "results_heading": "AI we have put into production.",
        "faq": [
            ("How do you stop it making things up?", "Three ways: grounding answers in your own data through retrieval, measuring accuracy against a test set built from real questions, and keeping a person in the loop where a wrong answer would be costly."),
            ("Which models and frameworks do you use?", "Whatever fits. We have built with OpenAI models, open-source models from Hugging Face, and frameworks including LangGraph, LangChain and Pydantic AI. We will recommend based on your accuracy, cost and privacy needs."),
            ("Can it work with our existing systems?", "Usually, yes. Assistants and agents are most useful when connected to the databases, documents and APIs you already have. Working out those connections is part of the first conversation."),
            ("We already have a prototype. Can you take it over?", "Yes. We start by measuring how it performs today, then fix what is holding it back, which is often the data and retrieval and not the model."),
        ],
        "contact_heading": "Have an AI idea, or a demo that needs to grow up?",
        "contact_text": "Tell us what you want it to do. We will tell you what it takes to make it reliable.",
    },
    {
        "path": "data-engineering/",
        "topic": "Data engineering and pipelines",
        "title": "Data Engineering Consulting | Pipelines, dbt, Airflow, BigQuery | AIDA Consulting",
        "description": "Senior data engineering consulting in Ottawa, serving Canada. Pipeline build and rescue, warehouse modelling in dbt, cloud migration and cost reduction, testing and CI/CD.",
        "eyebrow": "Data engineering consulting",
        "h1": "Data pipelines that <em>just work.</em>",
        "lede": "Slow jobs, broken dashboards, a cloud bill nobody can explain. We are senior data engineers who fix the unglamorous foundations: pipelines, warehouse models, testing and cost. It is the work everything else depends on, AI included.",
        "cta": "Talk to a data engineer",
        "points": ["dbt, Airflow, PySpark, Trino", "BigQuery, PostgreSQL, GCP, AWS", "Or the stack you already run", "Testing, CI/CD and observability"],
        "pain_heading": "The boring work is where the value is.",
        "fact": ("3× faster", "A business-critical pipeline processing 80 million rows an hour, re-engineered by Atam, our founder, to run in a third of the time.", "More results below", "#results"),
        "pains": [
            "The nightly job takes six hours and fails twice a week.",
            "Nobody dares touch the pipeline the last person built.",
            "Our cloud bill doubled and we can’t say why.",
            "Every release is a manual, nervous afternoon.",
        ],
        "offer_heading": "What we fix and build.",
        "offers": [
            ("pipes", "Pipelines", "Pipeline build &amp; rescue", "New pipelines built properly, or fragile ones rebuilt so they finish on time, every time.",
             ["Batch and real-time ingestion", "Orchestration with Airflow", "Point-in-time and snapshot reporting"]),
            ("screen", "Modelling", "Warehouse &amp; data modelling", "A warehouse people can understand, with one agreed definition for each number that matters.",
             ["Fact and dimension models in dbt", "Documented, tested transformations", "Metrics defined once and reused"]),
            ("cloud", "Cloud", "Migration &amp; cost", "Move from on-prem to the cloud, or get more from the cloud you already pay for.",
             ["Migration planning and delivery", "Automated cost and usage auditing", "Performance tuning of heavy jobs"]),
            ("check", "Reliability", "Testing, CI/CD &amp; monitoring", "Changes that ship safely, and problems that are caught before your users see them.",
             ["Automated tests on every change", "Release pipelines for data", "Data quality rules and alerts"]),
        ],
        "example": {
            "art": "data",
            "heading": "The Monday report that builds itself.",
            "text": "A typical first data project, for a team that rebuilds the same report by hand every week.",
            "rows": [
                ("Before", "Someone spends hours copying numbers out of three systems into a spreadsheet, and two reports still disagree."),
                ("What we build", "A pipeline that collects the numbers overnight, applies one agreed definition to each figure, and checks them before anyone sees them."),
                ("After", "The report arrives on Monday morning without anyone touching it, and every dashboard shows the same figures."),
            ],
            "links": [("weekly-report-that-builds-itself", "Read how it works"),
                      ("three-versions-of-every-customer", "See how one clean customer list is built")],
        },
        "flow": True,
        "steps_heading": "Diagnose. Rebuild. Automate.",
        "steps": [
            ("Diagnose", "We trace your pipelines end to end and measure where the time, cost and failures actually come from."),
            ("Rebuild", "We fix the highest-impact pieces first, in small increments you can verify against the old results."),
            ("Automate", "We add the tests, deployment and monitoring that keep it working, and train your team to run them."),
        ],
        "results": ["fast", "saved", "rules", "pb", "users", "release"],
        "results_heading": "Data engineering, measured.",
        "faq": [
            ("Which tools do you work with?", "Most often dbt, Airflow, PySpark, Trino/Presto, BigQuery and PostgreSQL, on GCP or AWS, with Terraform and Kubernetes underneath. We work with the stack you have and only recommend changing it when there is a clear reason."),
            ("Can you fix what we have, or do you always rebuild?", "We start by measuring what you have. Often a few targeted fixes to the worst pipelines deliver most of the benefit. We recommend a rebuild only when patching would cost more."),
            ("We are not doing AI. Is this still for us?", "Yes. Reliable pipelines pay for themselves through time saved, lower cloud costs and numbers people trust. If AI comes later, your data will already be ready for it."),
            ("Do you work with our team or replace it?", "With it. We work alongside your engineers and analysts, and leave documentation, tests and training behind so the work stays maintained."),
        ],
        "contact_heading": "Have a pipeline that keeps you up at night?",
        "contact_text": "Tell us what is slow, broken or expensive. We will tell you what we would look at first.",
    },
    {
        "path": "ai-ready-data/",
        "topic": "Data engineering and pipelines",
        "title": "AI-Ready Data: Data Engineering & Data Quality Consulting | AIDA Consulting",
        "description": "Get your data ready for AI. Data engineering and data quality consulting: reliable pipelines, clean warehouse models and automated quality checks. Ottawa, serving Canada.",
        "eyebrow": "Data engineering &amp; data quality",
        "h1": "Get your data <em>ready for AI.</em>",
        "lede": "AI is only as good as the data behind it. We build the pipelines, models and quality checks that make your data reliable enough for AI, for analytics, and for audit.",
        "cta": "Talk about your data",
        "points": ["Pipelines that finish on time", "Numbers everyone agrees on", "Quality checked automatically", "Lower cloud bills"],
        "pain_heading": "AI projects rarely fail on the model. They fail on the data.",
        "fact": ("60%", "of AI projects not supported by AI-ready data are predicted to be abandoned through 2026. 63% of organizations don’t have, or aren’t sure they have, the right data practices for AI.", "Gartner, 2025", SRC_GARTNER),
        "pains": [
            "Our data is scattered across a dozen systems.",
            "Two dashboards, two different answers.",
            "Pipelines break, and nobody notices until a customer does.",
            "We can’t say where a number came from.",
        ],
        "offer_heading": "The foundations AI needs.",
        "offers": [
            ("compass", "Assess", "Data readiness assessment", "A clear picture of where your data stands and what must change before AI or analytics can depend on it.",
             ["A map of your data and its gaps", "Quality and risk findings", "A prioritized fix list"]),
            ("pipes", "Build", "Pipelines &amp; warehouse", "Batch and real-time pipelines and a warehouse model that people can understand and trust.",
             ["Reliable, tested pipelines", "A documented data model", "Automated deployment (CI/CD)"]),
            ("shield", "Protect", "Data quality framework", "Automated rules that catch bad data before it reaches a dashboard, a model or an auditor.",
             ["Monitoring rules on key datasets", "Unit, sample and UAT testing", "Lineage and ownership"]),
            ("cloud", "Optimize", "Cloud &amp; cost", "Move to the cloud, or get more from the cloud you are already paying for.",
             ["Migration planning and delivery", "Cost and usage auditing", "Faster, cheaper pipelines"]),
        ],
        "steps_heading": "Assess. Fix. Keep it fixed.",
        "steps": [
            ("Assess", "We trace your data from source to use, and show you where it breaks, slows down or can’t be trusted."),
            ("Fix", "We rebuild the pipelines and models that matter most first, in small increments you can verify."),
            ("Keep it fixed", "We leave automated tests and monitoring in place, and a team that knows how to use them."),
        ],
        "results": ["fast", "rules", "saved"],
        "results_heading": "Data foundations, measured.",
        "faq": [
            ("Do we need a data warehouse before we can use AI?", "Not always. Some AI use cases need only a well-organized set of documents. Others need clean, joined-up data. The assessment tells you which you are dealing with, so you don’t build more than you need."),
            ("Which tools do you work with?", "Commonly dbt, Airflow, PySpark, BigQuery, PostgreSQL and Trino, on GCP or AWS. We work with the stack you have and only recommend changing it when there is a clear reason."),
            ("Can you work alongside our existing data team?", "Yes. Most engagements are done with your team, not around it, and include documentation and training so the work stays maintained after we leave."),
        ],
        "contact_heading": "Not sure your data is ready for AI?",
        "contact_text": "Tell us what you are trying to do with it. We will tell you what stands in the way.",
    },
    {
        "path": "public-sector/",
        "topic": "Public-sector project",
        "title": "Data & AI Consulting for the Public Sector | AIDA Consulting, Ottawa",
        "description": "Ottawa-based data and AI consulting for the public sector, with experience at IRCC and EDC: data quality assessment, information architecture, responsible AI pilots and knowledge transfer.",
        "eyebrow": "Public sector · Ottawa",
        "h1": "Data and AI for government, <em>done with rigour.</em>",
        "lede": "Our founder, Atam Singh, has designed data quality programmes, enterprise data models and AI tools at Immigration, Refugees and Citizenship Canada (IRCC), and built master data pipelines at Export Development Canada (EDC). We understand the governance, privacy and documentation standards that public-sector work demands.",
        "cta": "Start a conversation",
        "points": ["Hands-on experience at IRCC and EDC", "Data quality, architecture and AI", "Documentation and knowledge transfer built in", "Based in Ottawa"],
        "pain_heading": "Responsible AI starts with data you can stand behind.",
        "fact": ("2025–2027", "The AI Strategy for the Federal Public Service sets out to accelerate responsible AI adoption across government. That depends on data that is governed, documented and trusted.", "Government of Canada", SRC_GC_AI),
        "pains": [
            "We need to assess data quality across dozens of datasets, consistently.",
            "We need an information architecture before anyone builds anything.",
            "We want to try generative AI, safely and defensibly.",
            "We need knowledge transfer, not dependency on a contractor.",
        ],
        "offer_heading": "How we support public-sector teams.",
        "offers": [
            ("shield", "Quality", "Data quality assessment", "A repeatable framework to create, validate and run quality rules across your datasets.",
             ["Automated monitoring rules", "Unit, sample and UAT testing", "Standardized onboarding of new datasets"]),
            ("compass", "Architecture", "Information &amp; data architecture", "Scope, requirements, entity models and technology choices, defined before the build begins.",
             ["Business and technical requirements", "Fact and dimension models", "A phased implementation plan"]),
            ("chat", "AI", "Responsible AI pilots", "Retrieval assistants and AI tools built with evaluation, human oversight and clear documentation.",
             ["Assistants grounded in your own data", "Measured accuracy and limits", "Documentation for review and approval"]),
            ("people", "Capacity", "Knowledge transfer", "Your team trained to maintain, test and extend everything we deliver.",
             ["Architecture documentation", "Demos and hands-on training", "Mentoring for developers"]),
        ],
        "steps_heading": "Define. Deliver. Transfer.",
        "steps": [
            ("Define", "We gather requirements, agree on scope with leadership, and recommend the approach and technology with the reasoning written down."),
            ("Deliver", "We build in phases, with testing and documentation at each stage, inside your tools and standards."),
            ("Transfer", "We train your team and leave complete documentation, so the work continues without us."),
        ],
        "results": ["rules", "models", "trained"],
        "results_heading": "Delivered in the federal public sector.",
        "faq": [
            ("Can you work within our existing tools and standards?", "Yes. Atam has delivered public-sector work using departmental platforms including SAS Viya, as well as dbt and PostgreSQL, and has advised senior leadership on technology selection."),
            ("Will our team be able to maintain what you build?", "That is the aim of every engagement. We document the architecture, run demos, and train your developers to maintain, test and extend the work."),
            ("Do you only work with the federal government?", "No. We also work with private-sector organizations, and bring experience from large-scale e-commerce and health technology to public-sector problems."),
        ],
        "contact_heading": "Have a data or AI initiative to plan?",
        "contact_text": "Tell us what your team is trying to achieve. We will tell you how we can help.",
    },
]


# ------------------------------------------------- plain-text pages for AI agents
# Every page also gets an index.md beside its index.html: the same content as
# Markdown, generated from the same data. /llms.txt lists them all.

def plain(text):
    """Inline HTML to plain text."""
    return " ".join(html_lib.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", text))).split())


def html_to_md(src, page_url):
    """Converts the simple HTML used in posts and the privacy page to Markdown."""
    s = re.sub(r'<p class="eyebrow">.*?</p>', "", src, flags=re.S)
    s = re.sub(r"</?mark[^>]*>", "", s)
    s = re.sub(r"<br\s*/?>", " ", s)
    s = re.sub(r'<a\s[^>]*?href="([^"]+)"[^>]*>(.*?)</a>',
               lambda m: f"[{m.group(2)}]({urljoin(page_url, m.group(1))})", s, flags=re.S)
    s = re.sub(r"</?strong>", "**", s)
    s = re.sub(r"</?em>", "*", s)

    def ordered(m):
        items = re.findall(r"<li[^>]*>(.*?)</li>", m.group(1), flags=re.S)
        return "\n".join(f"{i}. {' '.join(t.split())}" for i, t in enumerate(items, 1)) + "\n\n"
    s = re.sub(r"<ol[^>]*>(.*?)</ol>", ordered, s, flags=re.S)
    s = re.sub(r"<li[^>]*>(.*?)</li>", lambda m: "- " + " ".join(m.group(1).split()) + "\n", s, flags=re.S)
    s = re.sub(r"</ul>", "\n", s)
    for tag, mark in (("h1", "#"), ("h2", "##"), ("h3", "###")):
        s = re.sub(rf"<{tag}[^>]*>(.*?)</{tag}>", lambda m, k=mark: f"\n\n{k} {' '.join(m.group(1).split())}\n\n", s, flags=re.S)
    s = re.sub(r"<blockquote[^>]*>(.*?)</blockquote>",
               lambda m: "> " + " ".join(re.sub(r"<[^>]+>", "", m.group(1)).split()) + "\n\n", s, flags=re.S)
    s = re.sub(r"<p[^>]*>(.*?)</p>", lambda m: " ".join(m.group(1).split()) + "\n\n", s, flags=re.S)
    s = html_lib.unescape(re.sub(r"<[^>]+>", "", s))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(line.strip() for line in s.splitlines())).strip()


def md_page(path, body):
    return (body.strip() + f"""

## Get in touch

- Book a 30-minute call with Atam Singh: {BOOKING_URL}
- Send a message through the contact form: {SITE}/#contact
- LinkedIn: {LINKEDIN}

AIDA Consulting Solutions is an AI and data consultancy based in Ottawa, Ontario, Canada.

---

This is the plain-text version of {SITE}/{path}, generated from the same content for AI agents and other software. Every page on the site is listed at {SITE}/llms.txt
""")


def md_posts(posts):
    return "\n".join(f"- [{p['title']}]({SITE}/blog/{p['slug']}/index.md): {p['summary']}" for p in posts)


def home_md():
    services = "\n".join(f"- [{title}]({SITE}/{href}index.md): {text}" for kind, href, title, text, more in PILLARS)
    return md_page("", f"""# AIDA Consulting Solutions

> AI and data consulting, based in Ottawa, Canada. You run the business. We handle the AI. {HOME_LEDE}

## How we can help

{services}

More detail for particular readers: [small and medium businesses]({SITE}/small-business/index.md), [getting data ready for AI]({SITE}/ai-ready-data/index.md), [the public sector]({SITE}/public-sector/index.md).

## Who you work with

Atam Singh, Principal Engineer and Founder. In his words:

> {BIO[0]}
>
> {BIO[1]}

## From the blog

{md_posts([p for p in available_posts() if p["featured"]][:4])}

All posts: {SITE}/blog/index.md""")


def landing_md(p):
    out = [f"# {plain(p['h1'])}", f"> {plain(p['lede'])}",
           "\n".join(f"- {plain(x)}" for x in p["points"]),
           f"## The problem\n\n{plain(p['pain_heading'])}\n\n" + "\n".join(f"- “{plain(x)}”" for x in p["pains"])]
    fact = p.get("fact")
    if fact and not fact[3].startswith("#"):
        out.append(f"{fact[0]}: {plain(fact[1])} (Source: {fact[2]}, {fact[3]})")
    offers = []
    for o in p["offers"]:
        offers.append(f"### {plain(o[2])}\n\n{plain(o[3])}\n\n" + "\n".join(f"- {plain(g)}" for g in o[4]))
    out.append(f"## What we do: {plain(p['offer_heading'])}\n\n" + "\n\n".join(offers))
    e = p.get("example")
    if e:
        rows = "\n".join(f"- **{label}:** {plain(text)}" for label, text in e["rows"])
        links = "\n".join(f"- [{label}]({SITE}/blog/{slug}/index.md)" for slug, label in e["links"]
                          if (ROOT / "posts" / f"{slug}.html").exists())
        out.append(f"## An example: {plain(e['heading'])}\n\n{plain(e['text'])} This is an illustration of a typical project, not a client case study.\n\n{rows}\n\n{links}")
    out.append(f"## How it works: {plain(p['steps_heading'])}\n\n"
               + "\n".join(f"{i}. **{plain(t)}.** {plain(d)}" for i, (t, d) in enumerate(p["steps"], 1)))
    b = p.get("bridge")
    if b:
        source = f" (Source: {b['src'][0]}, {b['src'][1]})" if b.get("src") else ""
        out.append(f"## {plain(b['heading'])}\n\n{plain(b['text'])}{source}\n\nRelated page: {SITE}/{b['href']}index.md")
    out.append(f"## Results: {plain(p['results_heading'])}\n\nResults our founder, Atam Singh, has led or delivered.\n\n"
               + "\n".join(f"- **{plain(R[k][0])}:** {plain(R[k][1])}" for k in p["results"]))
    out.append("## Questions people ask first\n\n" + "\n\n".join(f"### {plain(q)}\n\n{plain(a)}" for q, a in p["faq"]))
    return md_page(p["path"], "\n\n".join(out))


def post_md(post):
    date, _ = post_meta(post)
    url = f"{SITE}/blog/{post['slug']}/"
    return md_page(f"blog/{post['slug']}/", f"""# {plain(post['title'])}

By {AUTHOR}, AIDA Consulting Solutions. Published {date}. Topic: {post['tag']}.

{visuals.finish_md(html_to_md(visuals.expand_md(post_body(post)), url))}""")


def blog_index_md():
    return md_page("blog/", f"""# AIDA Consulting blog

> Plain-language posts about putting AI to work in a business, and the data it depends on. Written by {AUTHOR}.

{md_posts(available_posts())}""")


def privacy_md():
    article = re.search(r'<article class="post">(.*?)</article>', privacy_page(), flags=re.S).group(1)
    return md_page("privacy/", html_to_md(article, f"{SITE}/privacy/"))


def llms_txt():
    pages = "\n".join(f"- [{plain(p['eyebrow'])}]({SITE}/{p['path']}index.md): {plain(p['description'])}" for p in PAGES)
    return f"""# AIDA Consulting Solutions

> AI and data consulting based in Ottawa, Canada, led by {AUTHOR}. The firm finds where AI will pay off for an organization, builds AI assistants and agents, and fixes the data they depend on.

Each link below is the plain-text (Markdown) version of a page on {SITE}. It carries the same content as the page people see. To contact the firm, book a 30-minute call at {BOOKING_URL} or use the form at {SITE}/#contact

## Overview

- [Home]({SITE}/index.md): What the firm does, who you work with, and recent posts.

## Services

{pages}

## Blog

{md_posts(available_posts())}

## Optional

- [Privacy]({SITE}/privacy/index.md): What personal information the website collects, why, and who handles it.
"""


def main():
    (ROOT / "index.html").write_text(home(), encoding="utf-8")
    (ROOT / "index.md").write_text(home_md(), encoding="utf-8")
    urls = [f"{SITE}/"]
    for p in PAGES:
        out = ROOT / p["path"]
        out.mkdir(exist_ok=True)
        (out / "index.html").write_text(landing(p), encoding="utf-8")
        (out / "index.md").write_text(landing_md(p), encoding="utf-8")
        urls.append(f"{SITE}/{p['path']}")
    (ROOT / "privacy").mkdir(exist_ok=True)
    (ROOT / "privacy/index.html").write_text(privacy_page(), encoding="utf-8")
    (ROOT / "privacy/index.md").write_text(privacy_md(), encoding="utf-8")
    urls.append(f"{SITE}/privacy/")
    posts = available_posts()
    for post in posts:
        assert post["tag"] in CATEGORIES, f"{post['slug']}: tag must be one of {CATEGORIES}"
    missing = [p["slug"] for p in POSTS if p not in posts]
    if posts:
        (ROOT / "blog").mkdir(exist_ok=True)
        (ROOT / "blog/index.html").write_text(blog_index(), encoding="utf-8")
        (ROOT / "blog/index.md").write_text(blog_index_md(), encoding="utf-8")
        urls.append(f"{SITE}/blog/")
        for post in posts:
            out = ROOT / "blog" / post["slug"]
            out.mkdir(exist_ok=True)
            (out / "index.html").write_text(post_page(post), encoding="utf-8")
            (out / "index.md").write_text(post_md(post), encoding="utf-8")
            urls.append(f"{SITE}/blog/{post['slug']}/")
            todo = post_body(post).count('class="todo"')
            if todo:
                print(f"  note: {post['slug']} has {todo} highlighted passage(s) for Atam to vet")
    for slug in missing:
        print(f"  note: posts/{slug}.html not found, post skipped")
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (ROOT / "llms.txt").write_text(llms_txt(), encoding="utf-8")
    print(f"Built {len(urls)} pages")


if __name__ == "__main__":
    main()
