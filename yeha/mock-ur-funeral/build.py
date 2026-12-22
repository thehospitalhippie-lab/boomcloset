#!/usr/bin/env python3
"""Build Mock (ur) Funeral guide pages from yeha/mock-ur-funeral/guides/*.md.

Run from the repo root:  python3 yeha/mock-ur-funeral/build.py
Writes mock-ur-funeral/guides/<slug>/index.html, the guides index, and sitemap.xml.
"""
import html
import pathlib
import re
import sys

import markdown

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import art  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "yeha" / "mock-ur-funeral" / "guides"
OUT = ROOT / "mock-ur-funeral" / "guides"
SITE = "https://" + (ROOT / "CNAME").read_text().strip()

CSS = """
:root{--blue:#4392F1;--amber:#F5B700;--brick:#D00000;--mint:#D5F9DE;--rouge:#E87EA1;--navy:#16233B;
--bg:var(--mint);--surface:#fff;--text:#16233B;--soft:#4A566E;--line:rgba(22,35,59,.14)}
@media (prefers-color-scheme:dark){:root{--bg:#0F1A2C;--surface:#18263D;--text:#EAFBEF;--soft:#A9B8CC;--line:rgba(234,251,239,.16)}}
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--bg);color:var(--text);font:17px/1.65 'Work Sans',system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased}
.stripe{height:8px;background:linear-gradient(90deg,var(--blue) 0 25%,var(--amber) 25% 50%,var(--brick) 50% 75%,var(--rouge) 75% 100%)}
nav{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 18px;border-bottom:1px solid var(--line)}
nav a{color:inherit;text-decoration:none;font-weight:600}
.mark{font-family:'Fraunces',Georgia,serif;font-weight:900}
main{max-width:720px;margin:0 auto;padding:28px 20px 48px}
.eyebrow{font:500 .8rem 'IBM Plex Mono',monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--soft)}
h1,h2{font-family:'Fraunces',Georgia,serif;line-height:1.15}
h1{font-size:clamp(1.9rem,6vw,2.7rem);margin:.3em 0 .5em}h2{font-size:1.4rem;margin-top:1.8em}
a{color:inherit}
.card{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:18px 20px;margin:14px 0}
.card h2{margin:0 0 .3em;font-size:1.2rem}.card p{margin:0;color:var(--soft)}
.btn{display:inline-block;background:var(--amber);color:#16233B;font-weight:700;text-decoration:none;padding:12px 20px;border-radius:999px;margin-top:10px}
footer{text-align:center;color:var(--soft);font-size:.85rem;padding:24px 18px 32px}
:focus-visible{outline:3px solid var(--amber);outline-offset:3px}
.nav-r{display:flex;gap:14px;align-items:center;font-size:.92rem}
.nav-book{background:var(--amber);color:#16233B!important;border-radius:999px;padding:6px 12px}
.lead{font-size:1.08rem}
.hero-art{margin:6px 0 22px;border-radius:18px;overflow:hidden;border:2px solid var(--navy);box-shadow:6px 6px 0 var(--navy)}
.hero-art svg{display:block;width:100%;height:auto}
.hero-art svg>rect:first-child{rx:0}
@media (max-width:420px){.mark{font-size:.9rem}.nav-r{gap:10px;font-size:.85rem}}
""" + art.CSS

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{seo_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{seo_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="article">
<meta property="og:image" content="https://goldensoulcircus.org/assets/og/mock-ur-funeral.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Mock (ur) Funeral: toast, roast, prost. A living funeral from Nashville hospice nurses.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://goldensoulcircus.org/assets/og/mock-ur-funeral.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700;9..144,900&family=Work+Sans:wght@400;600;700&family=IBM+Plex+Mono:wght@500&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<div class="stripe" aria-hidden="true"></div>
<nav><a class="mark" href="/">Golden Soul Circus</a><span class="nav-r"><a href="/mock-ur-funeral/guides/">Ideas</a><a href="/mock-ur-funeral/partners/">Partners</a><a class="nav-book" href="/mock-ur-funeral/#book">Book →</a></span></nav>
<main>
{body}
</main>
<footer>Sacred and silly. Both, always. · Golden Soul Circus, Nashville, TN<br>
Mock (ur) Funeral sessions are ceremony and education, not medical care or therapy.</footer>
<div class="stripe" aria-hidden="true"></div>
</body>
</html>
"""


# Every Book link goes straight to the live Tally booking form (owner's choice, 2026-11-29).
BOOK = "https://tally.so/r/peOv9y?source=guides&amp;program=Mock%20UR%20Funeral"


def book_links(page):
    """Point any on-site #book link (nav, buttons, guide text) at the Tally form."""
    return page.replace('href="/mock-ur-funeral/#book"', f'href="{BOOK}"')


def parse(path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        sys.exit(f"{path.name}: missing front matter")
    meta = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    for key in ("title", "description", "date"):
        if not meta.get(key):
            sys.exit(f"{path.name}: front matter needs {key}")
    meta["slug"] = path.stem
    meta["body"] = m.group(2)
    return meta


def seo_title(g):
    """Search-result title: seo_title from front matter, else the title plus the brand if it fits in 60."""
    if g.get("seo_title"):
        return g["seo_title"]
    full = f"{g['title']} | Golden Soul Circus"
    return full if len(full) <= 60 else g["title"]


PARTNER = "https://tally.so/r/kbELqM?source=partners-page"


def build_partners():
    """The public 'Partner with us' page for venues, coworking spaces, planners and team-building companies."""
    body = f'''<p class="eyebrow"><a href="/mock-ur-funeral/">Mock (ur) Funeral</a> · For venues, coworking spaces &amp; planners</p>
<div class="hero-art">{art.TENT}</div>
<h1>Partner with us: the goodbye your guests will talk about for years</h1>
<p class="lead">Your members have done every networking happy hour. Your clients have seen every photo booth. A Mock (ur) Funeral
is something new: a facilitated, three-act ceremony where people say the things usually saved for a eulogy, while
everyone is still in the room to hear them. It's hosted by hospice nurses Brad and Cass Burns, and it's
equal parts sacred and silly.</p>
<p><a class="btn" href="{PARTNER}">Start a partnership</a></p>
{art.GAP}
<h2>What your people get</h2>
<div class="card"><h2>Act I · The Toast</h2><p>"Give your flowers while you live." Guests name a quality in someone they might never say out loud.</p></div>
<div class="card"><h2>Act II · The Roast</h2><p>"Hold cold feet to the fire." Honest, loving ribbing from people who know them best.</p></div>
<div class="card"><h2>Act III · The Prost</h2><p>"Rip sleeves off grief." Saying the last thing, while there's still time.</p></div>
<p>15 minutes to set up, a 45-minute show. It works in a home, at a facility or venue, or as a community workshop.
Every guest chooses how far in they go, from <b>All in</b> to <b>witness only</b>, so nobody is put on the spot.</p>

<h2>Three ways to partner</h2>
<div class="card"><h2>Host a night</h2><p>Put a member workshop or a public Mock (ur) Funeral night on your calendar. Coworking spaces, studios and venues: this one's for you.</p></div>
<div class="card"><h2>Add us to your vendor list</h2><p>When someone rents your space for a milestone birthday, retirement or send-off, we're the centerpiece you can recommend.</p></div>
<div class="card"><h2>Offer it to your clients</h2><p>Planners and team-building companies: add a 45-minute ceremony to a retreat, offsite, bachelorette weekend or birthday package.</p></div>

<h2>The events it fits</h2>
<p>Share these with your members and clients. Each guide shows how the ceremony works for that occasion.</p>
{art.occasion_cards()}

<h2>What it costs</h2>
<p><b>The Full Send-Off</b> is 90 minutes at your space for up to 30 guests, with all three acts, a closing sound bath and a
keepsake video. It's $750 for workplaces, healthcare teams and conferences, and $500 for private parties, member nights,
nonprofits and congregations. Need a room too? Weeknight group packages with the space included start at $1,500. Groups
over 30 get a custom quote.</p>
<p>Smaller private parties can choose the Mock (ur) Funeral ($250, up to 15 guests) or The Wake-Up Call ($125, up to 4
people). Families and community groups can ask about our sliding scale, and every booking includes <a href="/find-your-words/">Find Your Words</a>, a guided prep page for the host and every guest.
Full-price sessions help fund free and reduced-price sessions for families who can't pay full rate, so every event you
host helps someone else say goodbye too.</p>

<h2>One honest note</h2>
<p>This is ceremony, not therapy. Brad and Cass are your hosts for the hour, not anyone's nurses. They hold space for
saying goodbye to an old version of yourself. They don't diagnose, counsel or treat.</p>

<h2>Let's talk</h2>
<p>Tell us about your space or your clients and we'll get back to you.</p>
<p><a class="btn" href="{PARTNER}">Start a partnership</a></p>'''
    d = ROOT / "mock-ur-funeral" / "partners"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(book_links(PAGE.format(
        title="Partner with us", seo_title="Partner With Us: Mock (ur) Funeral Nashville",
        desc="For Nashville venues, coworking spaces, planners and team-building companies: host or refer a Mock (ur) Funeral, a three-act ceremony from hospice nurses.",
        url=f"{SITE}/mock-ur-funeral/partners/", css=CSS, body=body)))


def main():
    guides = sorted((parse(p) for p in SRC.glob("*.md")), key=lambda g: g["date"], reverse=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for g in guides:
        url = f"{SITE}/mock-ur-funeral/guides/{g['slug']}/"
        body = (
            f'<p class="eyebrow"><a href="/mock-ur-funeral/guides/">Mock (ur) Funeral guides</a></p>\n'
            f"<h1>{html.escape(g['title'])}</h1>\n"
            + markdown.markdown(g["body"])
            + f'\n<p><a class="btn" href="/mock-ur-funeral/#book">{html.escape(g.get("button", "Book a Mock (ur) Funeral · from $125"))}</a></p>'
            + '\n<h2>More ways to say goodbye</h2>\n' + art.occasion_cards(skip=g["slug"])
            + '\n<p><a href="/mock-ur-funeral/guides/">See all ideas &amp; guides →</a></p>\n' + art.partner_strip()
        )
        d = OUT / g["slug"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(book_links(PAGE.format(
            title=html.escape(g["title"]), seo_title=html.escape(seo_title(g)), desc=html.escape(g["description"], quote=True),
            url=url, css=CSS, body=body)))
    illustrated = {o[0] for o in art.OCCASIONS}
    more = "\n".join(
        f'<div class="card"><h2><a href="/mock-ur-funeral/guides/{g["slug"]}/">{html.escape(g["title"])}</a></h2>'
        f'<p>{html.escape(g["description"])}</p></div>' for g in guides if g["slug"] not in illustrated)
    idx_body = ('<p class="eyebrow">Mock (ur) Funeral · Ideas &amp; guides</p>\n'
                '<h1>Every goodbye deserves a send-off</h1>\n'
                '<p class="lead">Most parties end with a card everyone signed in a hurry. Yours can end with every guest '
                'saying the thing they\'d save for a eulogy, out loud, while the guest of honor is right there to hear it. '
                'Hosted by hospice nurses Brad and Cass Burns, in Nashville.</p>\n'
                + art.GAP + '\n<h2>Pick your occasion</h2>\n' + art.occasion_cards()
                + (('\n<h2>More guides</h2>\n' + more) if more else '')
                + '\n<p><a class="btn" href="/mock-ur-funeral/#book">Book a Mock (ur) Funeral · from $125</a></p>\n'
                + art.partner_strip())
    (OUT / "index.html").write_text(book_links(PAGE.format(
        title="Mock (ur) Funeral ideas &amp; guides", seo_title="Living Funeral Party Ideas | Golden Soul Circus",
        desc="Mock funeral ideas for milestone birthdays, bachelorettes, retirements and team offsites in Nashville, from the hospice nurses who host them.",
        url=f"{SITE}/mock-ur-funeral/guides/", css=CSS, body=idx_body)))

    build_partners()

    pages = sorted(p for p in ROOT.rglob("index.html")
                   if ".git" not in p.parts and "yeha" not in p.parts and "full-" not in str(p))
    urls = []
    for p in pages:
        rel = p.parent.relative_to(ROOT).as_posix()
        urls.append(f"{SITE}/" if rel == "." else f"{SITE}/{rel}/")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    print(f"built {len(guides)} guide(s), {len(urls)} sitemap urls")


if __name__ == "__main__":
    main()
