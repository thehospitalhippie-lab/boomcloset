"""Shared illustrations and cards for Mock (ur) Funeral guides, partner page and the main show page.

Flat cartoon style matching the home page ticket art: navy 2.5px outlines, palette fills, pastel backdrop.
Each SVG is decorative-plus-label (role="img" + aria-label) and scales to its container.
"""

N = "#16233B"  # navy outline
S = f'stroke="{N}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"'


def _svg(label, bg, inner):
    return (f'<svg viewBox="0 0 240 140" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg">'
            f'<rect width="240" height="140" rx="14" fill="{bg}"/>{inner}</svg>')


BIRTHDAY = _svg(
    "A three-layer birthday cake with lit candles and a tiny RIP sign on top",
    "#FFF4CC",
    # confetti
    '<circle cx="30" cy="28" r="4" fill="#E87EA1"/><circle cx="205" cy="34" r="4" fill="#4392F1"/>'
    '<rect x="190" y="88" width="9" height="5" rx="2" fill="#D00000" transform="rotate(25 194 90)"/>'
    '<rect x="38" y="92" width="9" height="5" rx="2" fill="#4392F1" transform="rotate(-20 42 94)"/>'
    # plate
    f'<ellipse cx="120" cy="122" rx="74" ry="9" fill="#fff" {S}/>'
    # layers
    f'<rect x="64" y="90" width="112" height="30" rx="6" fill="#E87EA1" {S}/>'
    f'<rect x="76" y="66" width="88" height="26" rx="6" fill="#F5B700" {S}/>'
    f'<path d="M76 72 q8 9 16 0 q8 9 16 0 q8 9 16 0 q8 9 16 0 q8 9 16 0 q8 9 12 0" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>'
    f'<rect x="90" y="46" width="60" height="22" rx="6" fill="#fff" {S}/>'
    # candles
    f'<rect x="95" y="32" width="6" height="14" rx="2" fill="#4392F1" {S}/>'
    f'<rect x="139" y="32" width="6" height="14" rx="2" fill="#4392F1" {S}/>'
    '<path d="M98 19 q5 6 0 11 q-5 -5 0 -11z" fill="#F5B700" stroke="#D00000" stroke-width="1.5"/>'
    '<path d="M142 19 q5 6 0 11 q-5 -5 0 -11z" fill="#F5B700" stroke="#D00000" stroke-width="1.5"/>'
    # RIP topper
    f'<path d="M120 46 V32" {S}/>'
    f'<path d="M104 32 v-12 a16 16 0 0 1 32 0 v12 z" fill="#D5F9DE" {S}/>'
    f'<text x="120" y="29" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="10" fill="{N}">RIP 39</text>'
)

RETIREMENT = _svg(
    "A work name badge on a lanyard laid to rest with flowers, beside a coffee mug",
    "#DCEBFD",
    # lanyard
    f'<path d="M84 8 L108 52 M156 8 L132 52" fill="none" {S}/>'
    '<path d="M84 8 L108 52 M156 8 L132 52" fill="none" stroke="#D00000" stroke-width="1" stroke-dasharray="3 4"/>'
    # badge
    f'<rect x="88" y="48" width="64" height="72" rx="8" fill="#fff" {S}/>'
    f'<rect x="88" y="48" width="64" height="18" rx="8" fill="#4392F1" {S}/>'
    f'<text x="120" y="61" text-anchor="middle" font-family="Courier New,monospace" font-weight="700" font-size="9" fill="#fff">HELLO</text>'
    f'<circle cx="120" cy="84" r="10" fill="#F5B700" {S}/>'
    f'<path d="M115 82 h0.1 M125 82 h0.1" {S}/><path d="M115 88 q5 4 10 0" fill="none" {S}/>'
    f'<path d="M100 104 H140" {S}/><path d="M100 104 H140" stroke="#D00000" stroke-width="2.5"/>'
    f'<path d="M104 112 H136" stroke="#A9B8CC" stroke-width="3" stroke-linecap="round"/>'
    # flowers
    '<g>'
    f'<path d="M58 124 q4 -24 0 -40 M64 124 q10 -18 18 -30" fill="none" {S}/>'
    f'<circle cx="58" cy="80" r="9" fill="#E87EA1" {S}/><circle cx="58" cy="80" r="3" fill="#F5B700"/>'
    f'<circle cx="84" cy="90" r="8" fill="#F5B700" {S}/><circle cx="84" cy="90" r="3" fill="#D00000"/>'
    '</g>'
    # mug
    f'<rect x="170" y="88" width="34" height="34" rx="5" fill="#E87EA1" {S}/>'
    f'<path d="M204 96 h6 a7 7 0 0 1 0 14 h-6" fill="none" {S}/>'
    f'<path d="M180 80 q4 -6 0 -12 M192 80 q4 -6 0 -12" fill="none" stroke="#A9B8CC" stroke-width="2.5" stroke-linecap="round"/>'
    f'<text x="187" y="109" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="9" fill="{N}">#1</text>'
)

BACHELORETTE = _svg(
    "A sparkling disco ball and a bridal veil with a heart, ready for a last night out",
    "#FDE8F0",
    # sparkles
    '<path d="M36 30 l3 8 8 3 -8 3 -3 8 -3 -8 -8 -3 8 -3z" fill="#F5B700"/>'
    '<path d="M206 98 l2 6 6 2 -6 2 -2 6 -2 -6 -6 -2 6 -2z" fill="#4392F1"/>'
    '<path d="M198 26 l2 5 5 2 -5 2 -2 5 -2 -5 -5 -2 5 -2z" fill="#E87EA1"/>'
    # string + ball
    f'<path d="M92 0 V26" {S}/>'
    f'<circle cx="92" cy="62" r="36" fill="#D9E3EF" {S}/>'
    '<g stroke="#A9B8CC" stroke-width="1.5" fill="none">'
    '<path d="M58 52 H126 M56 64 H128 M60 76 H124 M70 88 H114 M70 38 H114"/>'
    '<path d="M92 26 V98 M76 30 q-8 32 0 64 M108 30 q8 32 0 64"/></g>'
    '<rect x="78" y="42" width="10" height="9" fill="#fff"/><rect x="98" y="66" width="10" height="9" fill="#fff"/>'
    '<rect x="66" y="66" width="8" height="8" fill="#E87EA1"/><rect x="104" y="44" width="8" height="8" fill="#F5B700"/>'
    f'<circle cx="92" cy="62" r="36" fill="none" {S}/>'
    # veil on comb
    f'<path d="M150 50 q18 -12 36 0" fill="none" {S}/>'
    f'<path d="M150 50 q-10 40 -2 74 h42 q8 -34 -4 -74" fill="#fff" fill-opacity=".85" {S}/>'
    '<path d="M160 64 q4 30 0 56 M176 64 q-2 30 4 56" stroke="#E5D0DA" stroke-width="2" fill="none"/>'
    '<path d="M168 92 c-6 -8 -16 -2 -10 6 l10 9 10 -9 c6 -8 -4 -14 -10 -6z" fill="#D00000" stroke="#16233B" stroke-width="2"/>'
)

OFFSITE = _svg(
    "Three teammates in party hats around a table, one speech bubble with a heart",
    "#D5F9DE",
    # table
    f'<rect x="34" y="102" width="172" height="12" rx="6" fill="#F5B700" {S}/>'
    f'<path d="M58 114 v20 M182 114 v20" {S}/>'
    # people: bodies
    f'<path d="M48 102 v-14 a18 18 0 0 1 36 0 v14" fill="#4392F1" {S}/>'
    f'<path d="M102 102 v-18 a18 18 0 0 1 36 0 v18" fill="#E87EA1" {S}/>'
    f'<path d="M156 102 v-14 a18 18 0 0 1 36 0 v14" fill="#D00000" {S}/>'
    # heads
    f'<circle cx="66" cy="58" r="13" fill="#FCE3C8" {S}/>'
    f'<circle cx="120" cy="52" r="13" fill="#E9B98F" {S}/>'
    f'<circle cx="174" cy="58" r="13" fill="#B9825A" {S}/>'
    # smiles
    f'<path d="M61 61 q5 4 10 0 M115 55 q5 4 10 0 M169 61 q5 4 10 0" fill="none" {S}/>'
    # hats
    f'<path d="M57 48 L66 22 L75 48 z" fill="#F5B700" {S}/><circle cx="66" cy="21" r="3" fill="#D00000"/>'
    f'<path d="M111 42 L120 16 L129 42 z" fill="#4392F1" {S}/><circle cx="120" cy="15" r="3" fill="#F5B700"/>'
    f'<path d="M165 48 L174 22 L183 48 z" fill="#E87EA1" {S}/><circle cx="174" cy="21" r="3" fill="#4392F1"/>'
    # bubble
    f'<path d="M190 14 h34 a8 8 0 0 1 8 8 v14 a8 8 0 0 1 -8 8 h-20 l-8 8 v-8 h-6 a8 8 0 0 1 -8 -8 v-14 a8 8 0 0 1 8 -8z" fill="#fff" {S}/>'
    '<path d="M207 34 c-5 -6 -13 -1 -8 5 l8 7 8 -7 c5 -6 -3 -11 -8 -5z" fill="#D00000"/>'
)

TENT = _svg(
    "A striped circus tent with its door flap open and a pennant on top",
    "#FFF4CC",
    # ground
    '<path d="M0 124 H240 V140 H0z" fill="#D5F9DE"/>'
    # pennant
    f'<path d="M120 10 V34" {S}/><path d="M120 10 l22 6 -22 6z" fill="#D00000" {S}/>'
    # roof
    f'<path d="M120 34 L44 74 H196 Z" fill="#F5B700" {S}/>'
    '<path d="M120 34 L82 74 H101 Z M120 34 L139 74 H158 Z" fill="#D00000"/>'
    f'<path d="M120 34 L44 74 H196 Z" fill="none" {S}/>'
    # scallops
    f'<path d="M44 74 q9.5 12 19 0 q9.5 12 19 0 q9.5 12 19 0 q9.5 12 19 0 q9.5 12 19 0 q9.5 12 19 0 q9.5 12 19 0 q9.5 12 19 0" fill="#4392F1" {S}/>'
    # walls
    f'<path d="M54 80 V124 H186 V80" fill="#fff" {S}/>'
    '<path d="M76 84 V124 M98 84 V124 M142 84 V124 M164 84 V124" stroke="#E87EA1" stroke-width="7"/>'
    # door
    f'<path d="M104 124 V92 q16 -10 32 0 V124 z" fill="#16233B" {S}/>'
    f'<path d="M104 92 q8 14 2 32 M136 92 q-8 14 -2 32" fill="#F5B700" {S}/>'
    '<circle cx="120" cy="112" r="4" fill="#F5B700"/>'
    # lights
    '<circle cx="30" cy="40" r="4" fill="#E87EA1"/><circle cx="212" cy="44" r="4" fill="#4392F1"/>'
)

OCCASIONS = [
    ("mock-funeral-milestone-birthday", BIRTHDAY, "Milestone birthdays",
     "Turning 40, 50, 60? Say goodbye to the old you and hear the eulogies while you're here to enjoy them."),
    ("mock-funeral-retirement-party", RETIREMENT, "Retirement parties",
     "Lay the job title to rest. Coworkers finally say what they'd save for the last day."),
    ("mock-funeral-bachelorette", BACHELORETTE, "Bachelorette weekends",
     "Bury the single life with a toast, a roast and a prost before the big day."),
    ("team-offsite-mock-funeral", OFFSITE, "Team offsites",
     "The team-building activity nobody's done before. Every voice gets a turn."),
]

# Card CSS. Uses the page's own tokens when present, with fallbacks for the guide pages.
CSS = """
.occ-grid{display:grid;grid-template-columns:1fr;gap:14px;margin:16px 0}
@media (min-width:520px){.occ-grid{grid-template-columns:1fr 1fr}}
.occ{display:flex;flex-direction:column;background:var(--surface,#fff);border:1px solid var(--line,rgba(22,35,59,.14));
  border-radius:18px;overflow:hidden;text-decoration:none;color:inherit;box-shadow:0 10px 24px -16px rgba(22,35,59,.45);
  transition:transform .18s ease,box-shadow .18s ease}
.occ:hover{transform:translateY(-3px);box-shadow:0 16px 30px -16px rgba(22,35,59,.55)}
.occ svg{display:block;width:100%;height:auto}
.occ-txt{padding:12px 16px 16px}
.occ-txt b{display:block;font-family:'Fraunces',Georgia,serif;font-size:1.15rem;line-height:1.2;margin-bottom:4px}
.occ-txt span{display:block;font-size:.92rem;line-height:1.5;color:var(--text-soft,var(--soft,#4A566E))}
.occ-txt i{display:inline-block;margin-top:8px;font-style:normal;font-weight:700;font-size:.88rem}
.gap{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:16px 0}
.gap div{border-radius:16px;padding:14px 14px 10px;font-size:.9rem;line-height:1.45}
.gap .was{background:var(--surface,#fff);border:1.5px dashed var(--line,rgba(22,35,59,.3));color:var(--text-soft,var(--soft,#4A566E))}
.gap .now{background:#F5B700;color:#16233B;box-shadow:0 10px 24px -14px rgba(22,35,59,.55)}
.gap h3{margin:0 0 6px;font-family:'IBM Plex Mono',monospace;font-size:.72rem;letter-spacing:.12em;text-transform:uppercase}
.gap ul{margin:0;padding-left:18px}.gap li{margin:0 0 4px}
.gap .was li{text-decoration:line-through;text-decoration-color:rgba(208,0,0,.55)}
.partner-strip{display:grid;grid-template-columns:1fr;gap:0;align-items:stretch;margin:22px 0;background:var(--surface,#fff);
  border:2px solid #16233B;border-radius:20px;overflow:hidden;text-decoration:none;color:inherit;box-shadow:6px 6px 0 #16233B}
@media (min-width:520px){.partner-strip{grid-template-columns:44% 1fr}}
.partner-strip svg{display:block;width:100%;height:100%}
.occ svg>rect:first-child,.partner-strip svg>rect:first-child{rx:0}
.partner-strip .ps-txt{padding:14px 18px 18px}
.partner-strip b{display:block;font-family:'Fraunces',Georgia,serif;font-size:1.25rem;line-height:1.2;margin-bottom:6px}
.partner-strip span{display:block;font-size:.93rem;line-height:1.5;color:var(--text-soft,var(--soft,#4A566E))}
.partner-strip i{display:inline-block;margin-top:10px;font-style:normal;font-weight:700;background:#F5B700;color:#16233B;
  border-radius:999px;padding:8px 16px;font-size:.88rem}
"""


def occasion_cards(base="/mock-ur-funeral/guides/", skip=None):
    out = []
    for slug, svg, title, blurb in OCCASIONS:
        if slug == skip:
            continue
        out.append(f'<a class="occ" href="{base}{slug}/">{svg}<span class="occ-txt"><b>{title}</b>'
                   f'<span>{blurb}</span><i>Read the guide →</i></span></a>')
    return '<div class="occ-grid">' + "".join(out) + "</div>"


GAP = """<div class="gap">
<div class="was"><h3>The usual party</h3><ul><li>Sheet cake</li><li>A card signed in a hurry</li><li>One awkward speech</li><li>"We should do this more"</li></ul></div>
<div class="now"><h3>A Mock (ur) Funeral</h3><ul><li>Everyone gets a turn</li><li>They hear it while they're here</li><li>Laugh and cry in the same hour</li><li>A goodbye that actually lands</li></ul></div>
</div>"""


def partner_strip(href="/mock-ur-funeral/partners/"):
    tent = TENT.replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" ', 1)
    return (f'<a class="partner-strip" href="{href}">{tent}<span class="ps-txt">'
            '<b>Run a venue, coworking space or planning business?</b>'
            '<span>Bring the show to your people: host a member night, add us to your vendor list, '
            'or offer it to your clients.</span><i>Partner with us →</i></span></a>')
