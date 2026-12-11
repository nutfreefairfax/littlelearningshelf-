"""Builds the static site into ./docs from listings.json and static/.
Edit SETTINGS below, then run: python3 build.py"""
import json, html, shutil, pathlib, time, re
TODAY = time.strftime("%Y-%m-%d")
VER = time.strftime("%Y%m%d%H%M")
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse

SETTINGS = {
    "site_name": "Little Learning Shelf",
    "shop_url": "",          # curiouslittlered shop link, e.g. https://www.etsy.com/shop/...
    "amazon_tag": "littleshelf-20",        # Amazon Associates tag, e.g. yourtag-20
    "domain": "littlelearningshelf.com",          # custom domain, e.g. littlelearningshelf.com (set after DNS is ready)
    "noindex": False,        # True hides the site from Google
    "contact_email": "",     # shelf email; Contact page appears when this is set
    "year": "2026",
    "pinterest_verify": "f56ab13d29dc20d88d5d7dcc6564e4ca",  # code from Pinterest "claim website" (the content="..." part only)
}

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "docs"
DATA = json.loads((ROOT / "listings.json").read_text())
GUIDES = json.loads((ROOT / "guides.json").read_text())
NAV = [("curriculum", "Curriculum"), ("toys", "Learning Toys"), ("books", "Books"), ("workbooks", "Workbooks"), ("guides", "Guides"), ("about", "About")]
e = html.escape

def link(url):
    if SETTINGS["amazon_tag"] and "amazon.com" in url:
        p = urlparse(url); q = dict(parse_qsl(p.query)); q["tag"] = SETTINGS["amazon_tag"]
        url = urlunparse(p._replace(query=urlencode(q)))
    return url

def base_url():
    return f"https://{SETTINGS['domain']}/" if SETTINGS["domain"] else ""

def page_url(slug):
    return base_url() + ("" if slug == "index" else slug + ".html")

def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + '</script>'

def page(slug, title, desc, body, filt=False, navkey=None, schema=None, og_type="website"):
    navkey = navkey or slug
    url = page_url(slug)
    img = base_url() + "og-image.png" if base_url() else ""
    social = (f'<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="{e(SETTINGS["site_name"])}">'
              + (f'<meta property="og:url" content="{url}"><meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
                 f'<meta property="og:image:alt" content="Little Learning Shelf, learning resources for ages 2 to 5">' if url else "")
              + f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}">'
              + (f'<meta name="twitter:image" content="{img}">' if img else ""))
    ld = "".join(jsonld(x) for x in (schema or []))
    body = body.replace('<div class="icon">', '<div class="icon" aria-hidden="true">')
    nav = "".join(f'<a{" class=\"active\"" if s == navkey else ""} href="{s}.html">{n}</a>' for s, n in NAV)
    canon = f'<link rel="canonical" href="https://{SETTINGS["domain"]}/{"" if slug == "index" else slug + ".html"}">' if SETTINGS["domain"] else ""
    contact = ' &middot; <a href="contact.html">Contact</a>' if SETTINGS["contact_email"] else ""
    robots = '<meta name="robots" content="noindex">\n' if SETTINGS["noindex"] else ""
    amz = " As an Amazon Associate I earn from qualifying purchases." if SETTINGS["amazon_tag"] else ""
    js = f'<script src="filter.js?v={VER}" defer></script>' if filt else ""
    if 'class="pin-btn"' in body: js += f'<script src="pin.js?v={VER}" defer></script>'
    pv = f'<meta name="p:domain_verify" content="{e(SETTINGS["pinterest_verify"])}">' if SETTINGS["pinterest_verify"] else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{robots}{pv}<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
{social}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22%3E%3Crect width=%22100%22 height=%22100%22 rx=%2224%22 fill=%22%239aab8a%22/%3E%3Ctext x=%2250%22 y=%2268%22 font-size=%2252%22 text-anchor=%22middle%22 fill=%22white%22 font-family=%22Georgia%22%3EL%3C/text%3E%3C/svg%3E">
{canon}<link rel="stylesheet" href="styles.css?v={VER}">{js}
{ld}</head>
<body>
<header class="site"><div class="wrap"><a class="logo" href="index.html">Little Learning <span>Shelf</span></a>
<input type="checkbox" id="navtoggle" class="navtoggle" aria-hidden="true"><label for="navtoggle" class="burger"><span class="bars"></span> Menu</label>
<nav aria-label="Main">{nav}</nav></div></header>
<main>{body}</main>
<footer><div class="wrap">&copy; {SETTINGS['year']} {SETTINGS['site_name']} &middot; <a href="about.html">About</a> &middot; <a href="guides.html">Guides</a> &middot; <a href="disclosure.html">Affiliate disclosure</a> &middot; <a href="privacy.html">Privacy policy</a>{contact}<br>Some links on this site are affiliate links. If you buy through them, we may earn a small commission at no extra cost to you.{amz} <a href="disclosure.html">Read our disclosure</a>.</div></footer>
</body></html>
"""

def shop_btn(text="Visit the shop"):
    if SETTINGS["shop_url"]:
        return f'<a class="btn" href="{e(SETTINGS["shop_url"])}" target="_blank">{text}</a>'
    return '<span class="btn off">Shop link coming soon</span>'

AGES = '<div class="ages"><button class="on" data-age="all">All ages</button><button data-age="2">Age 2</button><button data-age="3">Age 3</button><button data-age="45">Age 4 to 5</button></div>'

def say(i, keep_row=False):
    if i.get("parents_say"):
        lab = "What readers say" if i.get("age_tag") else "What reviewers say"
        return f'<p class="say"><b>{lab}:</b> {e(i["parents_say"])}</p>'
    return '<span class="say-none"></span>' if keep_row else ""

def item(i):
    if i["url"]:
        aff = i["aff"] or (SETTINGS["amazon_tag"] and "amazon.com" in i["url"])
        rel = ' rel="sponsored nofollow noopener"' if aff else ' rel="noopener"'
        btn = f'<a class="btn" href="{e(link(i["url"]))}"{rel} target="_blank">See it</a>'
    else:
        btn = '<span class="btn off">Coming soon</span>'
    f = i.get("facts")
    if f:
        rows = "".join(f'<li><b>{lab}:</b> {e(f[k])}</li>' for k, lab in (SUMMARY if "style_short" in f else TOY_SUMMARY) if f.get(k))
        budget = '<span class="tag budget">Budget friendly</span>' if i.get("budget") else ""
        return (f'<div class="item" id="{slugify(i["name"])}" data-ages="{i["ages"]}"><div class="tags"><span class="tag">{e(i["tag"])}</span>{budget}</div><h3>{e(i["name"])}</h3>'
                f'<p class="why">{e(i["why"])}</p><ul class="sum">{rows}</ul><p class="know"><b>Good to know:</b> {e(i["know"])}</p>{say(i, True)}{btn}</div>')
    if i.get("age_tag"):
        tags = f'<div class="tags"><span class="tag">Suggested: {e(i["age_tag"].replace("Ages ", "ages "))}</span><span class="tag topic">{e(i["tag"])}</span></div>'
        note = f'<p class="age-note">{e(i["age_note"])}</p>' if i.get("age_note") else ""
    elif i.get("skill"):
        tags = f'<div class="tags"><span class="tag">{e(i["tag"])}</span><span class="tag topic">Skill: {e(i["skill"])}</span></div>'
        note = f'<p class="age-note">{e(i["details"])}</p>' if i.get("details") else ""
    else:
        tags, note = f'<span class="tag">{e(i["tag"])}</span>', ""
    return (f'<div class="item" data-ages="{i["ages"]}">{tags}<h3>{e(i["name"])}</h3>{note}'
            f'<p class="why">{e(i["why"])}</p><p class="know"><b>Good to know:</b> {e(i["know"])}</p>{say(i, True)}{btn}</div>')

FACT_LABELS = [("style", "Teaching style"), ("faith", "Religious or secular"), ("length", "Length"), ("price", "Price"),
               ("daily", "Daily time"), ("prep", "Parent prep"), ("format", "Format"), ("included", "What you get"),
               ("extra", "What you buy or find extra"), ("best", "Best for")]

TOY_SUMMARY = [("skills", "Skills"), ("box", "In the box"), ("material", "Made of"), ("price_short", "Price")]
SUMMARY = [("style_short", "Style"), ("faith_short", "Faith"), ("length", "Length"), ("price_short", "Price")]

def slugify(n):
    return "".join(ch if ch.isalnum() else "-" for ch in n.lower()).strip("-").replace("--", "-")

def compare_table(items):
    rows = "".join(f'<tr><th scope="row"><a href="#{slugify(i["name"])}">{e(i["name"])}</a></th>'
                   f'<td data-label="Ages">{e(i["tag"].replace("Ages ", ""))}</td><td data-label="Style">{e(i["facts"]["style_short"])}</td>'
                   f'<td data-label="Faith">{e(i["facts"]["faith_short"])}</td><td data-label="Price">{e(i["facts"]["price_short"])}</td></tr>'
                   for i in items if i.get("facts"))
    return ('<h2 class="compare-h">Compare at a glance</h2><div class="compare"><table><thead><tr><th>Program</th><th>Ages</th><th>Style</th>'
            '<th>Faith</th><th>Price</th></tr></thead><tbody>' + rows + '</tbody></table></div>'
            '<p class="note">Tap a name to see its full details below.</p>')

def category(slug, c):
    body = (f'<section><div class="wrap"><h1>{e(c["h1"])}</h1>{pin_btn(slug, c["h1"] + ". Researched picks for ages 2 to 5, all in one place.")}<p class="prose">{e(c["intro"]).replace("See the workbooks shelf.", '<a href="workbooks.html">See the workbooks shelf</a>.')}</p>'
            '<p class="aff-note">Some links on this shelf are affiliate links. We may earn a small commission at no extra cost to you. <a href="disclosure.html">Learn more</a></p>')
    if c.get("age_focus"):
        body += f'<p class="age-focus">{e(c["age_focus"])}</p>'
    if slug == "printables" and SETTINGS["shop_url"]:
        body += ('<div class="feature top"><span class="tag">Our shop</span><h2>curiouslittlered</h2>'
                 '<p>Toddler printable activities made by the mom behind this site. Letters, tracing, colors, counting and seasonal packs.</p>'
                 + shop_btn() + '</div>')
    aligned = " aligned" if all(i.get("facts") for i in c["items"]) else " aligned simple"
    if slug == "curriculum" and aligned:
        aligned += " two"
    if c.get("choose"):
        body += f'<div class="choose"><h2>{e(c.get("choose_title", "How we pick"))}</h2><p>{c["choose"]}</p></div>'
    if c.get("practice"):
        body += f'<div class="choose quick"><h2>{e(c.get("practice_title", "Good to know"))}</h2>{c["practice"]}</div>'
    if c.get("quick"):
        body += f'<div class="choose quick"><h2>{e(c.get("quick_title", "Quick guide"))}</h2>{c["quick"]}</div>'
    if c.get("sections"):
        jump = "".join(f'<a href="#{x["id"]}">{e(x["name"])}</a>' for x in c["sections"])
        body += AGES + f'<div class="jump"><span class="jump-label">Jump to:</span>{jump}</div>'
        for x in c["sections"]:
            its = [i for i in c["items"] if i.get("section") == x["id"]]
            body += (f'<div class="shelf-sec" id="{x["id"]}"><h2>{e(x["name"])}</h2><p class="sec-blurb">{e(x["blurb"])}</p>'
                     f'<div class="grid{aligned}">' + "".join(item(i) for i in its) + '</div></div>')
    else:
        body += AGES + f'<div class="grid{aligned}">' + "".join(item(i) for i in c["items"]) + "</div>"
    if c.get("pair") and SETTINGS["shop_url"]:
        body += f'<div class="feature"><h3>Pair it with a printable</h3><p>{e(c["pair"])}</p><a class="btn" href="printables.html">See printables</a></div>'
    body += "</div></section>"
    return page(slug, c["title"], c["description"], body, filt=True, schema=[crumbs([(c["h1"], slug)]), shelf_list(slug, c)])

HOME = """<section class="hero"><div class="wrap">
<h1>Learning at home with a little one? <span>Start here.</span></h1>
<p class="lead">Thoughtfully researched learning resources for ages 2&nbsp;to&nbsp;5, all in one place: curriculum, toys, books and workbooks. No more hopping from site to site. Sorted by age, with honest notes.</p>
<p><a class="btn" href="toys.html">Browse the shelves</a> &nbsp; <a class="btn ghost" href="about.html">Why this shelf exists</a></p>
</div></section>
<section><div class="wrap"><h2>Pick a shelf</h2><div class="grid four">
<a class="cat" href="curriculum.html"><div class="icon">&#128218;</div><h3>Curriculum</h3><p>Gentle, play based programs you can follow at home.</p></a>
<a class="cat" href="toys.html"><div class="icon">&#129513;</div><h3>Learning Toys</h3><p>Simple toys built to last and grow with your child.</p></a>
<a class="cat" href="books.html"><div class="icon">&#128214;</div><h3>Books</h3><p>Read alouds for letters, numbers, colors and feelings.</p></a>
<a class="cat" href="workbooks.html"><div class="icon">&#9999;&#65039;</div><h3>Workbooks</h3><p>A page or two a day for letters, numbers and tracing.</p></a>
</div><div class="duo"><a class="n" href="about.html"><div class="icon">&#127793;</div><div><h3>New here?</h3><p>How we pick and why this shelf exists.</p></div></a><a class="g" href="guides.html"><div class="icon">&#128161;</div><div><h3>Guides</h3><p>Short how to guides for learning at home with ages 2 to 5.</p></div></a></div></div></section>
<section class="band"><div class="wrap"><h2>How things get on the shelf</h2><div class="how">
<div><span class="num">1</span><h3>Age first</h3><p>Every pick is tagged by age, so you only see what fits your child right now.</p></div>
<div><span class="num">2</span><h3>Lasts for years</h3><p>No daily deals or trendy gadgets. Only things that stay useful and in print.</p></div>
<div><span class="num">3</span><h3>Honest notes</h3><p>Each pick says what to know before you buy, based on the brand's details and real parent reviews.</p></div>
</div></div></section>
{SHOP}"""

ABOUT = """<section class="about-intro"><div class="wrap"><div class="about-col">
<p class="eyebrow">About Little Learning Shelf</p>
<h1>Hey mama! I'm Jen.</h1>
<p class="about-lead">Homeschooling mom of a 4 year old. And the person behind this shelf.</p>
<p>I chose to homeschool my son for one big reason. I wanted to give him a head start. One on one attention. Time to learn how to focus.</p>
<p>Simple, right?</p>
<p>Then I started looking for curriculum, toys and books.</p>
<p>Oh. My. Goodness.</p>
<p>So many choices. Every site said something different. And so much of it was made for older kids.</p>
<p>I wanted ONE place to see the good options for ages 2 to 5. So I built it.</p>
<p>Here, you'll find researched learning resources for ages 2 to 5, sorted by age and category. Each pick is researched using the maker's own information, age guidance and public parent reviews. Practical notes tell you what to expect before you buy.</p>
<p>What do I believe? Little kids learn best with lots of play and imagination time first. Then gentle learning. No pressure. Ever.</p>
<div class="about-callout"><p>Not every item has been personally tested, and I won't pretend otherwise. My goal is simple: give you clear, honest information so you can choose what fits your child.</p></div>
<p>Here's to happy little learners,<br>Jen</p>
{SHOP}</div></div></section>
<section class="band"><div class="wrap">
<div class="about-head"><h2>How picks are chosen</h2><p>Not everything that says "educational" makes it onto this shelf. Here are my rules.</p></div>
<div class="rules">
<div><div class="icon">&#127793;</div><h3>Age appropriate</h3><p>Recommendations should have a meaningful age range, not vague labels like "ages 2 to 12."</p></div>
<div><div class="icon">&#128722;</div><h3>Available</h3><p>Products should be reasonably easy to find in the US and currently available.</p></div>
<div><div class="icon">&#127795;</div><h3>Practical and lasting</h3><p>We prioritize resources with lasting learning value over passing trends and daily deals.</p></div>
<div><div class="icon">&#128221;</div><h3>Honest about the details</h3><p>If a product has limitations, age considerations, or something parents should know before buying, we'll include it.</p></div>
</div></div></section>
<section><div class="wrap">
<div class="about-head"><h2>Start here</h2><p>New to learning at home? Start with the first guide. Looking for your child's age? Jump right in!</p></div>
<div class="grid starts">
<a class="cat soft" href="how-to-start-preschool-at-home.html"><div class="icon">&#127968;</div><h3>How to Start Preschool at Home</h3><p>Our guide for new homeschool parents.</p></a>
<a class="cat" href="learning-activities-for-2-year-olds.html"><div class="icon">2</div><h3>2 year olds</h3><p>Learning resources for age 2.</p></a>
<a class="cat" href="learning-activities-for-3-year-olds.html"><div class="icon">3</div><h3>3 year olds</h3><p>Learning resources for age 3.</p></a>
<a class="cat" href="learning-activities-for-4-and-5-year-olds.html"><div class="icon">4+</div><h3>4 and 5 year olds</h3><p>Learning resources for ages 4 and 5.</p></a>
</div>
<p class="about-foot">Some links on this site are affiliate links. Read our <a href="disclosure.html">affiliate disclosure</a> to see how that works.</p>
{CONTACT}</div></section>"""

DISCLOSURE_T = """<section><div class="wrap"><div class="prose">
<h1>Affiliate disclosure</h1>
<p>Some links on Little Learning Shelf are affiliate links, and some are not. When you click an affiliate link and buy something, we may earn a small commission. It never costs you anything extra. Other links earn us nothing at all, and we include them simply because they are good picks.</p>
{AMAZON}<p>Affiliate partners may include programs like KiwiCo (through the CJ Affiliate network) and Homeschool Preschool. Affiliate links are marked in the page code as sponsored, and we update this page when partners change.</p>
<h2>How this affects what we list</h2>
<p>We only list things we believe are a good fit for young children learning at home. A commission never decides what goes on the shelf. Many picks on this site pay us nothing at all.</p>
<h2>How picks are researched</h2>
<p>Picks are researched using each brand's own product details and age guidance, plus what parents share in public reviews. We do not claim to have personally tested every item. Prices, ages and plans can change, so always check the brand's site before you buy.</p>
{SHOP}</div></div></section>"""
DISCLOSURE = DISCLOSURE_T.replace("{AMAZON}", "<p>As an Amazon Associate I earn from qualifying purchases.</p>\n" if SETTINGS["amazon_tag"] else "")

HOME = HOME.replace("{SHOP}", """<section><div class="wrap"><div class="feature"><h2>Printables from curiouslittlered</h2>
<p>Toddler friendly activity pages made by the mom behind this site. Letters, tracing, colors and seasonal fun.</p>
<a class="btn" href="printables.html">See the printables</a></div></div></section>""" if SETTINGS["shop_url"] else "")
ABOUT = ABOUT.replace("{CONTACT}", '<p>Questions or a resource to suggest? <a href="contact.html">Get in touch</a>.</p>\n' if SETTINGS["contact_email"] else "")
ABOUT = ABOUT.replace("{SHOP}", "<p>I also make toddler printables at <b>curiouslittlered</b>. You will see them paired with the picks on this site.</p>\n" if SETTINGS["shop_url"] else "")
DISCLOSURE = DISCLOSURE.replace("{SHOP}", "<p>curiouslittlered is our own printable shop. When you buy from it, you are supporting this site directly.</p>\n" if SETTINGS["shop_url"] else "")

PRIVACY = """<section><div class="wrap"><div class="prose">
<h1>Privacy policy</h1>
<p><i>Last updated December 7, 2026</i></p>
<p>Little Learning Shelf is a simple website with lists and guides. We keep this short and plain.</p>
<h2>What we collect</h2>
<p>We do not ask you to sign up, and we do not collect your name, email or payment details on this site. There are no ads and no tracking tools of our own.</p>
<h2>What our hosting and fonts may see</h2>
<p>This site is hosted on GitHub Pages. Like most web hosts, GitHub may log basic technical details such as your IP address for security. Our fonts load from Google Fonts, which may also see your IP address. You can read the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener" target="_blank">GitHub privacy statement</a> and the <a href="https://policies.google.com/privacy" rel="noopener" target="_blank">Google privacy policy</a>.</p>
<h2>Affiliate links and cookies</h2>
<p>Some links are affiliate links. When you click one and visit a store, that store or affiliate network (for example CJ Affiliate) may set a cookie so the sale can be credited to us. Those cookies are set by them, not by this site, and are covered by their own privacy policies. See our <a href="disclosure.html">affiliate disclosure</a>.</p>
{CONTACT}<h2>Children</h2>
<p>This site is written for parents and caregivers. We do not knowingly collect any information from children.</p>
<h2>Changes</h2>
<p>If this policy changes, we will update the date at the top of this page.</p>
</div></div></section>"""
PRIVACY = PRIVACY.replace("{CONTACT}", f'<h2>If you email us</h2>\n<p>If you write to us, we only use your email to reply. We never sell or share it.</p>\n' if SETTINGS["contact_email"] else "")

def contact_page():
    m = e(SETTINGS["contact_email"])
    return f"""<section><div class="wrap"><div class="prose">
<h1>Contact</h1>
<p>Have a question, a resource you think belongs on the shelf, or a correction? We would love to hear from you.</p>
<p class="big"><a class="btn" href="mailto:{m}">Email {m}</a></p>
<p>We read every message and reply as soon as we can, usually within a few days.</p>
<p>Brands: we are happy to look at products for ages 2 to 5. Listing is never paid, and we only add things that fit our <a href="about.html">picking rules</a>.</p>
</div></div></section>"""

GUIDE_ICON = {"how-to-start-preschool-at-home": "&#127968;", "learning-activities-for-2-year-olds": "&#127793;",
              "learning-activities-for-3-year-olds": "&#127912;", "learning-activities-for-4-and-5-year-olds": "&#9999;&#65039;", "preschool-curriculum-compared": "&#9878;&#65039;", "how-to-teach-a-3-year-old-letters": "&#128292;", "educational-toys-for-3-year-olds": "&#129528;"}
GUIDE_ORDER = ["how-to-start-preschool-at-home", "learning-activities-for-2-year-olds",
               "learning-activities-for-3-year-olds", "learning-activities-for-4-and-5-year-olds", "preschool-curriculum-compared", "how-to-teach-a-3-year-old-letters", "educational-toys-for-3-year-olds"]

def guide_card(g):
    soft = " soft" if g["slug"] == "how-to-start-preschool-at-home" else ""
    return (f'<a class="cat{soft}" href="{g["slug"]}.html"><div class="icon" aria-hidden="true">{GUIDE_ICON.get(g["slug"], "&#128214;")}</div>'
            f'<h3>{e(g["h1"])}</h3><p>{e(g["summary"])}</p></a>')

def sorted_guides():
    return sorted(GUIDES, key=lambda g: GUIDE_ORDER.index(g["slug"]) if g["slug"] in GUIDE_ORDER else 99)

def guides_index():
    cards = "".join(guide_card(g) for g in sorted_guides())
    return (f'<section class="about-intro"><div class="wrap"><div class="about-head"><p class="eyebrow">Guides</p>'
            f'<h1>Guides for learning at home</h1><p>Short, practical guides for parents of 2 to 5 year olds. Each one links to the picks that fit.</p></div>'
            f'<div class="grid starts">{cards}</div></div></section>')

PIN_IMG = {
    "learning-activities-for-2-year-olds": "01c-learning-activities-2-year-olds.png",
    "learning-activities-for-3-year-olds": "03c-learning-activities-3-year-olds.png",
    "learning-activities-for-4-and-5-year-olds": "05c-pre-k-at-home-4-5-year-olds.png",
    "how-to-start-preschool-at-home": "06c-how-to-start-preschool-at-home.png",
    "preschool-curriculum-compared": "07c-preschool-curriculum-buy-once.png",
    "how-to-teach-a-3-year-old-letters": "27c-teach-letters-6-week-plan.png",
    "educational-toys-for-3-year-olds": "29c-best-3-toys-for-3-year-olds.png",
    "curriculum": "25c-preschool-curriculum-by-faith.png",
    "toys": "08c-learning-toys-by-skill.png",
    "books": "09b-read-aloud-books.png",
    "workbooks": "10b-preschool-workbooks.png",
}
PIN_SVG = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-3.6 19.3c-.1-.8-.2-2 0-2.9l1.2-5s-.3-.6-.3-1.5c0-1.4.8-2.4 1.8-2.4.9 0 1.3.6 1.3 1.4 0 .9-.6 2.2-.9 3.4-.2 1 .5 1.9 1.6 1.9 1.9 0 3.3-2 3.3-4.9 0-2.6-1.8-4.4-4.5-4.4-3 0-4.8 2.3-4.8 4.6 0 .9.4 1.9.8 2.4.1.1.1.2.1.3l-.3 1.2c0 .2-.2.3-.4.2-1.4-.6-2.2-2.6-2.2-4.2 0-3.4 2.5-6.6 7.2-6.6 3.8 0 6.7 2.7 6.7 6.3 0 3.7-2.4 6.8-5.6 6.8-1.1 0-2.2-.6-2.5-1.3l-.7 2.6c-.2 1-.9 2.2-1.4 2.9A10 10 0 1 0 12 2z"/></svg>'

def pin_btn(slug, desc):
    img = PIN_IMG.get(slug)
    if not img or not base_url(): return ""
    q = urlencode({"url": page_url(slug), "media": base_url() + "pins/" + img, "description": desc})
    return (f'<p class="pin-save"><a class="pin-btn"{live_attr(img)} href="https://www.pinterest.com/pin/create/button/?{e(q)}" '
            f'target="_blank" rel="noopener">{PIN_SVG}Save to Pinterest</a></p>')

# Live pin pages on Pinterest, by image file. Phones open these instead (the app drops images from create links).
# Fill in as scheduled pins go live: "07c-preschool-curriculum-buy-once.png": "https://www.pinterest.com/pin/123/"
PIN_LIVE = {}

def live_attr(img):
    u = PIN_LIVE.get(img)
    return f' data-pin-page="{e(u)}"' if u else ""

PIN_EXTRA = {"preschool-curriculum-compared": ["25c-preschool-curriculum-by-faith.png"]}

def pin_url(slug, img, desc):
    q = urlencode({"url": page_url(slug), "media": base_url() + "pins/" + img, "description": desc})
    return "https://www.pinterest.com/pin/create/button/?" + q

def pin_box(g, body):
    """Pulls inline pin images out of the guide body and shows them together near the end."""
    found = re.findall(r'<p class="pin-img"><img src="pins/([^"]+)" alt="([^"]*)"[^>]*></p>', body)
    body = re.sub(r'<p class="pin-img"><img src="pins/[^"]+"[^>]*></p>', "", body)
    pins = []
    if g["slug"] in PIN_IMG: pins.append((PIN_IMG[g["slug"]], g["h1"]))
    pins += [(f, g["h1"]) for f in PIN_EXTRA.get(g["slug"], [])]
    for f, alt in found:
        c = f.replace(".png", "").split("-", 1)
        newer = f"{c[0]}c-{c[1]}.png"
        pins.append((newer if (ROOT / "static" / "pins" / newer).exists() else f, alt))
    seen, out = set(), []
    for f, alt in pins:
        if f not in seen: seen.add(f); out.append((f, alt))
    out = out[:3]
    if not out or not base_url(): return body, ""
    desc = g["h1"] + ("" if g["h1"].endswith("?") else ".") + " " + g["summary"]
    cards = "".join(f'<figure class="pin-card"><img src="pins/{e(f)}" alt="{e(alt)}" width="1000" height="1500" loading="lazy">'
                    f'<a class="pin-btn"{live_attr(f)} href="{e(pin_url(g["slug"], f, desc))}" target="_blank" rel="noopener">{PIN_SVG}Save this pin</a></figure>'
                    for f, alt in out)
    return body, (f'<div class="gbox pin-box"><h2>Pin this for later</h2><p>Save one of these to your Pinterest board so you can find this guide again.</p>'
                  f'<div class="pin-row n{len(out)}">{cards}</div></div>')

def guide_page(g):
    gbody, pinbox = pin_box(g, g["body"])
    parts = re.split(r'(?=<h2>)', gbody)
    intro, sections = parts[0], parts[1:]
    boxes = "".join(f'<div class="gbox">{sec}</div>' for sec in sections)
    callout = ('' if 'How we researched' in g['body'] else f'<div class="about-callout"><p>This guide is based on research into common early learning advice and brand information, not personal testing. Every child is different, so follow your child\'s lead.</p></div>')
    others = "".join(guide_card(o) for o in sorted_guides() if o is not g)
    return (f'<section class="about-intro"><div class="wrap"><div class="about-col guide-intro">'
            f'<p class="crumb"><a href="guides.html">Guides</a></p><p class="eyebrow">Guide</p><h1>{e(g["h1"])}</h1>{pin_btn(g["slug"], g["h1"] + ("" if g["h1"].endswith("?") else ".") + " " + g["summary"])}'
            f'<div class="about-lead">{intro}</div></div></div></section>'
            f'<section class="band"><div class="wrap"><div class="about-col guide-body">{boxes}'
            f'{pinbox}{callout}'
            f'</div></div></section>'
            f'<section><div class="wrap"><div class="about-head"><h2>More guides</h2><p>Keep going with another guide.</p></div>'
            f'<div class="grid starts three-up">{others}</div></div></section>')

ORG = lambda: {"@type": "Organization", "@id": base_url() + "#org", "name": SETTINGS["site_name"], "url": base_url(),
               "description": "Researched learning resources for children ages 2 to 5 learning at home: curriculum, learning toys, books and workbooks."}

def home_schema():
    return [{"@context": "https://schema.org", "@graph": [ORG(),
             {"@type": "WebSite", "@id": base_url() + "#site", "name": SETTINGS["site_name"], "url": base_url(), "inLanguage": "en-US",
              "publisher": {"@id": base_url() + "#org"}}]}]

def crumbs(trail):
    els = [{"@type": "ListItem", "position": 1, "name": "Home", "item": base_url()}]
    els += [{"@type": "ListItem", "position": n, "name": name, "item": page_url(s)} for n, (name, s) in enumerate(trail, 2)]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": els}

def shelf_list(slug, c):
    els = []
    for n, i in enumerate([i for i in c["items"] if i.get("url")], 1):
        els.append({"@type": "ListItem", "position": n, "name": i["name"], "url": i["url"], "description": i["why"]})
    return {"@context": "https://schema.org", "@type": "ItemList", "name": c["h1"], "description": c["description"],
            "url": page_url(slug), "numberOfItems": len(els), "itemListElement": els}

def article(g):
    return {"@context": "https://schema.org", "@type": "Article", "headline": g["h1"], "description": g["description"],
            "url": page_url(g["slug"]), "mainEntityOfPage": page_url(g["slug"]), "inLanguage": "en-US",
            "datePublished": g.get("published", "2026-12-07"), "dateModified": g.get("modified", g.get("published", "2026-12-07")),
            "image": base_url() + "og-image.png", "author": {"@type": "Organization", "name": SETTINGS["site_name"], "url": base_url()},
            "publisher": {"@type": "Organization", "name": SETTINGS["site_name"], "url": base_url()}}

def strip_tags(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()

def llms_txt(pages):
    b = base_url()
    out = [f"# {SETTINGS['site_name']}", "",
           "> A directory of researched learning resources for children ages 2 to 5 learning at home in the US: complete preschool curriculum bought once, "
           "learning toys, read aloud books and workbooks. Every pick is tagged by age with a short summary, things to know before buying, and what reviewers say "
           "in public reviews. Picks are researched from brand information and public reviews, not personally tested. Some links are affiliate links.", ""]
    out += ["## Shelves", ""]
    for slug, c in DATA.items():
        if not c.get("hidden"): out.append(f"- [{c['h1']}]({b}{slug}.html): {c['description']}")
    out += ["", "## Guides", ""]
    for g in sorted_guides(): out.append(f"- [{g['h1']}]({b}{g['slug']}.html): {g['description']}")
    for slug, c in DATA.items():
        if c.get("hidden"): continue
        out += ["", f"## {c['h1']} (picks)", ""]
        for i in c["items"]:
            out.append(f"- {i['name']} ({i['tag']}): {i['why']}")
    out += ["", "## Optional", "", f"- [About]({b}about.html): Why the site exists and how picks are chosen.",
            f"- [Affiliate disclosure]({b}disclosure.html): How affiliate links work on this site."]
    return "\n".join(out) + "\n"

def old_lastmods():
    """Keep each page's old lastmod unless its content really changed."""
    old = {}
    sm = OUT / "sitemap.xml"
    if sm.exists():
        for loc, lm in re.findall(r"<loc>([^<]+)</loc>(?:<lastmod>([^<]+)</lastmod>)?", sm.read_text()):
            old[loc] = lm
    return old

def norm(h):
    return re.sub(r"\?v=\d+", "", h)

def main():
    prev = {f.stem: norm(f.read_text()) for f in OUT.glob("*.html")} if OUT.exists() else {}
    prev_lm = old_lastmods()
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    for f in (ROOT / "static").iterdir():
        if f.is_dir(): shutil.copytree(f, OUT / f.name)
        else: shutil.copy(f, OUT / f.name)
    pages = {
        "index": page("index", "Little Learning Shelf | Hand picked learning resources for toddlers and preschoolers at home",
                      "Hand picked curriculum, learning toys, books and workbooks for toddlers and preschoolers learning at home, sorted by age.", HOME,
                      schema=home_schema()),
        "about": page("about", "About | Little Learning Shelf", "Why Little Learning Shelf exists and how picks are chosen.", ABOUT),
        "disclosure": page("disclosure", "Affiliate disclosure | Little Learning Shelf", "How affiliate links work on Little Learning Shelf.", DISCLOSURE),
    }
    pages["privacy"] = page("privacy", "Privacy policy | Little Learning Shelf", "How Little Learning Shelf handles your privacy.", PRIVACY)
    if SETTINGS["contact_email"]:
        pages["contact"] = page("contact", "Contact | Little Learning Shelf", "Get in touch with Little Learning Shelf.", contact_page())
    pages["guides"] = page("guides", "Guides for learning at home with ages 2 to 5 | Little Learning Shelf", "Short, practical guides for parents teaching toddlers and preschoolers at home.", guides_index(),
                           schema=[crumbs([("Guides", "guides")]), {"@context": "https://schema.org", "@type": "ItemList", "name": "Guides for learning at home",
                                   "itemListElement": [{"@type": "ListItem", "position": n, "name": g["h1"], "url": page_url(g["slug"])} for n, g in enumerate(sorted_guides(), 1)]}])
    for g in GUIDES:
        pages[g["slug"]] = page(g["slug"], g["title"], g["description"], guide_page(g), navkey="guides", og_type="article",
                                schema=[crumbs([("Guides", "guides"), (g["h1"], g["slug"])]), article(g)])
    for slug, c in DATA.items():
        if not c.get("hidden"): pages[slug] = category(slug, c)
    for slug, h in pages.items(): (OUT / f"{slug}.html").write_text(h)
    AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "ClaudeBot", "Claude-SearchBot", "Claude-User", "Applebot-Extended", "Bingbot"]
    if SETTINGS["noindex"]:
        robots = "User-agent: *\nDisallow: /\n"
    else:
        robots = "User-agent: *\nAllow: /\n\n# AI search and answer engines are welcome\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in AI_BOTS)
    if SETTINGS["domain"] and not SETTINGS["noindex"]:
        base = f"https://{SETTINGS['domain']}/"
        urls = ""
        for s in pages:
            loc = page_url(s)
            lm = prev_lm.get(loc) if prev.get(s) == norm(pages[s]) and prev_lm.get(loc) else TODAY
            urls += f"\n<url><loc>{loc}</loc><lastmod>{lm}</lastmod></url>"
        (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}\n</urlset>\n')
        (OUT / "llms.txt").write_text(llms_txt(pages))
        robots += f"Sitemap: {base}sitemap.xml\n"
    (OUT / "robots.txt").write_text(robots)
    (OUT / ".nojekyll").write_text("")
    if SETTINGS["domain"]: (OUT / "CNAME").write_text(SETTINGS["domain"] + "\n")
    print("built", len(pages), "pages")

if __name__ == "__main__":
    main()
