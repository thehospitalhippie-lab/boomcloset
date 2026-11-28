"""Build goldensoulcircus.org/events/ from yeha/events/events.json.

Run from anywhere:  python3 yeha/events/build.py
Writes events/index.html and events/events.ics. Past events (before today in
America/Chicago) are left off the page automatically, so a nightly rebuild keeps it current.
"""
import datetime as dt
import html
import importlib.util
import json
import pathlib
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "yeha" / "events" / "events.json"
OUT = ROOT / "events"
SITE = "https://" + (ROOT / "CNAME").read_text().strip()
TZ = ZoneInfo("America/Chicago")

SEO_TITLE = "Nashville Death Cafes, Grief Groups & Memorial Events"
SEO_DESC = ("Death Cafes, grief groups, memorials and end-of-life talks in Nashville, each checked "
            "on the organizer's own page and dated. Find a place to show up.")

TYPES = {
    "death-cafe": "Death Cafe & conversation",
    "grief-support": "Grief support",
    "remembrance": "Remembrance service",
    "vigil": "Vigil & memorial",
    "talk": "Talk, workshop & book club",
    "gsc": "Golden Soul Circus",
}

# Reuse the guide pages' look so the site stays one piece.
_spec = importlib.util.spec_from_file_location("mufbuild", ROOT / "yeha" / "mock-ur-funeral" / "build.py")
_muf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_muf)
BASE_CSS = _muf.CSS

EXTRA_CSS = """
.lede{font-size:1.1rem}
.chips{display:flex;flex-wrap:wrap;gap:.4rem;margin:1rem 0}
.chip{font:600 .8rem/1 'Work Sans',sans-serif;padding:.45rem .7rem;border:2px solid #1a1a1a;border-radius:999px;background:#fff6e6;cursor:pointer}
.chip[aria-pressed=true]{background:#1d2b53;color:#fff}
.month{margin-top:2rem}
.ev{border:2px solid #1a1a1a;border-radius:18px;padding:1rem 1.1rem;margin:1rem 0;background:#fff}
.ev h3{margin:.2rem 0 .3rem}
.when{font:500 .85rem/1.3 'IBM Plex Mono',monospace;color:#1d2b53}
.tag{display:inline-block;font:600 .72rem/1 'Work Sans',sans-serif;text-transform:uppercase;letter-spacing:.04em;background:#1aa6a6;color:#fff;border-radius:6px;padding:.3rem .45rem}
.meta{font-size:.92rem;margin:.4rem 0}
.caveat{font-size:.88rem;background:#fff6e6;border-left:4px solid #e8b23a;padding:.4rem .6rem}
.src{font-size:.82rem;color:#555}
.empty{font-style:italic}
.norms li{margin:.3rem 0}
.jump{background:#fff6e6;border:2px dashed #1d2b53;border-radius:14px;padding:.6rem .9rem;margin:1rem 0;font-size:.95rem}
.faq h3{margin-bottom:.2rem}
.jump a{color:#1d2b53;text-decoration:underline;text-underline-offset:3px;font-weight:600}
"""

FILTER_JS = """
<script>
(function(){
  var chips=document.querySelectorAll('.chip');
  chips.forEach(function(c){c.addEventListener('click',function(){
    var t=c.getAttribute('data-type');
    chips.forEach(function(x){x.setAttribute('aria-pressed',x===c?'true':'false')});
    document.querySelectorAll('[data-type-card]').forEach(function(card){
      card.hidden = !(t==='all' || card.getAttribute('data-type-card')===t);
    });
  });});
})();
</script>
"""


def today():
    return dt.datetime.now(TZ).date()


def parse_start(s):
    return dt.datetime.fromisoformat(s).replace(tzinfo=TZ)


def fmt_when(e):
    start = parse_start(e["start"])
    s = start.strftime("%A, %B %-d, %Y · %-I:%M %p").replace(":00 ", " ").replace("AM", "a.m.").replace("PM", "p.m.")
    if e.get("end"):
        end = parse_start(e["end"])
        s += " – " + end.strftime("%-I:%M %p").replace(":00 ", " ").replace("AM", "a.m.").replace("PM", "p.m.")
    return s


def esc(s):
    return html.escape(s or "", quote=True)


def card_event(e):
    bits = [f'<article class="ev" data-type-card="{esc(e["type"])}" id="{esc(e["id"])}">',
            f'<span class="tag">{esc(TYPES.get(e["type"], e["type"]))}</span>',
            f'<h3>{esc(e["title"])}</h3>',
            f'<p class="when">{esc(fmt_when(e))}</p>',
            f'<p class="meta"><b>Host:</b> {esc(e["host"])}<br><b>Where:</b> {esc(e["venue"])}'
            + (f', {esc(e["address"])}' if e.get("address") else "")
            + f'<br><b>Format:</b> {esc(e["format"])} · <b>Cost:</b> {esc(e["cost"])}</p>',
            f'<p>{esc(e["summary"])}</p>']
    if e.get("how_to_show_up"):
        bits.append(f'<p class="meta"><b>How to show up:</b> {esc(e["how_to_show_up"])}</p>')
    if e.get("caveat"):
        bits.append(f'<p class="caveat">{esc(e["caveat"])}</p>')
    bits.append(f'<p class="src">Source: <a href="{esc(e["source_url"])}" rel="noopener">{esc(e["source_title"])}</a> · checked {esc(e["checked"])}</p>')
    bits.append("</article>")
    return "\n".join(bits)


def card_series(s, kind):
    when = s.get("schedule") if kind == "series" else s.get("when")
    status = s.get("next") if kind == "series" else s.get("status")
    out = [f'<article class="ev" data-type-card="{esc(s["type"])}" id="{esc(s["id"])}">',
           f'<span class="tag">{esc(TYPES.get(s["type"], s["type"]))}</span>',
           f'<h3>{esc(s["title"])}</h3>',
           f'<p class="meta"><b>Host:</b> {esc(s["host"])}</p>',
           f'<p>{esc(when)}</p>',
           f'<p class="caveat">{esc(status)}</p>']
    if s.get("how_to_show_up"):
        out.append(f'<p class="meta"><b>How to show up:</b> {esc(s["how_to_show_up"])}</p>')
    if s.get("contact"):
        out.append(f'<p class="meta"><b>Contact:</b> {esc(s["contact"])}</p>')
    out.append(f'<p class="src">Source: <a href="{esc(s["source_url"])}" rel="noopener">{esc(s["source_title"])}</a> · checked {esc(s["checked"])}</p></article>')
    return "\n".join(out)


def faq_html(data):
    names = {x["id"]: x["title"] for x in data["events"] + data["series"] + data["annual"]}
    out = ['<h2 id="questions">Common questions</h2>']
    for f in data.get("faq", []):
        links = " · ".join(f'<a href="#{esc(i)}">{esc(names[i])}</a>' for i in f.get("links", []) if i in names)
        out.append(f'<section class="faq" id="faq-{esc(f["id"])}"><h3>{esc(f["q"])}</h3><p>{esc(f["a"])}</p>'
                   + (f'<p class="src">See: {links}</p>' if links else "") + "</section>")
    return "\n".join(out)


def faq_jsonld(data):
    if not data.get("faq"):
        return ""
    d = {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in data["faq"]]}
    return f'<script type="application/ld+json">{json.dumps(d)}</script>'


def jsonld(events):
    items = []
    for e in events:
        d = {"@context": "https://schema.org", "@type": "Event", "name": e["title"],
             "startDate": parse_start(e["start"]).isoformat(),
             "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode" if e["format"].lower().startswith("online")
             else "https://schema.org/OfflineEventAttendanceMode",
             "eventStatus": "https://schema.org/EventScheduled",
             "organizer": {"@type": "Organization", "name": e["host"]},
             "description": e["summary"], "url": e["source_url"]}
        if e.get("end"):
            d["endDate"] = parse_start(e["end"]).isoformat()
        if e.get("address"):
            d["location"] = {"@type": "Place", "name": e["venue"], "address": e["address"]}
        items.append(d)
    return "".join(f'<script type="application/ld+json">{json.dumps(i)}</script>' for i in items)


def ics(events):
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Golden Soul Circus//Nashville events//EN",
             "X-WR-CALNAME:Nashville death-positive & grief events", "X-WR-TIMEZONE:America/Chicago"]
    for e in events:
        s = parse_start(e["start"])
        en = parse_start(e["end"]) if e.get("end") else s + dt.timedelta(hours=1)
        clean = lambda t: t.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", " ")
        lines += ["BEGIN:VEVENT", f"UID:{e['id']}@goldensoulcircus.org", f"DTSTAMP:{stamp}",
                  f"DTSTART;TZID=America/Chicago:{s.strftime('%Y%m%dT%H%M%S')}",
                  f"DTEND;TZID=America/Chicago:{en.strftime('%Y%m%dT%H%M%S')}",
                  f"SUMMARY:{clean(e['title'])} ({clean(e['host'])})",
                  f"LOCATION:{clean(e['venue'] + (', ' + e['address'] if e.get('address') else ''))}",
                  f"DESCRIPTION:{clean(e['summary'] + ' Source: ' + e['source_url'])}",
                  f"URL:{e['source_url']}", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def main():
    data = json.loads(DATA.read_text())
    t = today()
    upcoming = sorted((e for e in data["events"] if parse_start(e["start"]).date() >= t), key=lambda e: e["start"])

    by_month = {}
    for e in upcoming:
        by_month.setdefault(parse_start(e["start"]).strftime("%B %Y"), []).append(e)
    if by_month:
        dated = "\n".join(f'<section class="month"><h2>{esc(m)}</h2>\n' + "\n".join(card_event(e) for e in evs) + "</section>"
                          for m, evs in by_month.items())
    else:
        dated = '<p class="empty">No dated events confirmed yet. Check the regular gatherings below, or tell us about one.</p>'

    used = sorted({x["type"] for x in data["events"] + data["series"] + data["annual"]})
    chips = ('<div class="chips" role="group" aria-label="Filter by kind"><button class="chip" data-type="all" aria-pressed="true">All</button>'
             + "".join(f'<button class="chip" data-type="{esc(k)}" aria-pressed="false">{esc(TYPES.get(k, k))}</button>' for k in used)
             + "</div>")
    form = data.get("suggest_form_url", "")
    body = f"""
<p class="eyebrow">Golden Soul Circus · Show up</p>
<h1>Death Cafes, grief groups &amp; memorials in Nashville</h1>
<p class="lede">Places to talk about death, carry grief together, and remember people, around Nashville and Middle Tennessee. Every listing is checked on the organizer's own page and dated, and past events drop off on their own.</p>
<p><a class="btn" href="/events/events.ics">Add dated events to your calendar</a> &nbsp; <a href="{esc(form)}">Suggest an event →</a></p>
<nav class="jump" aria-label="Jump to">
<p><b>Looking for:</b> <a href="#faq-death-cafe">a Death Cafe</a> · <a href="#faq-grief-groups">a free grief group</a> · <a href="#faq-holiday-grief">holiday grief events</a> · <a href="#faq-vigils">the homeless memorial</a> · <a href="#questions">all questions</a></p>
</nav>
{chips}
<h2>Coming up</h2>
{dated}
<h2>Regular gatherings</h2>
<p>These meet again and again. Their next dates aren't posted yet; tap through to the organizer.</p>
{"".join(card_series(s, "series") for s in data["series"])}
<h2>Every year, watch for</h2>
{"".join(card_series(a, "annual") for a in data["annual"])}
{faq_html(data)}
<h2>How to show up</h2>
<ul class="norms">
<li>Come as a neighbor. At vigils and memorials, no filming, costumes, branding or promotion unless the organizers invite it.</li>
<li>Grief groups often need an RSVP. Register first, and arrive a few minutes early.</li>
<li>Kids and babies: some events welcome them and some are adults-only. Ask the host.</li>
<li>Dates change. Check the organizer's page before you go.</li>
</ul>
<p class="src">Listings last checked {esc(data["updated"])}. This calendar is a free community service from <a href="/">Golden Soul Circus</a>, hospice nurses in Nashville. We aren't affiliated with the organizers listed. Ceremony and community, not therapy: if you're in crisis, call or text 988.</p>
"""
    page = _muf.PAGE.format(title=esc("Nashville death-positive & grief events"), seo_title=esc(SEO_TITLE),
                            desc=esc(SEO_DESC), url=f"{SITE}/events/", css=BASE_CSS + EXTRA_CSS, body=body)
    page = page.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">')
    page = page.replace("</head>", jsonld(upcoming) + faq_jsonld(data) + "\n</head>", 1).replace("</body>", FILTER_JS + "</body>", 1)
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(page)
    (OUT / "events.ics").write_text(ics(upcoming))
    print(f"Built /events/: {len(upcoming)} upcoming dated event(s), {len(data['series'])} regular, {len(data['annual'])} annual")


if __name__ == "__main__":
    main()
