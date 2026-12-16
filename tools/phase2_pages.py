#!/usr/bin/env python3
"""Generate the Phase 2 hub section pages (books, apps, free, layered-up, games).

Each page follows the Phase 1 pattern: a small front-matter file that uses
_layouts/site.html with the shared hub nav and footer (hub_chrome: true), and its
<head> and body markup in _includes/parts/<page>/. Re-run after editing this file.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://particulatellc.com"

DISC_BL = "A record-keeping tool, not medical advice. Always follow your doctor."
DISC_PD = "Not financial or legal advice."
QT_AMAZON = "https://a.co/d/07GbYe5S"
ETSY = "https://www.etsy.com/shop/LayeredUpShop"
LU = "https://layeredup.net"

def head(title, desc, path, og_image=None, noindex=False, jsonld=None):
    url = BASE + path
    lines = [
        "<!DOCTYPE html>", '<html lang="en">', "<head>",
        '  <meta charset="UTF-8" />',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0" />',
    ]
    if noindex:
        lines.append('  <meta name="robots" content="noindex" />')
    lines += [
        f'  <meta name="description" content="{desc}" />',
        f"  <title>{title}</title>",
        f'  <link rel="canonical" href="{url}" />',
        f'  <meta property="og:title" content="{title}" />',
        f'  <meta property="og:description" content="{desc}" />',
        '  <meta property="og:type" content="website" />',
        f'  <meta property="og:url" content="{url}" />',
    ]
    if og_image:
        lines += [f'  <meta property="og:image" content="{BASE}{og_image}" />',
                  '  <meta name="twitter:card" content="summary_large_image" />']
    else:
        lines.append('  <meta name="twitter:card" content="summary" />')
    lines.append('  <link rel="stylesheet" href="/css/hub.css" />')
    if jsonld:
        lines.append('  <script type="application/ld+json">')
        lines.append(json.dumps(jsonld, indent=2, ensure_ascii=False))
        lines.append("  </" + "script>")
    lines.append("</head>")
    lines.append('<body class="hub-page">')
    return "\n".join(lines) + "\n"

def crumbs(items, path):
    html = ['<nav class="hub-breadcrumb" aria-label="Breadcrumb">']
    parts = []
    for label, url in items:
        parts.append(f'<a href="{url}">{label}</a>' if url else f"<span>{label}</span>")
    html.append(" &rsaquo; ".join(parts))
    html.append("</nav>")
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": l, **({"item": BASE + u} if u else {"item": BASE + path})}
        for i, (l, u) in enumerate(items)]}
    return "\n".join(html), ld

def write_page(path, title, desc, body, og_image=None, noindex=False, jsonld=None):
    # path like /books/ -> books/index.html ; parts dir books__index.html
    rel = path.strip("/")
    page_file = os.path.join(ROOT, rel, "index.html")
    key = (rel.replace("/", "__") + "__index.html") if rel else "index.html"
    parts = os.path.join(ROOT, "_includes", "parts", key)
    os.makedirs(os.path.dirname(page_file), exist_ok=True)
    os.makedirs(parts, exist_ok=True)
    fm = ["---", "layout: site", f"permalink: {path}", f"head_part: parts/{key}/head.html",
          "hub_chrome: true", f"body_part: parts/{key}/body.html", f"tail_part: parts/{key}/tail.html",
          "---", "{% include " + f"parts/{key}/body.html" + " %}", ""]
    open(page_file, "w").write("\n".join(fm))
    open(os.path.join(parts, "head.html"), "w").write(head(title, desc, path, og_image, noindex, jsonld))
    open(os.path.join(parts, "body.html"), "w").write('<main class="hub-main">\n' + body.strip() + "\n</main>\n")
    open(os.path.join(parts, "tail.html"), "w").write("</body>\n</html>\n")

QT_COVER = "/assets/books/quiet-thanks-at-dawn-cover.jpg"
BL_COVER = "/assets/books/bedside-light-cover.jpg"

# Amazon button for Bedside Light: ASIN not known yet.
BL_AMAZON_BTN = ('<!-- TODO-BEDSIDE-ASIN: replace href="#" with the plain, untagged Amazon URL once the ASIN is confirmed, and remove aria-disabled -->\n'
                '<a class="hub-btn" href="#" data-todo="TODO-BEDSIDE-ASIN" aria-disabled="true" rel="noopener">Get it on Amazon</a>')

def book_card_bl(heading="h3"):
    return f'''<article class="hub-card">
  <a class="hub-card__cover" href="/books/bedside-light/"><img src="{BL_COVER}" width="618" height="800" alt="Bedside Light paperback cover" loading="lazy" /></a>
  <{heading}><a href="/books/bedside-light/">Bedside Light</a></{heading}>
  <p>A family record-keeping log for medicines, sick days and doctor visits. 8.5 x 11 in paperback.</p>
  {BL_AMAZON_BTN}
  <p class="hub-actions"><a href="/books/bedside-light/">About this book</a></p>
  <p class="hub-disclaimer">{DISC_BL}</p>
</article>'''

def book_card_qt(heading="h3"):
    return f'''<article class="hub-card">
  <a class="hub-card__cover" href="/books/quiet-thanks-at-dawn/"><img src="{QT_COVER}" width="533" height="800" alt="Quiet Thanks at Dawn paperback cover" loading="lazy" /></a>
  <{heading}><a href="/books/quiet-thanks-at-dawn/">Quiet Thanks at Dawn</a></{heading}>
  <p>A guided 90-day morning gratitude journal. 6 x 9 in paperback.</p>
  <a class="hub-btn" href="{QT_AMAZON}" rel="noopener">Get it on Amazon</a>
  <p class="hub-actions"><a href="/books/quiet-thanks-at-dawn/">About this book</a></p>
</article>'''

PAID_DOWN_TILE = f'''<article class="hub-card hub-card--muted">
  <span class="hub-badge hub-badge--soon">Coming soon</span>
  <h3>Paid Down: Coming soon</h3>
  <p class="hub-disclaimer">{DISC_PD}</p>
</article>'''

HEARTHSIDE_TILE = '''<article class="hub-card hub-card--muted">
  <span class="hub-badge hub-badge--later">Coming later</span>
  <h3>Hearthside Lines</h3>
</article>'''

# ---------------- /books/ ----------------
bc, bc_ld = crumbs([("Home", "/"), ("Books", None)], "/books/")
write_page("/books/", "Books | Particulate Press | Particulate LLC",
  "Particulate Press books from Particulate LLC: journals, logs and planners in paperback.",
  f'''{bc}
<header class="hub-hero">
  <p class="hub-kicker">Particulate Press</p>
  <h1>Books</h1>
  <p>Journals, logs and planners from Particulate Press, the publishing imprint of Particulate LLC.</p>
</header>
<section class="hub-section" aria-label="Books">
  <div class="hub-grid">
{book_card_bl()}
{book_card_qt()}
{PAID_DOWN_TILE}
{HEARTHSIDE_TILE}
  </div>
</section>
<section class="hub-section">
  <p>Have one of our books? <a href="/free/">Free bonus pages</a> are available for download.</p>
</section>''', og_image=BL_COVER, jsonld=bc_ld)

# ---------------- /books/bedside-light/ ----------------
bc, bc_ld = crumbs([("Home", "/"), ("Books", "/books/"), ("Bedside Light", None)], "/books/bedside-light/")
bl_ld = [bc_ld, {"@context": "https://schema.org", "@type": "Book", "name": "Bedside Light",
  "author": {"@type": "Organization", "name": "Particulate Press"},
  "publisher": {"@type": "Organization", "name": "Particulate Press"},
  "bookFormat": "https://schema.org/Paperback", "image": BASE + BL_COVER,
  "url": BASE + "/books/bedside-light/",
  "description": "A family record-keeping log for medicines, sick days and doctor visits. 8.5 x 11 in paperback."}]
write_page("/books/bedside-light/", "Bedside Light | Particulate Press | Particulate LLC",
  "Bedside Light is a family record-keeping log for medicines, sick days and doctor visits, with prayers and verses from the King James Bible. 8.5 x 11 in paperback.",
  f'''{bc}
<article class="hub-product">
  <div class="hub-product__cover"><img src="{BL_COVER}" width="618" height="800" alt="Bedside Light paperback cover" /></div>
  <div>
    <p class="hub-kicker hub-meta">Particulate Press</p>
    <h1>Bedside Light</h1>
    <p>A family record-keeping log for medicines, sick days and doctor visits. 8.5 x 11 in paperback.</p>
    <div class="hub-actions" style="margin-top:1rem">
      {BL_AMAZON_BTN}
    </div>
    <p class="hub-disclaimer" style="margin-top:.8rem">{DISC_BL}</p>
    <h2>About the book</h2>
    <p>When someone in your house is sick, keep every detail in one place. Bedside Light is a family record-keeping log for up to six household members, in a roomy 8.5 x 11 in format. The 40 sick-day log spreads are shared by the whole household, so any person can use any spread.</p>
    <h2>Inside</h2>
    <ul>
      <li>Four record pages for each of up to 6 members: profile, vaccines and tests, medicines, and health history</li>
      <li>40 two-page sick-day log spreads with roomy write-in boxes</li>
      <li>18 doctor-visit pages for questions, what the doctor said, tests and referrals, and the next appointment</li>
      <li>9 weekly overview pages covering 6 people across 7 days</li>
      <li>69 King James Version verses about comfort, strength and rest</li>
      <li>Short prayer prompts throughout and 8 prayer pages, for comfort and encouragement</li>
    </ul>
    <h2>Details</h2>
    <p class="hub-meta">Paperback &middot; 8.5 x 11 in &middot; Particulate Press</p>
    <h2>Free printable pages</h2>
    <p>Readers can download extra printable pages for their family's records: <a href="/free/bedside-light/">free Bedside Light pages</a>.</p>
    <p class="hub-disclaimer">{DISC_BL}</p>
  </div>
</article>''', og_image=BL_COVER, jsonld=bl_ld)

# ---------------- /books/quiet-thanks-at-dawn/ ----------------
bc, bc_ld = crumbs([("Home", "/"), ("Books", "/books/"), ("Quiet Thanks at Dawn", None)], "/books/quiet-thanks-at-dawn/")
qt_ld = [bc_ld, {"@context": "https://schema.org", "@type": "Book", "name": "Quiet Thanks at Dawn",
  "author": {"@type": "Organization", "name": "Particulate Press"},
  "publisher": {"@type": "Organization", "name": "Particulate Press"},
  "bookFormat": "https://schema.org/Paperback", "image": BASE + QT_COVER,
  "url": BASE + "/books/quiet-thanks-at-dawn/", "sameAs": "https://www.amazon.com/dp/B0HW9DK4F8",
  "description": "A guided 90-day gratitude journal. 6 x 9 in paperback."}]
write_page("/books/quiet-thanks-at-dawn/", "Quiet Thanks at Dawn | Particulate Press | Particulate LLC",
  "Quiet Thanks at Dawn is a guided 90-day faith gratitude journal with verses from the King James Bible. 6 x 9 in paperback from Particulate Press.",
  f'''{bc}
<article class="hub-product">
  <div class="hub-product__cover"><img src="{QT_COVER}" width="533" height="800" alt="Quiet Thanks at Dawn paperback cover" /></div>
  <div>
    <p class="hub-kicker hub-meta">Particulate Press</p>
    <h1>Quiet Thanks at Dawn</h1>
    <p>A guided 90-day faith gratitude journal with verses from the King James Bible. 6 x 9 in paperback.</p>
    <div class="hub-actions" style="margin-top:1rem">
      <a class="hub-btn" href="{QT_AMAZON}" rel="noopener">Get it on Amazon</a>
    </div>
    <h2>About the book</h2>
    <p>Slow down at dawn, open God's Word, and write down His goodness. Quiet Thanks at Dawn is a guided 90-day gratitude journal for Christian adults who want a simple daily habit of thanking God without starting from a blank notebook. Each day takes about 5 to 10 minutes.</p>
    <p>The 90 days are arranged in nine themed parts: a thankful heart, God's creation and daily provision, family and friends, comfort in trials, peace and contentment, hope, grace and forgiveness, guidance and strength, and serving and praise. Each daily page opens with one verse from the King James Version and gives you two prompts written for that verse, plus space for your own prayer of thanks.</p>
    <h2>Inside</h2>
    <ul>
      <li>90 guided daily pages, one per day</li>
      <li>One King James Version verse on every daily page</li>
      <li>Two guided prompts and a "My prayer of thanks" space each day</li>
      <li>A Part Reflection page after every 10 days, nine in all</li>
      <li>A 90-day gratitude summary, a verse index and two notes pages</li>
    </ul>
    <h2>Details</h2>
    <p class="hub-meta">Paperback &middot; 6 x 9 in &middot; 108 pages &middot; Particulate Press</p>
    <h2>Free bonus pages</h2>
    <p>Finished your 90 days? <a href="/free/quiet-thanks/">Free Quiet Thanks bonus pages</a> are available for download.</p>
  </div>
</article>''', og_image=QT_COVER, jsonld=qt_ld)

# ---------------- /apps/ ----------------
def appstore_stub(app):
    return (f'<!-- TODO-APPSTORE: {app} store link (Google Play / App Store) goes here once the app is live -->\n'
            f'      <span class="hub-todo" data-todo="TODO-APPSTORE">Store link placeholder ({app})</span>')

bc, bc_ld = crumbs([("Home", "/"), ("Apps", None)], "/apps/")
write_page("/apps/", "Apps | Particulate LLC",
  "Apps from Particulate LLC. Coming soon.",
  f'''{bc}
<header class="hub-hero">
  <p class="hub-kicker">Particulate LLC</p>
  <h1>Apps</h1>
  <p>Apps coming soon.</p>
</header>
<section class="hub-section" aria-label="Apps coming soon">
  <div class="hub-grid">
    <article class="hub-card">
      <span class="hub-badge hub-badge--soon">Coming soon</span>
      <h2>Bedside Light app</h2>
      <p>Your Bedside Light records, on your phone.</p>
      {appstore_stub("Bedside Light app")}
      <p class="hub-disclaimer">{DISC_BL}</p>
    </article>
    <article class="hub-card">
      <span class="hub-badge hub-badge--soon">Coming soon</span>
      <h2>Quiet Thanks app</h2>
      <p>Your Quiet Thanks journal, on your phone.</p>
      {appstore_stub("Quiet Thanks app")}
    </article>
    <article class="hub-card hub-card--muted">
      <span class="hub-badge hub-badge--soon">Coming soon</span>
      <h2>Owed Down: Paid Down Planner: Coming soon</h2>
      <p class="hub-disclaimer">{DISC_PD}</p>
    </article>
  </div>
</section>''', jsonld=bc_ld)

# ---------------- /free pages ----------------
def kit_stub(page):
    return f'''<section class="hub-optin" aria-label="Optional email updates">
  <h2>Optional: email updates</h2>
  <p>Optional: send me an email when new free pages are ready. This is never required to download.</p>
  <!-- TODO-KIT-EMBED: paste the Kit (free plan) inline form embed here once the account and form exist. No form posts anywhere until then. -->
  <div class="hub-placeholder" data-todo="TODO-KIT-EMBED">Email signup form placeholder ({page}). The Kit embed goes here.</div>
  <p class="hub-meta" style="margin-top:.6rem">We'll only use your email to send these updates. See our <a href="/privacy-policy/">Privacy Policy</a>. You can unsubscribe at any time.</p>
</section>'''

def download_stub(name):
    return f'''<!-- TODO-FREE-PDF: the bonus PDF files (US Letter and A4) are not built yet; add the download links when Publishing supplies them -->
    <div class="hub-actions">
      <span class="hub-btn" aria-disabled="true" data-todo="TODO-FREE-PDF">Download free (US Letter)</span>
      <span class="hub-btn hub-btn--ghost" aria-disabled="true" data-todo="TODO-FREE-PDF">Download free (A4)</span>
    </div>
    <p class="hub-todo" data-todo="TODO-FREE-PDF">The {name} PDF is being prepared. Downloads will be available here soon.</p>'''

bc, bc_ld = crumbs([("Home", "/"), ("Free bonus pages", None)], "/free/")
write_page("/free/", "Free Bonus Pages | Particulate Press | Particulate LLC",
  "Free printable bonus pages for Particulate Press books, for US Letter or A4 paper.",
  f'''{bc}
<header class="hub-hero">
  <p class="hub-kicker">Particulate Press</p>
  <h1>Free bonus pages</h1>
  <p>Extra printable pages for our books. Free to download, and they print on US Letter or A4 paper.</p>
</header>
<section class="hub-section">
  <div class="hub-grid">
    <article class="hub-card">
      <a class="hub-card__cover" href="/free/bedside-light/"><img src="{BL_COVER}" width="618" height="800" alt="Bedside Light paperback cover" loading="lazy" /></a>
      <h2><a href="/free/bedside-light/">Bedside Light printable pages</a></h2>
      <p>Extra printable pages for your family's records.</p>
      <p class="hub-disclaimer">{DISC_BL}</p>
    </article>
    <article class="hub-card">
      <a class="hub-card__cover" href="/free/quiet-thanks/"><img src="{QT_COVER}" width="533" height="800" alt="Quiet Thanks at Dawn paperback cover" loading="lazy" /></a>
      <h2><a href="/free/quiet-thanks/">Quiet Thanks at Dawn bonus pages</a></h2>
      <p>More daily gratitude pages to keep the habit going.</p>
    </article>
  </div>
</section>''', jsonld=bc_ld)

bc, bc_ld = crumbs([("Home", "/"), ("Free bonus pages", "/free/"), ("Bedside Light", None)], "/free/bedside-light/")
write_page("/free/bedside-light/", "Free Bedside Light Printable Pages | Particulate Press",
  "Free printable pages for your family's records: an emergency and contact card, a medicines list, extra week-at-a-glance pages and extra sick-day log spreads.",
  f'''{bc}
<article class="hub-product">
  <div class="hub-product__cover"><img src="{BL_COVER}" width="618" height="800" alt="Bedside Light paperback cover" /></div>
  <div>
    <p class="hub-kicker hub-meta">Free bonus pages &middot; Bedside Light</p>
    <h1>Free Printable Pages for Your Family's Records</h1>
    <p>Some details are easier to keep close at hand. Our free printable pack has a one-page emergency and contact card to fill in from your Our Household page, a one-page medicines list for one person, 4 extra Family Week at a Glance pages and 4 extra Sick-Day Log spreads. It prints on US Letter or A4 paper, so you can keep copies on the fridge, in a bag or with a caregiver.</p>
    <h2>What's inside</h2>
    <ul>
      <li>Emergency and contact card (one page)</li>
      <li>Medicines list for one person (one page)</li>
      <li>4 extra Family Week at a Glance pages</li>
      <li>4 extra Sick-Day Log spreads</li>
      <li>US Letter and A4 versions</li>
    </ul>
    {download_stub("Bedside Light printable pages")}
    <p class="hub-meta">For personal use. No sign-up is needed to download.</p>
    {kit_stub("/free/bedside-light/")}
    <p class="hub-disclaimer" style="margin-top:1rem">{DISC_BL}</p>
    <p style="margin-top:1rem"><a href="/books/bedside-light/">About the Bedside Light book</a></p>
  </div>
</article>''', og_image=BL_COVER, jsonld=bc_ld)

bc, bc_ld = crumbs([("Home", "/"), ("Free bonus pages", "/free/"), ("Quiet Thanks at Dawn", None)], "/free/quiet-thanks/")
write_page("/free/quiet-thanks/", "Free Quiet Thanks at Dawn Bonus Pages | Particulate Press",
  "Free Quiet Thanks at Dawn bonus pages: 10 more undated daily gratitude pages with a King James verse, extra reflection pages and an extra 90-day summary.",
  f'''{bc}
<article class="hub-product">
  <div class="hub-product__cover"><img src="{QT_COVER}" width="533" height="800" alt="Quiet Thanks at Dawn paperback cover" /></div>
  <div>
    <p class="hub-kicker hub-meta">Free bonus pages &middot; Quiet Thanks at Dawn</p>
    <h1>Keep Giving Thanks: Free Bonus Pages</h1>
    <p>When your 90 days are finished, the habit doesn't have to stop. Our free bonus pack has 10 more undated daily gratitude pages in the same layout as this journal, with a King James verse, two prompts and a prayer of thanks on each, plus 3 extra Part Reflection pages and an extra 90-Day Gratitude Summary. It prints on US Letter or A4 paper, so you can keep writing, or share a few pages with someone you are thankful for.</p>
    <h2>What's inside</h2>
    <ul>
      <li>10 undated daily gratitude pages</li>
      <li>3 extra Part Reflection pages</li>
      <li>1 extra 90-Day Gratitude Summary</li>
      <li>US Letter and A4 versions</li>
    </ul>
    {download_stub("Quiet Thanks bonus pages")}
    <p class="hub-meta">For personal use. No sign-up is needed to download.</p>
    {kit_stub("/free/quiet-thanks/")}
    <p style="margin-top:1rem"><a href="/books/quiet-thanks-at-dawn/">About the Quiet Thanks at Dawn book</a></p>
  </div>
</article>''', og_image=QT_COVER, jsonld=bc_ld)

# Hidden until legal review: noindex, not in sitemap, linked from nowhere.
write_page("/free/paid-down/", "Paid Down | Coming soon | Particulate Press",
  "Paid Down: Coming soon.",
  f'''<section class="hub-hero" style="text-align:center;padding:4rem 0">
  <h1>Paid Down: Coming soon</h1>
  <p class="hub-disclaimer" style="margin:0 auto">{DISC_PD}</p>
</section>''', noindex=True)

# ---------------- /layered-up/ ----------------
bc, bc_ld = crumbs([("Home", "/"), ("3D Prints", None)], "/layered-up/")
write_page("/layered-up/", "Layered Up 3D Prints | Particulate LLC",
  "Layered Up: original designs, 3D printed in New Jersey. Visit layeredup.net or the Layered Up shop on Etsy.",
  f'''{bc}
<header class="hub-hero">
  <p class="hub-kicker">Layered Up</p>
  <h1>3D Prints</h1>
  <p>Original designs, 3D printed in New Jersey.</p>
</header>
<section class="hub-section">
  <div class="hub-product">
    <div class="hub-video">
      <!-- First Layered Up A1 timelapse (James's own footage; allowed in the draft, Dec 16). Muted, looping, re-encoded for the web. -->
      <video muted loop playsinline autoplay preload="metadata" poster="/assets/layered-up/layered-up-first-timelapse-poster.jpg" width="960" height="676" aria-label="Timelapse of a Layered Up 3D print">
        <source src="/assets/layered-up/layered-up-first-timelapse.mp4" type="video/mp4" />
      </video>
    </div>
    <div>
      <span class="hub-badge hub-badge--soon">Coming soon</span>
      <h2 style="margin-top:.6rem">Layered Up red-envelope stand [name pending title check]</h2>
      <p class="hub-meta">Status: Coming soon</p>
      <div class="hub-actions" style="margin-top:1.2rem">
        <a class="hub-btn" href="{ETSY}" rel="noopener">Visit the Layered Up shop on Etsy</a>
        <a class="hub-btn hub-btn--ghost" href="{LU}" rel="noopener">layeredup.net</a>
      </div>
      <p style="margin-top:1rem">Want something made for you? <a href="{LU}" rel="noopener">Ask about a custom design</a>.</p>
    </div>
  </div>
</section>''', og_image="/assets/layered-up/layered-up-first-timelapse-poster.jpg", jsonld=bc_ld)

# ---------------- /games/ ----------------
bc, bc_ld = crumbs([("Home", "/"), ("Games", None)], "/games/")
write_page("/games/", "Games | Vindom Games and Particulate Games | Particulate LLC",
  "Games from Particulate LLC: Vindom Games trading cards and Particulate Games.",
  f'''{bc}
<header class="hub-hero">
  <p class="hub-kicker">Particulate LLC</p>
  <h1>Games</h1>
  <p>Trading cards from Vindom Games and games from Particulate Games.</p>
</header>
<section class="hub-section">
  <div class="hub-grid">
    <article class="hub-card">
      <h2>Vindom Games</h2>
      <p>Trading cards from Vindom Games, a Particulate LLC brand.</p>
      <a class="hub-btn" href="https://vindomgames.com" rel="noopener">Visit vindomgames.com</a>
    </article>
    <article class="hub-card">
      <h2>Particulate Games</h2>
      <p>Games made by Particulate LLC.</p>
      <a class="hub-btn hub-btn--ghost" href="/#particulate-games">See Particulate Games</a>
    </article>
  </div>
</section>''', jsonld=bc_ld)

print("generated")
