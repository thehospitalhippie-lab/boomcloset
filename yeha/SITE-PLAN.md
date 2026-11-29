# goldensoulcircus.org — site plan (2026-11-28)

Search titles and descriptions: every page's `<title>` is at most 60 characters with its main search phrase first; every meta description is 50–155 characters, uses only facts on that page, and ends with a reason to click. Guide pages get theirs from `seo_title` and `description` in front matter (build.py and check.py enforce it). Keep every title unique.

## Structure (home → pillar → page, 3 clicks or fewer; keep existing URLs)

- **Home** `/` — brand: "Nashville hospice nurses, sacred & silly". Links to the catalog and the four pillars.
  - **Catalog** `/catalog/` — every offering; lists all pillars.
- **Pillar: Mock (ur) Funeral** `/mock-ur-funeral/` — "mock funeral Nashville", "living funeral".
  - Guides hub `/mock-ur-funeral/guides/` — "living funeral party ideas"
    - Occasion guides: bachelorette, milestone birthday, retirement, team offsite (live); breakup or divorce (planned)
    - Explainers: what is a living funeral (planned; also covers "vs. celebration of life"), what to say at a mock funeral (planned)
  - `/find-your-words/` — prep for booked sessions (links back to booking)
- **Pillar: Patient advocacy** `/rights/` — "patient rights in the hospital"
  - `/kit-n-kaboodle/` — "doctor not taking me seriously" (landing page; the search target)
    - `/take-me-seriously-kit/` — the tool itself (its title targets the kit name, not the search phrase, so the two don't compete)
  - `/advocates-act/` — "how to file a hospital complaint in Tennessee"
- **Pillar: The Talk** `/say-it-once/` — "how to talk about end-of-life wishes"
  - `/rowd-map/` — the four stops at the end of life (take-home map)
  - `/say-it-once/advance-directive/` — "how to make an advance directive in [state], free": one state a night by Yeha, Tennessee and its neighbors first, official sources only, behind a legal gate (yeha/say-it-once/YEHA.md). Tennessee live 2026-11-29.
- **Pillar: Learn & book us**
  - `/palliative-pal/` — "online end-of-life caregiver course" → `/palliative-pal/companion/`
  - `/rowd-map/book/` — "hospice nurse speaker"
  - Tools: `/root-breath-atlas/`, `/7-magic-secrets/`
- **Show up** `/events/` — "Death Cafe Nashville", "grief support group Nashville", "Nashville memorial events". Linked from the home menu (Events tab and footer), a catalog callout and the Mock (ur) Funeral footer. Updated nightly by Yeha (yeha/events/YEHA.md). One page with anchored FAQ sections for Death Cafes, grief groups, holiday grief and vigils (FAQPage + Event schema); a type gets its own sub-page only at 4+ current dated listings. Keyword map and leads in yeha/events/YEHA.md.
- Not for search: `/pal/` (redirect, canonical to /palliative-pal/), `/find-your-words/full-*` (noindex).

## Who ranks (searches run 2026-11-28)

- Living / mock funeral: Dignity Memorial's "what is a living funeral" explainer; national news (Next Avenue, the Washington Post, WSMV's Oct 2026 "FOMO funeral" story about an 80-year-old in Middle Tennessee); death-doula living-funeral workshops. No Nashville business owns "mock funeral Nashville".
- Death-positive Nashville: Nashville Death Cafe (meetup, virtual), Nashville Mortal Matters ("Dying to Discuss" dinners), Until Death Doulas (events, Death Over Dinner with Alive Hospice).
- Hospital complaints in Tennessee: tn.gov (Health Facilities Commission portal, Department of Health boards). Official pages rank; nobody explains the whole path in plain words.
- Doctor not listening: national outlets (TODAY, HealthyWomen, TIME, Bustle) with scripts; nothing Tennessee-specific or printable.
- Advance directives / The Talk: tn.gov forms and FAQ, Vanderbilt Health, BCBST, CaringInfo, The Conversation Project.
- Caregiver courses: Pallium LEAP Carers (free, Canada), INELDA caregiver training ($250), Alison, Hospice Foundation of America.
- Hospice nurse speakers: Hadley Vlahos (PRH Speakers), Suzanne O'Brien, Julie McFadden, Kimberly Paul (TEDx). All national; none local to Nashville.

## Quick wins (thin or national competitor content we can beat locally)

| Pri | Gap | Who covers it | Value | Content type |
|---|---|---|---|---|
| 1 | "Mock funeral Nashville" / "living funeral Nashville" | WSMV story, national explainers; no local provider page | High (direct bookings) | Done: Mock (ur) Funeral title and description now target it |
| 1 | What is a living funeral (vs. celebration of life) | Dignity Memorial, Next Avenue, WaPo | High | Guide (nightly backlog, top) |
| 2 | What to say when your doctor isn't listening | TODAY, HealthyWomen, Bustle | Medium (leads to the kit) | Short article linking to `/kit-n-kaboodle/` |
| 2 | Hospital complaint in Tennessee | tn.gov only | Medium (trust, links) | Done: `/advocates-act/` now targets it; make sure it links the HFC portal |
| 2 | Hospice nurse speaker in Nashville | National speaker bureaus | High (paid talks) | Done: `/rowd-map/book/` targets it; add a printable one-sheet |
| 3 | Mock funeral for a breakup or divorce (blue ocean) | Nobody | Medium | Guide (nightly backlog) |

## Strategic investments (strong competitor content; 2000+ words)

| Pri | Gap | Who covers it | Value | Content type |
|---|---|---|---|---|
| 1 | Tennessee advance directive, step by step | tn.gov, Vanderbilt, BCBST, CaringInfo | High (feeds Say It Once) | Pillar under The Talk; official form and FAQ only, "not legal advice" |
| 1 | Death-positive events in Nashville (blue ocean: no one keeps a dated calendar) | Scattered meetups and Death Cafe listings | High (community, bookings) | Done 2026-11-28: `/events/`, nightly-updated, with an .ics feed, Event schema and a suggestion form |
| 2 | Online end-of-life caregiver training: what's out there | Pallium LEAP, INELDA, HFA, Alison | Medium (PAL waitlist) | Comparison page with Palliative PAL listed honestly next to free options |
| 3 | Living funeral for a seriously ill loved one | Dignity Memorial, WaPo, Parkview | High but sensitive | Micaiah decides: touches hospice families, so not for the nightly run |
