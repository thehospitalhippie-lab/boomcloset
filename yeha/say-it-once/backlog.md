# Say It Once guides backlog

## Next states (follow config.json → queue; Tennessee's neighbors first)

**Kentucky is ready (checked 2026-11-30), held as draft** only because `yeha/mock-ur-funeral/check.py` fails on main (4 pages: no `/mock-ur-funeral/#book` link after the Tally booking change). Needs Micaiah to fix that check or those pages; then set KY `status` to `verified`, build, check, push.

Georgia, North Carolina, Virginia, Alabama, Missouri, Mississippi, Arkansas.
After the neighbors: Micaiah picks, or follow the states people choose most on the waitlist form.

## Leads to check (not sources)

- North Carolina keeps an Advance Health Care Directive Registry with the Secretary of State (sosnc.gov): confirm on the official page before stating anything about it.
- Several neighbors use a medical-order form for serious illness (POST in Tennessee; POLST/MOST elsewhere): name the state's own form only from its official page.

## Site to-dos (need Micaiah)

- Fix the mock-ur-funeral check failure (it blocks every Say It Once push): its check wants `/mock-ur-funeral/#book` but four pages now link straight to Tally.

- Set `app_url` in config.json the day Say It Once opens to the public, so every guide's button points to the app.
- Spanish versions of the guides once Spanish ships in the app (needs a translated, checked rules file per state).

## Done

- 2026-11-29: Tennessee.
