#!/usr/bin/env python3
"""Quality gate for Mock (ur) Funeral guides. Run from the repo root AFTER build.py:

    python3 yeha/mock-ur-funeral/check.py

Prints "CHECK OK" and exits 0, or lists every problem and exits 1.
Yeha never pushes when this fails.

Checks each guide source against the Page rules in YEHA.md:
- front matter has title, description (50-155 chars) and a YYYY-MM-DD date not in the future
- body is 400-800 words
- says "ceremony, not therapy"
- links to booking (the Tally form, BOOK below) in the built page, and no leftover on-site #book links
- states no price other than the live offer ($125, $250, $500, or $750 for workplaces) or the $8,300 NFDA funeral median
- no unfinished placeholders ([Insert ...], TODO, TK, lorem) and no medical/legal advice phrasing
- every outside link is https
- the built page exists, is in sitemap.xml and is linked from the guides index
"""
import datetime as dt
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "yeha" / "mock-ur-funeral" / "guides"
OUT = ROOT / "mock-ur-funeral" / "guides"
SITE = "https://" + (ROOT / "CNAME").read_text().strip()

BOOK = "https://tally.so/r/peOv9y?source=guides&amp;program=Mock%20UR%20Funeral"
PLACEHOLDER = re.compile(r"\[(insert|add|todo|tbd|placeholder)[^\]]*\]|\bTODO\b|\bTBD\b|\bTK\b|lorem ipsum", re.I)
ADVICE = re.compile(r"\b(you should (see|stop|start) (a|your) (doctor|therapist)|this is legal advice)\b", re.I)


def main():
    problems = []
    today = dt.date.today()
    sitemap = (ROOT / "sitemap.xml").read_text() if (ROOT / "sitemap.xml").exists() else ""
    index = (OUT / "index.html").read_text() if (OUT / "index.html").exists() else ""
    guides = sorted(SRC.glob("*.md"))
    if not guides:
        problems.append("no guides found")
    for path in guides:
        name = path.name
        text = path.read_text()
        m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        if not m:
            problems.append(f"{name}: missing front matter")
            continue
        meta = {k.strip(): v.strip() for k, v in
                (line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)}
        body = m.group(2)
        for key in ("title", "description", "date"):
            if not meta.get(key):
                problems.append(f"{name}: front matter needs {key}")
        desc = meta.get("description", "")
        st = meta.get("seo_title", "")
        if st and len(st) > 60:
            problems.append(f"{name}: seo_title is {len(st)} chars (want 60 or fewer)")
        if desc and not 50 <= len(desc) <= 155:
            problems.append(f"{name}: description is {len(desc)} chars (want 50-155)")
        try:
            if dt.date.fromisoformat(meta.get("date", "")) > today:
                problems.append(f"{name}: date is in the future")
        except ValueError:
            problems.append(f"{name}: date must be YYYY-MM-DD")
        words = len(re.findall(r"[A-Za-z0-9'’]+", re.sub(r"\(https?://[^)]*\)", "", body)))
        if not 400 <= words <= 800:
            problems.append(f"{name}: {words} words (Page rules: 400-800)")
        if not re.search(r"ceremony,? not therapy", body, re.I):
            problems.append(f'{name}: missing "ceremony, not therapy"')
        for price in set(re.findall(r"\$\s?(\d[\d,]*)", body)):
            if price.replace(",", "") not in {"125", "250", "500", "750", "8300"}:
                problems.append(f"{name}: states ${price}; the live offer is $125, $250, $500, or $750 for workplaces")
        if PLACEHOLDER.search(body):
            problems.append(f"{name}: unfinished placeholder: {PLACEHOLDER.search(body).group(0)}")
        if ADVICE.search(body):
            problems.append(f"{name}: reads like medical/legal advice: {ADVICE.search(body).group(0)}")
        for url in re.findall(r"\]\((http[^)\s]+)\)", body):
            if url.startswith("http://"):
                problems.append(f"{name}: use https: {url}")
        slug = path.stem
        built = OUT / slug / "index.html"
        if not built.exists():
            problems.append(f"{name}: not built (run build.py)")
        elif BOOK not in built.read_text():
            problems.append(f"{name}: built page has no Tally booking link")
        elif "/mock-ur-funeral/#book" in built.read_text():
            problems.append(f"{name}: built page still has an on-site #book link (should go to Tally)")
        if f"{SITE}/mock-ur-funeral/guides/{slug}/" not in sitemap:
            problems.append(f"{name}: missing from sitemap.xml")
        if f"/mock-ur-funeral/guides/{slug}/" not in index:
            problems.append(f"{name}: not linked from the guides index")
    if problems:
        print("CHECK FAILED:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print(f"CHECK OK: {len(guides)} guide(s) pass the Page rules.")


if __name__ == "__main__":
    main()
