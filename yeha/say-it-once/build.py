#!/usr/bin/env python3
"""Build Say It Once state guides.

Run from the repo root:  python3 yeha/say-it-once/build.py
Reads yeha/say-it-once/config.json, states/<CODE>.json and guides/<slug>.md.
Writes say-it-once/advance-directive/<slug>/index.html for every state whose rules
file has status "verified", the hub at say-it-once/advance-directive/, and sitemap.xml.

A guide whose state is not "verified" is NOT built, and any old copy of it is removed,
so an unchecked state can never be live. The legal rules on each page come only from
the state's JSON file (the {{ rules }} marker), never from the guide's prose.
"""
import datetime as dt
import html
import json
import pathlib
import re
import shutil
import sys

import markdown

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = ROOT / "yeha" / "say-it-once"
OUT = ROOT / "say-it-once" / "advance-directive"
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
.checked{background:var(--surface);border:1px solid var(--line);border-left:6px solid var(--amber);border-radius:14px;padding:12px 16px;font-size:.92rem;color:var(--soft)}
dl.rules{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:6px 20px;margin:14px 0}
dl.rules dt{font-weight:700;margin-top:14px}dl.rules dd{margin:2px 0 12px}
dl.rules .src{font-size:.82rem;color:var(--soft)}
.card{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:18px 20px;margin:14px 0}
.card h2{margin:0 0 .3em;font-size:1.2rem}.card p{margin:0;color:var(--soft)}
.btn{display:inline-block;background:var(--amber);color:#16233B;font-weight:700;text-decoration:none;padding:12px 20px;border-radius:999px;margin-top:10px}
.sources{font-size:.9rem}
footer{text-align:center;color:var(--soft);font-size:.85rem;padding:24px 18px 32px}
:focus-visible{outline:3px solid var(--amber);outline-offset:3px}
"""

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{seo_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico">
<meta property="og:title" content="{seo_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="article">
<meta property="og:image" content="https://goldensoulcircus.org/assets/og/advance-directive.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Say It Once: your state's free advance directive, in plain words.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://goldensoulcircus.org/assets/og/advance-directive.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700;9..144,900&family=Work+Sans:wght@400;600;700&family=IBM+Plex+Mono:wght@500&display=swap" rel="stylesheet">
<style>{css}</style>
</head>
<body>
<div class="stripe" aria-hidden="true"></div>
<nav><a class="mark" href="/">Golden Soul Circus</a><a href="{waitlist}">Say It Once →</a></nav>
<main>
{body}
</main>
<footer>Sacred and silly. Both, always. · Golden Soul Circus, Nashville, TN<br>
Plain-language help with your state's official forms. Not legal or medical advice.</footer>
<div class="stripe" aria-hidden="true"></div>
</body>
</html>
"""


def load_json(path):
    return json.loads(path.read_text())


def parse_guide(path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        sys.exit(f"{path.name}: missing front matter")
    meta = {k.strip(): v.strip() for k, v in
            (line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)}
    meta["slug"] = path.stem
    meta["body"] = m.group(2)
    return meta


def long_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def cta_url(cfg, code):
    """The app once it's live (Micaiah sets app_url), else the waitlist. Tagged so signups can be traced to the page."""
    base = cfg.get("app_url") or cfg["waitlist_url"]
    tag = f"utm_source=state-guide&utm_medium=yeha&utm_campaign={code.lower()}"
    anchor = "" if cfg.get("app_url") else "#join"
    return f"{base}{'&' if '?' in base else '?'}{tag}{anchor}"


def rules_html(state):
    srcs = state["sources"]
    out = ['<dl class="rules">']
    for f in state["facts"]:
        s = srcs[f["source"]]
        out.append(f"<dt>{html.escape(f['label'])}</dt><dd>{html.escape(f['text'])} "
                   f'<span class="src">(<a href="{html.escape(s["url"], quote=True)}">source</a>)</span></dd>')
    out.append("</dl>")
    return "\n".join(out)


def sources_html(state):
    items = "".join(f'<li><a href="{html.escape(s["url"], quote=True)}">{html.escape(s["title"])}</a>'
                    f' (read {long_date(s["read"])})</li>' for s in state["sources"].values())
    return f'<h2>Sources</h2>\n<ul class="sources">{items}</ul>'


def main():
    cfg = load_json(HERE / "config.json")
    built, skipped = [], []
    OUT.mkdir(parents=True, exist_ok=True)
    for path in sorted((HERE / "guides").glob("*.md")):
        g = parse_guide(path)
        code = g.get("state", "")
        info = cfg["states"].get(code)
        state_file = HERE / "states" / f"{code}.json"
        target = OUT / g["slug"]
        state = load_json(state_file) if state_file.exists() else None
        passed = (state or {}).get("verified", {}).get("independent_check", {}).get("result") == "pass"
        if not info or not state or state.get("status") != "verified" or not passed or info["slug"] != g["slug"]:
            skipped.append(g["slug"])
            if target.exists():
                shutil.rmtree(target)  # never leave an unverified state live
            continue
        name = info["name"]
        url = f"{SITE}/say-it-once/advance-directive/{g['slug']}/"
        cta = cta_url(cfg, code)
        body_md = (g["body"].replace("{{ form_url }}", state["form"]["url"])
                   .replace("{{ waitlist_url }}", cta))
        body = markdown.markdown(body_md).replace("<p>{{ rules }}</p>", rules_html(state))
        checked = (f'<p class="checked">Checked against official {html.escape(name)} sources on '
                   f'{long_date(state["verified"]["date"])}. If something here looks out of date, '
                   f'trust the state\'s own page and <a href="mailto:thehospitalhippie@gmail.com">tell us</a>.</p>')
        page_body = (f'<p class="eyebrow"><a href="/say-it-once/advance-directive/">Advance directives by state</a></p>\n'
                     f"<h1>{html.escape(g['title'])}</h1>\n{checked}\n{body}\n{sources_html(state)}\n"
                     f'<p><a class="btn" href="{html.escape(cta, quote=True)}">'
                     f'{"Open Say It Once" if cfg.get("app_url") else "Join the Say It Once waitlist"}</a></p>')
        target.mkdir(exist_ok=True)
        (target / "index.html").write_text(PAGE.format(
            seo_title=html.escape(g.get("seo_title") or g["title"]), desc=html.escape(g["description"], quote=True),
            url=url, css=CSS, body=page_body, waitlist=html.escape(cta, quote=True)))
        built.append((code, name, g))

    # Hub: live states first, then the queue as "coming".
    live = {c for c, _, _ in built}
    cards = "\n".join(
        f'<div class="card"><h2><a href="/say-it-once/advance-directive/{g["slug"]}/">{html.escape(n)}</a></h2>'
        f'<p>{html.escape(g["description"])}</p></div>' for c, n, g in built)
    coming = [cfg["states"][c]["name"] for c in cfg["queue"] if c not in live and c in cfg["states"]]
    coming_txt = ", ".join(coming[:6]) + (f", and {len(coming) - 6} more states" if len(coming) > 6 else "")
    coming_html = (f"<p>Coming next: {html.escape(coming_txt)}. We publish a state only after "
                   "checking its rules against that state's own official pages.</p>") if coming else ""
    hub_body = ('<p class="eyebrow">Say It Once · Golden Soul Circus</p>\n'
                "<h1>How to make an advance directive, free, state by state</h1>\n"
                "<p>Every state has its own form and its own signing rules. These guides walk you through yours "
                "in plain words, using only your state's official pages, with the date we last checked them.</p>\n"
                + cards + "\n" + coming_html +
                f'\n<p><a class="btn" href="{html.escape(cfg["waitlist_url"], quote=True)}#join">Join the Say It Once waitlist</a></p>'
                "\n<p><small>Not legal or medical advice.</small></p>")
    (OUT / "index.html").write_text(PAGE.format(
        seo_title="Free Advance Directive Forms by State | Say It Once",
        desc="Plain-language, state-by-state guides to making a free advance directive with your state's official form, checked against official sources.",
        url=f"{SITE}/say-it-once/advance-directive/", css=CSS, body=hub_body,
        waitlist=html.escape(cfg["waitlist_url"], quote=True)))

    # Sitemap (same rule as yeha/mock-ur-funeral/build.py, so either build keeps it whole).
    pages = sorted(p for p in ROOT.rglob("index.html")
                   if ".git" not in p.parts and "yeha" not in p.parts and "full-" not in str(p))
    urls = []
    for p in pages:
        rel = p.parent.relative_to(ROOT).as_posix()
        urls.append(f"{SITE}/" if rel == "." else f"{SITE}/{rel}/")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    print(f"built {len(built)} state guide(s): {', '.join(c for c, _, _ in built) or 'none'}"
          + (f"; NOT built (not verified): {', '.join(skipped)}" if skipped else "")
          + f"; {len(urls)} sitemap urls")


if __name__ == "__main__":
    main()
