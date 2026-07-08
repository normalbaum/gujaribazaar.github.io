#!/usr/bin/env python3
"""Static site generator for gujaribazaar.org.
Reads content/ (front-mattered Markdown/HTML), writes _site/.
Run: python3 build.py    Requires: pip install markdown
"""
import os, re, shutil, glob, html, datetime
import markdown

SITE = "https://gujaribazaar.org"
SITE_NAME = "Gujari Bazaar"
TAGLINE = "A people's market in Ahmedabad"
OG_IMG = SITE + "/media/site/og-gujari-bazaar.jpg"
OUT = "_site"
TODAY = datetime.date.today().isoformat()

SECTION_ORDER = ["Current Situation", "History", "Operations", "Threats", "Community Response"]
SECTION_SLUG = {"Current Situation": "current-situation", "History": "history",
                "Operations": "operations", "Threats": "threats",
                "Community Response": "community-response"}
GUJ_NUM = {"Current Situation": "\u0AE7", "History": "\u0AE8", "Operations": "\u0AE9",
           "Threats": "\u0AEA", "Community Response": "\u0AEB"}

MD = markdown.Markdown(extensions=["md_in_html"])

def fm(path):
    raw = open(path, encoding="utf8").read()
    m = re.match(r"---\n(.*?)\n---\n?(.*)$", raw, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"')
    return meta, m.group(2).strip()

def render_md(body):
    MD.reset()
    return MD.convert(body)

def desc_from(body, fallback=""):
    text = re.sub(r"<[^>]+>", " ", body)
    text = html.unescape(re.sub(r"\s+", " ", text)).strip()
    if not text:
        return fallback
    return (text[:152] + "\u2026") if len(text) > 155 else text

def esc(s):
    return html.escape(s, quote=True)

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Anek+Latin:wght@400;500;600;800'
         '&family=Anek+Gujarati:wght@700;800'
         '&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap" rel="stylesheet">')

LEGACY_REDIRECT_JS = """<script>
(function(){var m=location.search.match(/[?&](?:page_id|p)=(\\d+)/);if(!m)return;
var map={"9":"people","11":"planning","13":"battle","20":"convergence","22":"democratic","24":"community","26":"organization","28":"goods","30":"methods","32":"threatened","34":"markets","36":"heritage","38":"action","40":"participatory","42":"international","44":"response","75":"current-situation","77":"history","79":"operations","81":"community-response","83":"threats","270":"time-line","409":"write-a-letter","412":"organize-an-exhibition","414":"press","416":"documents","435":"lives-livelihood-and-community","545":"contact","812":"news","818":"news"};
var s=map[m[1]];if(s)location.replace("/"+s+"/");})();
</script>"""

def nav_html(current=""):
    items = [(f"/{SECTION_SLUG[s]}/", s) for s in SECTION_ORDER]
    items += [("/time-line/", "Time Line"),
              ("/lives-livelihood-and-community/", "Lives"),
              ("/news/", "Updates"), ("/contact/", "Contact")]
    out = []
    for href, label in items:
        cur = ' aria-current="page"' if href == current else ""
        out.append(f'<a href="{href}"{cur}>{label}</a>')
    return '<nav class="topnav" aria-label="Primary">' + "".join(out) + "</nav>"

def act_bar():
    items = [("/write-a-letter/", "Write a Letter"), ("/organize-an-exhibition/", "Organize an Exhibition"),
             ("/press/", "Press"), ("/documents/", "Documents")]
    return ('<nav class="actbar ui" aria-label="Take part">' +
            "".join(f'<a href="{h}">{t}</a>' for h, t in items) + "</nav>")

def shell(title, description, path, body, current="", ldjson="", extra_head=""):
    canonical = SITE + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{OG_IMG}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#3A2E28">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="/css/site.css">
{ldjson}{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="sitehead">
<div class="topbar">
  <a class="wordmark ui" href="/">GUJARI <span>BAZAAR</span></a>
  {act_bar()}
</div>
<div class="navrow">
  {nav_html(current)}
  <div class="sunday ui">The market gathers <b>every Sunday</b> \u00b7 Sabarmati riverbed, Ahmedabad</div>
</div>
</header>
<main id="main">
{body}
</main>
<p class="langs ui">Read in <b>English</b> \u00b7 \u0a97\u0ac1\u0a9c\u0ab0\u0abe\u0aa4\u0ac0 <i>(coming)</i> \u00b7 \u0939\u093f\u0928\u094d\u0926\u0940 <i>(coming)</i></p>
<footer>
  <div class="footgrid">
    <div>{SITE_NAME} \u00b7 {TAGLINE}<br>\u00a9 Ahmedabad Gujari Association, a Registered Trust</div>
    <nav class="footnav" aria-label="Sections">{footer_nav()}</nav>
    <div>Photographs by Navdeep Mathur, Prachi Chaudhari,<br>Vineet Diwadkar, Dia and collaborators</div>
  </div>
</footer>
</body>
</html>"""

def footer_nav():
    links = [(f"/{SECTION_SLUG[s]}/", s) for s in SECTION_ORDER]
    links += [("/time-line/", "Timeline"), ("/news/", "News"), ("/write-a-letter/", "Write a letter"),
              ("/organize-an-exhibition/", "Organize an exhibition"), ("/press/", "Press"),
              ("/documents/", "Documents"), ("/contact/", "Contact")]
    return "".join(f'<a href="{h}">{esc(t)}</a>' for h, t in links)

def crumbs(items):
    parts, ld = [], []
    for i, (href, label) in enumerate(items, 1):
        parts.append(f'<a href="{href}">{esc(label)}</a>' if href else esc(label))
        ld.append({"@type": "ListItem", "position": i, "name": label,
                   **({"item": SITE + href} if href else {})})
    import json
    ldjson = ('<script type="application/ld+json">' +
              json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                          "itemListElement": ld}) + "</script>")
    return '<p class="crumbs ui">' + " \u203a ".join(parts) + "</p>", ldjson

def write(path, content):
    full = os.path.join(OUT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf8").write(content)

def load_all():
    pages, sections, events, news = {}, {}, [], []
    for f in glob.glob("content/pages/*.md"):
        meta, body = fm(f)
        meta["slug"] = os.path.basename(f)[:-3]
        meta["body"] = body
        pages[meta["slug"]] = meta
    for f in glob.glob("content/sections/*.md"):
        meta, body = fm(f)
        meta["slug"] = os.path.basename(f)[:-3]
        sections[meta["slug"]] = meta
    for f in sorted(glob.glob("content/timeline/*.md")):
        meta, body = fm(f)
        meta["body"] = body
        events.append(meta)
    for f in sorted(glob.glob("content/news/*.md"), reverse=True):
        meta, body = fm(f)
        meta["body"] = body
        news.append(meta)
    return pages, sections, events, news

def section_children(pages, section):
    kids = [p for p in pages.values() if p.get("section") == section and p["slug"] != SECTION_SLUG.get(section)]
    return sorted(kids, key=lambda p: int(p.get("order", 99)))

def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree("static", OUT)
    os.rename(os.path.join(OUT, "css"), os.path.join(OUT, "css")) if os.path.isdir(os.path.join(OUT, "css")) else None
    pages, sections, events, news = load_all()
    urls = []

    # favicon
    write("/favicon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
          '<rect width="32" height="32" fill="#8E2F3C"/>'
          '<text x="16" y="23" font-family="sans-serif" font-size="19" font-weight="800" '
          'fill="#FAF6EE" text-anchor="middle">\u0A97</text></svg>')

    # ---- Home ----
    import json
    ld = ('<script type="application/ld+json">' + json.dumps([
        {"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME,
         "url": SITE, "description": TAGLINE},
        {"@context": "https://schema.org", "@type": "Organization",
         "name": "Ahmedabad Gujari Association", "url": SITE,
         "location": {"@type": "Place", "address": {"@type": "PostalAddress",
                      "addressLocality": "Ahmedabad", "addressRegion": "Gujarat",
                      "addressCountry": "IN"}}}]) + "</script>")
    updates_list = "".join(f"<p>{esc(n['title'])}</p>" for n in news[:3]) or "<p>News and updates.</p>"
    tiles = ""
    for s in SECTION_ORDER:
        sec = sections[SECTION_SLUG[s]]
        tiles += (f'<a class="tile" href="/{SECTION_SLUG[s]}/"><span class="guj" aria-hidden="true">{GUJ_NUM[s]}</span>'
                  f'<h3>{esc(s)}</h3><p>{esc(sec.get("description",""))}</p></a>')
    home_body = f"""
<header class="hero">
  <img src="/media/site/hero-market-sunday.jpg" alt="The Gujari Bazaar in session: traders' stalls and crowds in Ahmedabad" width="1024" height="685" fetchpriority="high">
  <div class="veil"></div>
  <div class="inner">
    <span class="est ui">A people's market \u00b7 est. c. 1414</span>
    <h1>Six hundred years of Sunday.</h1>
    <p>Ahmedabad's Gujari Bazaar is a trader-organized market, democratically governed by the member-elected Ahmedabad Gujari Association: Hindu and Muslim traders side by side, two in five of them women. It is an invaluable part of the city's living heritage. And it is under threat.</p>
  </div>
</header>
<section>
  <div class="prose">
    <p class="eyebrow">About the bazaar</p>
    <h2>Older than the city's gates, run by its people.</h2>
    <p class="lede">Every Sunday since the era of Ahmed Shah, traders have spread their cloth on the riverbed and laid out their goods: tools, brass, books, textiles, furniture, the useful second lives of things. What looks like a flea market is a self-governing institution, a hereditary economy, and a commons.</p>
  </div>
</section>
<section class="story" aria-label="The story of the bazaar">
  <div class="wide">
    <p class="eyebrow">The story, in five parts</p>
    <h2>Follow the market's story.</h2>
    <div class="cloth">{tiles}</div>
  </div>
</section>
<section aria-label="From the site">
  <div class="wide panels3">
    <a class="panel" href="/news/"><h3>Updates</h3>{updates_list}</a>
    <a class="panel" href="/time-line/"><h3>Timeline of a Heritage Bazaar</h3><p>Experience a timeline of events surrounding the bazaar.</p></a>
    <a class="panel" href="/lives-livelihood-and-community/"><h3>Lives, Livelihood and Community</h3><p>Find out more about the life of the people behind the bazaar. Three short films made with the traders.</p></a>
  </div>
</section>
<section class="act">
  <div class="wide">
    <p class="eyebrow">Take part</p>
    <h2>The market survives when people act.</h2>
    <div class="actgrid ui">
      <a class="actbtn" href="/write-a-letter/">Write a letter</a>
      <a class="actbtn" href="/organize-an-exhibition/">Organize an exhibition</a>
      <a class="actbtn" href="/press/">Press</a>
      <a class="actbtn" href="/documents/">Documents</a>
    </div>
  </div>
</section>"""
    write("/index.html", shell(f"{SITE_NAME} \u2014 {TAGLINE}",
          "Ahmedabad's Gujari Bazaar: a 600-year-old trader-organized Sunday market on the Sabarmati riverbed, its history, community, and the fight for its survival.",
          "/", home_body, current="/", ldjson=ld,
          extra_head=LEGACY_REDIRECT_JS).replace("<main id=\"main\">\n\n<header", "<main id=\"main\">\n<header"))
    urls.append("/")

    # ---- Section landing pages ----
    for s in SECTION_ORDER:
        slug = SECTION_SLUG[s]
        sec = sections[slug]
        page = pages.get(slug, {})
        intro = render_md(page.get("body", "")) if page.get("body") else ""
        kids = section_children(pages, s)
        cards = "".join(
            f'<a class="card" href="/{k["slug"]}/"><h3>{esc(k["title"])}</h3>'
            f'<p>{esc(desc_from(k["body"], ""))[:130]}</p><span class="go">Read \u2192</span></a>'
            for k in kids)
        c, cld = crumbs([("/", "Home"), (None, s)])
        num_pos = SECTION_ORDER.index(s)
        pn = ""
        prev_s = SECTION_ORDER[num_pos - 1] if num_pos > 0 else None
        next_s = SECTION_ORDER[num_pos + 1] if num_pos < 4 else None
        pn = '<div class="pnav">'
        pn += f'<a href="/{SECTION_SLUG[prev_s]}/">\u2190 {esc(prev_s)}</a>' if prev_s else "<span></span>"
        pn += f'<a href="/{SECTION_SLUG[next_s]}/">{esc(next_s)} \u2192</a>' if next_s else "<span></span>"
        pn += "</div>"
        body = f"""<div class="pagebody"><div class="prose">{c}
<p class="eyebrow">Part {num_pos+1} of 5 \u00b7 <span class="guj-inline" aria-hidden="true">{GUJ_NUM[s]}</span></p>
<h1 class="pagetitle">{esc(s)}</h1>
<p class="lede">{esc(sec.get("description",""))}</p>
{intro}
</div>
<div class="childcards">{cards}</div>
<div class="prose">{pn}</div>
</div>"""
        write(f"/{slug}/index.html", shell(f"{s} | {SITE_NAME}",
              sec.get("description", ""), f"/{slug}/", body, ldjson=cld))
        urls.append(f"/{slug}/")

    # ---- Content pages ----
    ACT = {"write-a-letter", "organize-an-exhibition", "press", "documents"}
    for slug, p in pages.items():
        if slug in SECTION_SLUG.values():
            continue
        sec = p.get("section", "")
        body_html = render_md(p["body"]) if p["body"] else \
            "<p><em>This page is being prepared. Content will be added by the Ahmedabad Gujari Association and collaborators.</em></p>"
        if sec in SECTION_ORDER:
            c, cld = crumbs([("/", "Home"), (f"/{SECTION_SLUG[sec]}/", sec), (None, p["title"])])
            eyebrow = f'<p class="eyebrow"><a href="/{SECTION_SLUG[sec]}/">{esc(sec)}</a></p>'
            kids = section_children(pages, sec)
            idx = [k["slug"] for k in kids].index(slug)
            prev = kids[idx - 1] if idx > 0 else None
            nxt = kids[idx + 1] if idx < len(kids) - 1 else None
            pn = '<div class="pnav">'
            pn += f'<a href="/{prev["slug"]}/">\u2190 {esc(prev["title"])}</a>' if prev else "<span></span>"
            pn += f'<a href="/{nxt["slug"]}/">{esc(nxt["title"])} \u2192</a>' if nxt else "<span></span>"
            pn += "</div>"
        else:
            c, cld = crumbs([("/", "Home"), (None, p["title"])])
            eyebrow = f'<p class="eyebrow">{esc("Take part" if slug in ACT else SITE_NAME)}</p>'
            pn = ""
        body = f"""<div class="pagebody"><div class="prose">{c}{eyebrow}
<h1 class="pagetitle">{esc(p["title"])}</h1>
{body_html}
<p class="updated">Part of the Gujari Bazaar record \u00b7 originally published 2011\u20132013 \u00b7 site restored 2026</p>
{pn}
</div></div>"""
        d = desc_from(p["body"], f"{p['title']} \u2014 {TAGLINE}.")
        write(f"/{slug}/index.html", shell(f"{p['title']} | {SITE_NAME}", d, f"/{slug}/", body, ldjson=cld))
        urls.append(f"/{slug}/")

    # ---- Timeline (overrides the legacy time-line page) ----
    ev_html, last_label = "", None
    for e in events:
        if e["label"] != last_label:
            ev_html += f'<span class="yr ui">{esc(e["label"])}</span>'
            last_label = e["label"]
        ev_html += f'<div class="ev"><h3>{esc(e["title"])}</h3><p>{esc(e["body"])}</p></div>'
    c, cld = crumbs([("/", "Home"), (None, "Timeline")])
    body = f"""<div class="pagebody"><div class="prose">{c}
<p class="eyebrow">Timeline of a heritage bazaar</p>
<h1 class="pagetitle">Events around the market, year by year.</h1>
<p>Historical, press and legal events surrounding the Gujari Bazaar. New events are added by the Ahmedabad Gujari Association and collaborators.</p>
</div>
<div class="tl">{ev_html}</div>
</div>"""
    write("/time-line/index.html", shell(f"Timeline | {SITE_NAME}",
          "Events around the Gujari Bazaar, year by year: six centuries of the market, the riverfront development, and the community's response.",
          "/time-line/", body, current="/time-line/", ldjson=cld))

    # ---- News ----
    arts = ""
    for n in news:
        arts += (f'<article><time datetime="{n["date"]}">{n["date"]}</time>'
                 f'<h2 style="font-size:24px;margin:6px 0 10px">{esc(n["title"])}</h2>'
                 f'{render_md(n["body"])}</article>')
    c, cld = crumbs([("/", "Home"), (None, "News")])
    body = f"""<div class="pagebody"><div class="prose">{c}
<p class="eyebrow">Updates</p>
<h1 class="pagetitle">News</h1>
<div class="newslist">{arts}</div>
</div></div>"""
    write("/news/index.html", shell(f"News | {SITE_NAME}",
          "Updates and recovered news items about the Gujari Bazaar.", "/news/", body,
          current="/news/", ldjson=cld))
    urls += ["/time-line/", "/news/"]

    # ---- 404 with legacy redirect ----
    body = """<div class="pagebody"><div class="prose">
<h1 class="pagetitle">Page not found</h1>
<p>The page you were looking for is not here. Start from the <a href="/">homepage</a> or open the <a href="/time-line/">timeline</a>.</p>
</div></div>"""
    write("/404.html", shell(f"Page not found | {SITE_NAME}", "Page not found.",
          "/404.html", body, extra_head=LEGACY_REDIRECT_JS))

    # ---- robots + sitemap ----
    write("/robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in sorted(set(urls)):
        sm.append(f"<url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>")
    sm.append("</urlset>")
    write("/sitemap.xml", "\n".join(sm))

    print(f"Built {len(set(urls))+3} documents into {OUT}/")

if __name__ == "__main__":
    build()
