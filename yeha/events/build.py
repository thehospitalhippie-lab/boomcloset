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
import re
import urllib.parse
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
:root{--card:#fff;--ink-btn:#16233B;--chip-bg:#fff6e6;--chip-on:#1d2b53;--chip-on-text:#fff;--note:#fff6e6;--note-edge:#e8b23a;
--accent:#1d2b53;--tag:#0f7f7f;--border:#16233B;--today:#F5B700;--cell:#fff;--cell-out:rgba(22,35,59,.04)}
@media (prefers-color-scheme:dark){:root{--card:#18263D;--chip-bg:#1f3050;--chip-on:#F5B700;--chip-on-text:#16233B;--note:#2a2a1c;--note-edge:#F5B700;
--accent:#9cc7ff;--tag:#1aa6a6;--border:rgba(234,251,239,.35);--cell:#18263D;--cell-out:rgba(234,251,239,.03)}}
.lede{font-size:1.1rem}
.chips{display:flex;flex-wrap:wrap;gap:.4rem;margin:1rem 0}
.chip{font:600 .8rem/1 'Work Sans',sans-serif;padding:.5rem .75rem;border:2px solid var(--border);border-radius:999px;background:var(--chip-bg);color:var(--text);cursor:pointer}
.chip[aria-pressed=true]{background:var(--chip-on);color:var(--chip-on-text);border-color:var(--chip-on)}
.month{margin-top:2rem}
.ev{border:2px solid var(--border);border-radius:18px;padding:1rem 1.1rem;margin:1rem 0;background:var(--card);color:var(--text)}
.ev h3{margin:.2rem 0 .3rem}
.when{font:500 .85rem/1.3 'IBM Plex Mono',monospace;color:var(--accent)}
.tag{display:inline-block;font:600 .72rem/1 'Work Sans',sans-serif;text-transform:uppercase;letter-spacing:.04em;background:var(--tag);color:#fff;border-radius:6px;padding:.3rem .45rem}
.meta{font-size:.92rem;margin:.4rem 0}
.caveat{font-size:.88rem;background:var(--note);color:var(--text);border-left:4px solid var(--note-edge);padding:.4rem .6rem}
.src{font-size:.82rem;color:var(--soft)}
.src a,.ev a{color:var(--accent)}
.empty{font-style:italic}
.norms li{margin:.3rem 0}
.jump{background:var(--note);border:2px dashed var(--accent);border-radius:14px;padding:.6rem .9rem;margin:1rem 0;font-size:.95rem;display:block}
.faq h3{margin-bottom:.2rem}
.jump a{color:var(--accent);text-decoration:underline;text-underline-offset:3px;font-weight:600}
.views{display:inline-flex;border:2px solid var(--border);border-radius:999px;overflow:hidden;margin:.4rem 0 0}
.views button{font:600 .9rem/1 'Work Sans',sans-serif;padding:.6rem 1.1rem;border:0;background:var(--chip-bg);color:var(--text);cursor:pointer}
.views button[aria-pressed=true]{background:var(--chip-on);color:var(--chip-on-text)}
.cal-head{display:flex;align-items:center;justify-content:space-between;gap:.5rem;margin:1.2rem 0 .6rem}
.cal-head h3{margin:0;font-family:'Fraunces',Georgia,serif;font-size:1.3rem}
.cal-nav{font:700 1.1rem/1 'Work Sans',sans-serif;width:44px;height:44px;border-radius:50%;border:2px solid var(--border);background:var(--card);color:var(--text);cursor:pointer}
.cal-nav:disabled{opacity:.3;cursor:default}
.cal{width:100%;border-collapse:separate;border-spacing:3px;table-layout:fixed}
.cal th{font:500 .72rem 'IBM Plex Mono',monospace;text-transform:uppercase;color:var(--soft);padding:.2rem 0}
.cal td{vertical-align:top;background:var(--cell);border:1px solid var(--line);border-radius:8px;height:5.2rem;padding:.25rem .3rem;font-size:.78rem;overflow:hidden}
.cal td.out{background:var(--cell-out);border-color:transparent}
.cal td.past .d{opacity:.45}
.cal .d{display:block;font:500 .78rem 'IBM Plex Mono',monospace;color:var(--soft)}
.cal td.today{outline:3px solid var(--today);outline-offset:-3px}
.cal td.today .d{color:var(--text);font-weight:700}
.cal a.ce{display:block;margin-top:.2rem;padding:.15rem .3rem;border-radius:5px;background:var(--tag);color:#fff;text-decoration:none;line-height:1.25;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.cal a.ce b{display:block;font-weight:700}
.agenda{list-style:none;padding:0;margin:.8rem 0}
.agenda li{display:flex;gap:.8rem;align-items:baseline;padding:.6rem 0;border-bottom:1px solid var(--line)}
.agenda .ad{font:500 .85rem 'IBM Plex Mono',monospace;color:var(--accent);min-width:5.5rem}
.agenda a{color:var(--text);font-weight:600}
.cal-note{font-size:.88rem;color:var(--soft)}
@media (max-width:560px){.cal td{height:3.2rem;padding:.2rem}.cal a.ce{font-size:0;display:block;height:8px;width:8px;padding:0;border-radius:50%;margin:.25rem auto 0}}
[hidden]{display:none!important}
"""

FILTER_JS = """
<script>
(function(){
  var chips=document.querySelectorAll('.chip'), cur='all';
  function apply(){
    document.querySelectorAll('[data-type-card]').forEach(function(el){
      el.hidden = !(cur==='all' || el.getAttribute('data-type-card')===cur);
    });
  }
  chips.forEach(function(c){c.addEventListener('click',function(){
    cur=c.getAttribute('data-type');
    chips.forEach(function(x){x.setAttribute('aria-pressed',x===c?'true':'false')});
    apply();
  });});
  // List / Month toggle
  var vb=document.querySelectorAll('.views button'), list=document.getElementById('list-view'), cal=document.getElementById('month-view');
  function show(v){
    vb.forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-view')===v?'true':'false')});
    list.hidden = v!=='list'; cal.hidden = v!=='month';
    try{localStorage.setItem('gsc-events-view',v)}catch(e){}
  }
  vb.forEach(function(b){b.addEventListener('click',function(){show(b.getAttribute('data-view'))})});
  // Month paging
  var months=[].slice.call(document.querySelectorAll('.cal-month')), i=0;
  function page(n){
    i=Math.max(0,Math.min(months.length-1,n));
    months.forEach(function(m,k){m.hidden=k!==i});
    document.querySelectorAll('.cal-prev').forEach(function(b){b.disabled=i===0});
    document.querySelectorAll('.cal-next').forEach(function(b){b.disabled=i===months.length-1});
  }
  document.querySelectorAll('.cal-prev').forEach(function(b){b.addEventListener('click',function(){page(i-1)})});
  document.querySelectorAll('.cal-next').forEach(function(b){b.addEventListener('click',function(){page(i+1)})});
  if(months.length){var f=months.findIndex(function(m){return m.querySelector('.ce')}); page(f<0?0:f);}
  // Event links in the calendar open the full card in the list
  document.querySelectorAll('#month-view a[href^="#"]').forEach(function(a){a.addEventListener('click',function(){
    show('list'); cur='all'; chips.forEach(function(x){x.setAttribute('aria-pressed',x.getAttribute('data-type')==='all'?'true':'false')}); apply();
  });});
  var saved=null; try{saved=localStorage.getItem('gsc-events-view')}catch(e){}
  show(saved==='month'?'month':'list');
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


def short_time(e):
    return parse_start(e["start"]).strftime("%-I:%M%p").replace(":00", "").lower()


def month_view(upcoming, t):
    """Server-rendered month grids, from this month through the last month with a dated event.
    Without JavaScript every month shows, stacked; with it, one month at a time."""
    last = max([parse_start(e["start"]).date() for e in upcoming], default=t)
    ym, end = (t.year, t.month), (last.year, last.month)
    by_day = {}
    for e in upcoming:
        by_day.setdefault(parse_start(e["start"]).date(), []).append(e)
    out = []
    while ym <= end:
        y, m = ym
        first = dt.date(y, m, 1)
        nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
        label = first.strftime("%B %Y")
        rows, day = [], first - dt.timedelta(days=(first.weekday() + 1) % 7)  # weeks start Sunday
        while day < nxt:
            cells = []
            for _ in range(7):
                cls = []
                if day.month != m: cls.append("out")
                elif day < t: cls.append("past")
                if day == t and day.month == m: cls.append("today")
                evs = "".join(f'<a class="ce" data-type-card="{esc(e["type"])}" href="#{esc(e["id"])}" title="{esc(e["title"])}, {esc(short_time(e))}">'
                              f'<b>{esc(short_time(e))}</b>{esc(e["title"])}</a>' for e in by_day.get(day, []) if day.month == m)
                aria = f' aria-label="{day.strftime("%B %-d")}' + (f', {len(by_day[day])} event(s)' if day in by_day and day.month == m else "") + '"'
                cells.append(f'<td class="{" ".join(cls)}"{aria}><span class="d">{day.day if day.month == m else ""}</span>{evs}</td>')
                day += dt.timedelta(days=1)
            rows.append("<tr>" + "".join(cells) + "</tr>")
        month_evs = sorted((e for e in upcoming if parse_start(e["start"]).date().replace(day=1) == first), key=lambda e: e["start"])
        agenda = ("<ul class=\"agenda\">" + "".join(
            f'<li data-type-card="{esc(e["type"])}"><span class="ad">{esc(parse_start(e["start"]).strftime("%a %b %-d"))}<br>{esc(short_time(e))}</span>'
            f'<span><a href="#{esc(e["id"])}">{esc(e["title"])}</a><br><span class="src">{esc(e["host"])}</span></span></li>' for e in month_evs) + "</ul>"
            if month_evs else '<p class="empty">No dated events confirmed this month yet.</p>')
        out.append(f'<section class="cal-month" aria-label="{esc(label)}">'
                   f'<div class="cal-head"><button class="cal-nav cal-prev" type="button" aria-label="Previous month">&larr;</button>'
                   f'<h3>{esc(label)}</h3><button class="cal-nav cal-next" type="button" aria-label="Next month">&rarr;</button></div>'
                   '<table class="cal"><thead><tr>' + "".join(f'<th scope="col"><abbr title="{d}">{d[:3]}</abbr></th>' for d in
                   ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]) + '</tr></thead><tbody>'
                   + "".join(rows) + f'</tbody></table>{agenda}</section>')
        ym = (y + (m == 12), m % 12 + 1)
    return "\n".join(out)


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


DEFAULT_EVENT_IMAGE = "/assets/og/events.png"


def organizer_url(e):
    """The organizer's own site: host_url if set, else the home page of an official source."""
    if e.get("host_url"):
        return e["host_url"]
    if e.get("confidence") == "official":
        return urllib.parse.urlsplit(e["source_url"])._replace(path="/", query="", fragment="").geturl()
    return ""


def offers(e):
    """An Offer only when the source states a price: "Free" -> 0, "$15" -> 15. "Not stated" -> none."""
    cost = (e.get("cost") or "").strip().lower().rstrip(".")
    if cost == "free":
        price = "0"
    else:
        m = re.fullmatch(r"\$(\d+(?:\.\d{2})?)", cost)
        if not m:
            return None
        price = m.group(1)
    return {"@type": "Offer", "price": price, "priceCurrency": "USD", "url": e["source_url"]}


def attendance_mode(fmt):
    f = (fmt or "").lower()
    if "online" in f and "in person" in f:
        return "https://schema.org/MixedEventAttendanceMode"
    if f.startswith("online"):
        return "https://schema.org/OnlineEventAttendanceMode"
    return "https://schema.org/OfflineEventAttendanceMode"


def jsonld(events):
    items = []
    for e in events:
        img = e.get("image") or DEFAULT_EVENT_IMAGE
        d = {"@context": "https://schema.org", "@type": "Event", "name": e["title"],
             "startDate": parse_start(e["start"]).isoformat(),
             "eventAttendanceMode": attendance_mode(e["format"]),
             "eventStatus": "https://schema.org/EventScheduled",
             "organizer": {"@type": "Organization", "name": e["host"]},
             "description": e["summary"], "url": e["source_url"],
             "image": [img if img.startswith("https://") else SITE + img]}
        if organizer_url(e):
            d["organizer"]["url"] = organizer_url(e)
        if e.get("end"):
            d["endDate"] = parse_start(e["end"]).isoformat()
        o = offers(e)
        if o:
            d["offers"] = o
        if e.get("performer"):
            d["performer"] = {"@type": "PerformingGroup" if e.get("performer_is_group") else "Person", "name": e["performer"]}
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
<div class="views" role="group" aria-label="View"><button type="button" data-view="list" aria-pressed="true">List</button><button type="button" data-view="month" aria-pressed="false">Month</button></div>
<div id="month-view">
<h2>Month view</h2>
{month_view(upcoming, t)}
<p class="cal-note">Only events with a confirmed date are on the calendar. Groups that meet regularly, and yearly events whose dates aren't posted yet, are in the list view.</p>
</div>
<div id="list-view">
<h2>Coming up</h2>
{dated}
<h2>Regular gatherings</h2>
<p>These meet again and again. Their next dates aren't posted yet; tap through to the organizer.</p>
{"".join(card_series(s, "series") for s in data["series"])}
<h2>Every year, watch for</h2>
{"".join(card_series(a, "annual") for a in data["annual"])}
</div>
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
    page = page.replace("/assets/og/mock-ur-funeral.png", "/assets/og/events.png").replace(
        "Mock (ur) Funeral: toast, roast, prost. A living funeral from Nashville hospice nurses.",
        "Death Cafes, grief groups and memorials in Nashville, checked and dated.")
    page = page.replace("</head>", jsonld(upcoming) + faq_jsonld(data) + "\n</head>", 1).replace("</body>", FILTER_JS + "</body>", 1)
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(page)
    (OUT / "events.ics").write_text(ics(upcoming))
    print(f"Built /events/: {len(upcoming)} upcoming dated event(s), {len(data['series'])} regular, {len(data['annual'])} annual")


if __name__ == "__main__":
    main()
