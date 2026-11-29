#!/usr/bin/env python3
"""Publishing gate for Say It Once state guides. Run from the repo root AFTER build.py:

    python3 yeha/say-it-once/check.py

Prints "CHECK OK" and exits 0, or lists every problem and exits 1. Yeha never pushes when this fails.

The legal gate (a state page is never live unless all of these hold):
- states/<CODE>.json has status "verified", a verified.date that isn't in the future and is
  under recheck_hard_limit_days old, and an independent_check with result "pass" dated on or
  after verified.date
- every fact names a source; every source is https, was read on or before verified.date, and its
  host is one of that state's official_domains in config.json
- the facts include who, form, signing and witnesses (the minimum a reader needs)
- the official form link is on an official domain
- nothing is built for a state that isn't verified

Page rules:
- front matter: state, title, seo_title (<= 60), description (50-155), date (not in the future)
- body 500-1400 words, has the {{ rules }}, {{ form_url }} and {{ waitlist_url }} markers,
  says "not legal advice", and has no placeholders, prices or "guarantee" language
- built page exists, links the form and the waitlist/app, and is in the hub and sitemap.xml
"""
import datetime as dt
import json
import pathlib
import re
import sys
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = ROOT / "yeha" / "say-it-once"
OUT = ROOT / "say-it-once" / "advance-directive"
SITE = "https://" + (ROOT / "CNAME").read_text().strip()

REQUIRED_FACTS = {"who", "form", "signing", "witnesses"}
PLACEHOLDER = re.compile(r"\[(insert|add|todo|tbd|placeholder)[^\]]*\]|\bTODO\b|\bTBD\b|\bTK\b|lorem ipsum", re.I)
BANNED = re.compile(r"\b(guarantee[sd]?|legally binding everywhere|this is legal advice|hospitals already query|"
                    r"on file with (all )?hospitals|911 will see)\b", re.I)


def official(url, domains):
    p = urlparse(url)
    host = (p.hostname or "").lower()
    return p.scheme == "https" and any(host == d or host.endswith("." + d) for d in domains)


def main():
    problems = []
    today = dt.date.today()
    cfg = json.loads((HERE / "config.json").read_text())
    hard = cfg.get("recheck_hard_limit_days", 180)
    sitemap = (ROOT / "sitemap.xml").read_text() if (ROOT / "sitemap.xml").exists() else ""
    hub = (OUT / "index.html").read_text() if (OUT / "index.html").exists() else ""
    if not hub:
        problems.append("hub page not built (run build.py)")

    guides = sorted((HERE / "guides").glob("*.md"))
    live_slugs = {d.name for d in OUT.iterdir() if d.is_dir()} if OUT.exists() else set()
    guide_slugs = {g.stem for g in guides}
    for orphan in live_slugs - guide_slugs:
        problems.append(f"say-it-once/advance-directive/{orphan}/ is built but has no guide source; remove it")

    for path in guides:
        name = path.name
        m = re.match(r"---\n(.*?)\n---\n(.*)", path.read_text(), re.S)
        if not m:
            problems.append(f"{name}: missing front matter")
            continue
        meta = {k.strip(): v.strip() for k, v in
                (line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)}
        body = m.group(2)
        code = meta.get("state", "")
        info = cfg["states"].get(code)
        if not info:
            problems.append(f"{name}: state '{code}' is not in config.json")
            continue
        if info["slug"] != path.stem:
            problems.append(f"{name}: file name must be {info['slug']}.md for {code}")
        sf = HERE / "states" / f"{code}.json"
        state = json.loads(sf.read_text()) if sf.exists() else {}
        built = OUT / path.stem / "index.html"

        # ---- legal gate ----
        if state.get("status") != "verified":
            if built.exists():
                problems.append(f"{name}: {code} is not verified but its page is built (LEGAL GATE)")
            continue  # an unverified draft may sit in the repo; it just can't be live
        legal = []
        ver = state.get("verified", {})
        try:
            vdate = dt.date.fromisoformat(ver.get("date", ""))
            if vdate > today:
                legal.append("verified.date is in the future")
            elif (today - vdate).days > hard:
                legal.append(f"rules last verified {vdate} (> {hard} days): re-verify or unpublish")
        except ValueError:
            legal.append("verified.date must be YYYY-MM-DD")
            vdate = None
        ind = ver.get("independent_check", {})
        if ind.get("result") != "pass":
            legal.append("no passing independent_check (a second, separate read of every fact against the sources)")
        else:
            try:
                if vdate and dt.date.fromisoformat(ind.get("date", "")) < vdate:
                    legal.append("independent_check is older than verified.date")
            except ValueError:
                legal.append("independent_check.date must be YYYY-MM-DD")
        srcs = state.get("sources", {})
        domains = info.get("official_domains", [])
        for sid, s in srcs.items():
            if not official(s.get("url", ""), domains):
                legal.append(f"source '{sid}' is not on an official {code} domain {domains}: {s.get('url')}")
            try:
                if vdate and dt.date.fromisoformat(s.get("read", "")) > vdate:
                    legal.append(f"source '{sid}' was read after verified.date")
            except ValueError:
                legal.append(f"source '{sid}' needs a read date (YYYY-MM-DD)")
        ids = set()
        for f in state.get("facts", []):
            ids.add(f.get("id"))
            if f.get("source") not in srcs:
                legal.append(f"fact '{f.get('id')}' has no valid source")
            if not f.get("text") or not f.get("label"):
                legal.append(f"fact '{f.get('id')}' needs label and text")
            if PLACEHOLDER.search(f.get("text", "")):
                legal.append(f"fact '{f.get('id')}' has a placeholder")
        missing = REQUIRED_FACTS - ids
        if missing:
            legal.append(f"missing required facts: {', '.join(sorted(missing))}")
        form = state.get("form", {})
        if not official(form.get("url", ""), domains):
            legal.append(f"form link is not on an official {code} domain: {form.get('url')}")
        for p in legal:
            problems.append(f"{name}: LEGAL GATE: {p}")

        # ---- page rules ----
        st = meta.get("seo_title", "")
        desc = meta.get("description", "")
        for key in ("title", "seo_title", "description", "date"):
            if not meta.get(key):
                problems.append(f"{name}: front matter needs {key}")
        if len(st) > 60:
            problems.append(f"{name}: seo_title is {len(st)} chars (want 60 or fewer)")
        if desc and not 50 <= len(desc) <= 155:
            problems.append(f"{name}: description is {len(desc)} chars (want 50-155)")
        try:
            if dt.date.fromisoformat(meta.get("date", "")) > today:
                problems.append(f"{name}: date is in the future")
        except ValueError:
            problems.append(f"{name}: date must be YYYY-MM-DD")
        words = len(re.findall(r"[A-Za-z0-9'’]+", re.sub(r"\((https?://|\{\{)[^)]*\)", "", body)))
        if not 500 <= words <= 1400:
            problems.append(f"{name}: {words} words (want 500-1400)")
        for marker in ("{{ rules }}", "{{ form_url }}", "{{ waitlist_url }}"):
            if marker not in body:
                problems.append(f"{name}: missing {marker}")
        if not re.search(r"not legal advice", body, re.I):
            problems.append(f'{name}: missing "not legal advice"')
        if PLACEHOLDER.search(body):
            problems.append(f"{name}: unfinished placeholder: {PLACEHOLDER.search(body).group(0)}")
        if BANNED.search(body):
            problems.append(f"{name}: banned claim: {BANNED.search(body).group(0)}")
        if re.search(r"\$\s?\d", body):
            problems.append(f"{name}: states a price; prices aren't sourced on these pages")
        for url in re.findall(r"\]\((http[^)\s]+)\)", body):
            if url.startswith("http://"):
                problems.append(f"{name}: use https: {url}")
        if not built.exists():
            problems.append(f"{name}: not built (run build.py)")
        else:
            page = built.read_text()
            if form.get("url", "") not in page:
                problems.append(f"{name}: built page doesn't link the official form")
            if "utm_campaign=" + code.lower() not in page:
                problems.append(f"{name}: built page has no tagged Say It Once link")
            if "{{" in page:
                problems.append(f"{name}: built page has an unreplaced {{{{ marker }}}}")
        if f"{SITE}/say-it-once/advance-directive/{path.stem}/" not in sitemap:
            problems.append(f"{name}: missing from sitemap.xml")
        if f"/say-it-once/advance-directive/{path.stem}/" not in hub:
            problems.append(f"{name}: not linked from the hub")

    if problems:
        print("CHECK FAILED:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print(f"CHECK OK: {len(live_slugs)} state guide(s) live, all passed the legal gate and page rules.")


if __name__ == "__main__":
    main()
