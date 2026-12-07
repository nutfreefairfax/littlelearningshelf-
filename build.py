"""Builds the static site into ./docs from listings.json and static/.
Edit SETTINGS below, then run: python3 build.py"""
import json, html, shutil, pathlib, time
VER = time.strftime("%Y%m%d%H%M")
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse

SETTINGS = {
    "site_name": "Little Learning Shelf",
    "shop_url": "",          # curiouslittlered shop link, e.g. https://www.etsy.com/shop/...
    "amazon_tag": "",        # Amazon Associates tag, e.g. yourtag-20
    "domain": "littlelearningshelf.com",          # custom domain, e.g. littlelearningshelf.com (set after DNS is ready)
    "noindex": True,         # keep True until launch, then set False
    "year": "2026",
}

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "docs"
DATA = json.loads((ROOT / "listings.json").read_text())
NAV = [("curriculum", "Curriculum"), ("toys", "Toys"), ("books", "Books"), ("apps", "Apps"), ("printables", "Printables"), ("about", "About")]
e = html.escape

def link(url):
    if SETTINGS["amazon_tag"] and "amazon.com" in url:
        p = urlparse(url); q = dict(parse_qsl(p.query)); q["tag"] = SETTINGS["amazon_tag"]
        url = urlunparse(p._replace(query=urlencode(q)))
    return url

def page(slug, title, desc, body, filt=False):
    nav = "".join(f'<a{" class=\"active\"" if s == slug else ""} href="{s}.html">{n}</a>' for s, n in NAV)
    robots = '<meta name="robots" content="noindex">\n' if SETTINGS["noindex"] else ""
    js = f'<script src="filter.js?v={VER}" defer></script>' if filt else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{robots}<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<link rel="stylesheet" href="styles.css?v={VER}">{js}</head>
<body>
<header class="site"><div class="wrap"><a class="logo" href="index.html">Little Learning <span>Shelf</span></a>
<nav>{nav}</nav></div></header>
<main>{body}</main>
<footer><div class="wrap">&copy; {SETTINGS['year']} {SETTINGS['site_name']} &middot; <a href="disclosure.html">Affiliate disclosure</a> &middot; <a href="about.html">About</a><br>Some links on this site are affiliate links. If you buy through them, we may earn a small commission at no extra cost to you.</div></footer>
</body></html>
"""

def shop_btn(text="Visit the shop"):
    if SETTINGS["shop_url"]:
        return f'<a class="btn" href="{e(SETTINGS["shop_url"])}" target="_blank">{text}</a>'
    return '<span class="btn off">Shop link coming soon</span>'

AGES = '<div class="ages"><button class="on" data-age="all">All ages</button><button data-age="2">Age 2</button><button data-age="3">Age 3</button><button data-age="45">Age 4 to 5</button></div>'

def item(i):
    if i["url"]:
        rel = ' rel="sponsored nofollow"' if i["aff"] else ""
        btn = f'<a class="btn" href="{e(link(i["url"]))}"{rel} target="_blank">See it</a>'
    else:
        btn = '<span class="btn off">Coming soon</span>'
    return (f'<div class="item" data-ages="{i["ages"]}"><span class="tag">{e(i["tag"])}</span><h3>{e(i["name"])}</h3>'
            f'<p class="why">{e(i["why"])}</p><p class="know"><b>Good to know:</b> {e(i["know"])}</p>{btn}</div>')

def category(slug, c):
    body = f'<section><div class="wrap"><h1>{e(c["h1"])}</h1><p class="prose">{e(c["intro"])}</p>'
    if slug == "printables" and SETTINGS["shop_url"]:
        body += ('<div class="feature top"><span class="tag">Our shop</span><h2>curiouslittlered</h2>'
                 '<p>Toddler printable activities made by the mom behind this site. Letters, tracing, colors, counting and seasonal packs.</p>'
                 + shop_btn() + '</div>')
    body += AGES + '<div class="grid">' + "".join(item(i) for i in c["items"]) + "</div>"
    if c.get("pair") and SETTINGS["shop_url"]:
        body += f'<div class="feature"><h3>Pair it with a printable</h3><p>{e(c["pair"])}</p><a class="btn" href="printables.html">See printables</a></div>'
    body += "</div></section>"
    return page(slug, c["title"], c["description"], body, filt=True)

HOME = """<section class="hero"><div class="wrap">
<h1>Learning at home with a little one? <span>Start here.</span></h1>
<p class="lead">All the best choices for ages 2&nbsp;to&nbsp;5 in one place: curriculum, toys, books, apps and printables. No more hopping from site to site. Researched picks, sorted by age, with honest notes.</p>
<p><a class="btn" href="toys.html">Browse the shelves</a> &nbsp; <a class="btn ghost" href="about.html">Why this shelf exists</a></p>
</div></section>
<section><div class="wrap"><h2>Pick a shelf</h2><div class="grid three">
<a class="cat" href="curriculum.html"><div class="icon">&#128218;</div><h3>Curriculum</h3><p>Gentle, play based programs you can follow at home.</p></a>
<a class="cat" href="toys.html"><div class="icon">&#129513;</div><h3>Learning toys</h3><p>Simple toys built to last and grow with your child.</p></a>
<a class="cat" href="books.html"><div class="icon">&#128214;</div><h3>Books</h3><p>Read alouds for letters, numbers, colors and feelings.</p></a>
<a class="cat" href="apps.html"><div class="icon">&#128241;</div><h3>Apps</h3><p>The few screen time apps worth it.</p></a>
<a class="cat" href="printables.html"><div class="icon">&#9986;&#65039;</div><h3>Printables</h3><p>Print, laminate, learn. Great for busy mornings.</p></a>
<a class="cat soft" href="about.html"><div class="icon">&#127793;</div><h3>New here?</h3><p>How we pick and why this shelf exists.</p></a>
</div></div></section>
<section class="band"><div class="wrap"><h2>How things get on the shelf</h2><div class="how">
<div><span class="num">1</span><h3>Age first</h3><p>Every pick is tagged by age, so you only see what fits your child right now.</p></div>
<div><span class="num">2</span><h3>Lasts for years</h3><p>No daily deals or trendy gadgets. Only things that stay useful and in print.</p></div>
<div><span class="num">3</span><h3>Honest notes</h3><p>Each pick says what to know before you buy, based on the brand's details and real parent reviews.</p></div>
</div></div></section>
{SHOP}"""

ABOUT = """<section><div class="wrap"><div class="prose">
<h1>Why this shelf exists</h1>
<p>Little Learning Shelf is run by a stay at home mom homeschooling a toddler. Most "best of" lists for toys and curriculum are written for school age kids, so it takes hours to find what fits a 2 to 5 year old.</p>
<p>This site does that research for you. Every pick is researched using the brand's own information and age guidance, plus what parents say in public reviews, then sorted by age with honest notes on what to know before you buy. We don't claim to have personally tested every item.</p>
{SHOP}<h2>How picks are chosen</h2>
<ul><li>It has to fit a real age, not "ages 2 to 12".</li><li>It has to last. No fads and no daily deals.</li><li>If something has a known catch, the listing says so.</li></ul>
</div></div></section>"""

DISCLOSURE_T = """<section><div class="wrap"><div class="prose">
<h1>Affiliate disclosure</h1>
<p>Some links on Little Learning Shelf are affiliate links. That means if you click a link and buy something, we may earn a small commission. It never costs you anything extra.</p>
{AMAZON}<p>We only list things we believe are a good fit for young children learning at home. A commission never decides what goes on the shelf, and we list some free resources that pay us nothing.</p>
{SHOP}</div></div></section>"""
DISCLOSURE = DISCLOSURE_T.replace("{AMAZON}", "<p>As an Amazon Associate, we earn from qualifying purchases.</p>\n" if SETTINGS["amazon_tag"] else "")

HOME = HOME.replace("{SHOP}", """<section><div class="wrap"><div class="feature"><h2>Printables from curiouslittlered</h2>
<p>Toddler friendly activity pages made by the mom behind this site. Letters, tracing, colors and seasonal fun.</p>
<a class="btn" href="printables.html">See the printables</a></div></div></section>""" if SETTINGS["shop_url"] else "")
ABOUT = ABOUT.replace("{SHOP}", "<p>I also make toddler printables at <b>curiouslittlered</b>. You will see them paired with the picks on this site.</p>\n" if SETTINGS["shop_url"] else "")
DISCLOSURE = DISCLOSURE.replace("{SHOP}", "<p>curiouslittlered is our own printable shop. When you buy from it, you are supporting this site directly.</p>\n" if SETTINGS["shop_url"] else "")

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    for f in (ROOT / "static").iterdir(): shutil.copy(f, OUT / f.name)
    pages = {
        "index": page("index", "Little Learning Shelf | Hand picked learning resources for toddlers and preschoolers at home",
                      "Hand picked curriculum, learning toys, books, apps and printables for toddlers and preschoolers learning at home, sorted by age.", HOME),
        "about": page("about", "About | Little Learning Shelf", "Why Little Learning Shelf exists and how picks are chosen.", ABOUT),
        "disclosure": page("disclosure", "Affiliate disclosure | Little Learning Shelf", "How affiliate links work on Little Learning Shelf.", DISCLOSURE),
    }
    for slug, c in DATA.items(): pages[slug] = category(slug, c)
    for slug, h in pages.items(): (OUT / f"{slug}.html").write_text(h)
    robots = "User-agent: *\nDisallow: /\n" if SETTINGS["noindex"] else "User-agent: *\nAllow: /\n"
    (OUT / "robots.txt").write_text(robots)
    (OUT / ".nojekyll").write_text("")
    if SETTINGS["domain"]: (OUT / "CNAME").write_text(SETTINGS["domain"] + "\n")
    print("built", len(pages), "pages")

if __name__ == "__main__":
    main()
