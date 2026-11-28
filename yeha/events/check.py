"""Check yeha/events/events.json and the built /events/ page. Prints CHECK OK or the problems."""
import datetime as dt, html, json, pathlib, re, sys
from zoneinfo import ZoneInfo
ROOT = pathlib.Path(__file__).resolve().parents[2]
data = json.loads((ROOT / "yeha/events/events.json").read_text())
today = dt.datetime.now(ZoneInfo("America/Chicago")).date()
TYPES = {"death-cafe", "grief-support", "remembrance", "vigil", "talk", "gsc"}
problems, ids = [], set()

def common(x, kind, need):
    for k in need:
        if not str(x.get(k, "")).strip():
            problems.append(f"{kind} {x.get('id','?')}: missing {k}")
    if x.get("id") in ids: problems.append(f"duplicate id {x.get('id')}")
    ids.add(x.get("id"))
    if x.get("type") not in TYPES: problems.append(f"{kind} {x.get('id')}: type must be one of {sorted(TYPES)}")
    if not str(x.get("source_url", "")).startswith("https://"): problems.append(f"{kind} {x.get('id')}: source_url must be https")
    if re.search(r"facebook\.com/(?!events|groups)", x.get("source_url", "")): problems.append(f"{kind} {x.get('id')}: personal Facebook pages aren't sources")
    try:
        if dt.date.fromisoformat(x["checked"]) > today: problems.append(f"{kind} {x['id']}: checked date is in the future")
    except Exception: problems.append(f"{kind} {x.get('id')}: checked must be YYYY-MM-DD")

for e in data["events"]:
    common(e, "event", ["id","title","host","type","start","venue","format","cost","summary","source_url","source_title","checked","confidence"])
    try:
        s = dt.datetime.fromisoformat(e["start"])
        if e.get("end") and dt.datetime.fromisoformat(e["end"]) <= s: problems.append(f"event {e['id']}: end before start")
        if (today - s.date()).days > 30: problems.append(f"event {e['id']}: ended over 30 days ago; move it out of events")
    except Exception: problems.append(f"event {e.get('id')}: start/end must be YYYY-MM-DDTHH:MM")
    if e.get("confidence") not in {"official", "listing"}: problems.append(f"event {e['id']}: confidence must be official or listing")
    if e["type"] == "vigil" and "film" not in e.get("how_to_show_up", "").lower():
        problems.append(f"event {e['id']}: vigils need the no-filming/branding how_to_show_up line")
for s in data["series"]: common(s, "series", ["id","title","host","type","schedule","next","source_url","source_title","checked"])
for a in data["annual"]: common(a, "annual", ["id","title","host","type","when","status","source_url","source_title","checked"])

for f in data.get("faq", []):
    if not f.get("q") or not f.get("a"): problems.append(f"faq {f.get('id')}: needs q and a")
    for i in f.get("links", []):
        if i not in ids: problems.append(f"faq {f.get('id')}: links to unknown id {i}")

page = ROOT / "events/index.html"
if not page.exists(): problems.append("events/index.html missing: run build.py")
else:
    h = page.read_text()
    t = html.unescape(re.search(r"<title>(.*?)</title>", h).group(1))
    d = html.unescape(re.search(r'name="description" content="([^"]*)"', h).group(1))
    if len(t) > 60: problems.append(f"page title is {len(t)} chars (max 60)")
    if not 50 <= len(d) <= 155: problems.append(f"page description is {len(d)} chars (want 50-155)")
    for e in data["events"]:
        past = dt.datetime.fromisoformat(e["start"]).date() < today
        if past and f'id="{e["id"]}"' in h: problems.append(f"past event {e['id']} still on the page: rebuild")
        if not past and f'id="{e["id"]}"' not in h: problems.append(f"upcoming event {e['id']} missing from the page: rebuild")
    if not (ROOT / "events/events.ics").exists(): problems.append("events/events.ics missing")

if problems:
    print("CHECK FAILED:"); [print(" -", p) for p in problems]; sys.exit(1)
print(f"CHECK OK: {len(data['events'])} dated, {len(data['series'])} regular, {len(data['annual'])} annual.")
