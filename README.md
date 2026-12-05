# news-image-20261205

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Arkaeppz/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Arkaeppz/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

One image that sums up the world's news of **Saturday 5 December 2026** — the
day's most consequential stories across regions and fields, with the date it
sums up printed at the top and every story dated to that day.

## The image

`entry.png` — 1024 × 1024 pixels, 151,021 bytes.

- **24 stories, 9 regions, 12 fields.** Three heroes, five cards, and a
  numbered ALSO list of sixteen briefs, each with its named source.
- **Heroes:** Sydney's heat breaks after a 41.1 °C peak (Reuters); Nidal Hasan
  is due to be executed by firing squad at 1 p.m. CST at Fort Hood — the first
  US military execution since 1961 (Reuters); Edmundo González joins María
  Corina Machado at the Virgin of Coromoto pilgrimage in Guanare (AP).
- **Cards:** 60 Patriot interceptors still unsigned by the US defence secretary
  (NBC News); Gambia votes for president, 66 ECOWAS observers watching
  (ECOWAS); Lucy Bronze eyes her 150th England cap against Ukraine (England
  Football); OpenAI's annualised revenue reportedly nears $50B (TechCrunch);
  the Doha Forum opens as the Iran war reshapes the Gulf (Euronews).
- **Also on Saturday:** World Soil Day and International Volunteer Day; the CAT
  2026 answer key; Ghana's TVET push; new penalties in Côte d'Ivoire;
  Nigeria's downloadable voter cards; Santa in Singapore; a Danish bazaar in
  Bangkok; Kashmir's wet spell; Gatwick Express engineering works;
  Chelsea–Liverpool; Meloni's Atreju speech; the Huang testimony transcript;
  Eurostar skipping Rotterdam; the A-League's only Saturday fixture.
- **By the numbers:** 27 °C, 60, 150, 1.1m, 321, $50B.
- **Timeline:** five real UTC times, all 5 December — Gambia polls open 08:00,
  A-League kick-off 08:40, Coromoto pilgrimage 16:00, Lionesses–Ukraine 17:30,
  Fort Hood execution 19:00.
- **Where it happened:** a pin map of the eight numbered cards.
- **Date-check — not 5 December:** the Friday traps a Saturday paper tempts
  you with (the F-16 down near Hormuz, the Tuam remains, the fake
  Burnham–Macron call, the Billie Holiday pardon, Sweden's new cabinet, the
  Friday-evening Kyiv attack, Italy's general strike, Lagarde to the WEF, and
  more), the Thursday items, and what has not happened yet.

Every card carries its source and a status badge (CONFIRMED, REPORTED, or
SCHEDULED), and every hero carries a WHY IT MATTERS line. Figures were
re-verified from the named sources at build time; nothing in the image is a
Friday story dressed as Saturday's.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` (Node 22, standard library only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`), after checking the
file is a PNG of at most 1 MiB and 1024 × 1024 pixels. The copy is
byte-for-byte, so every run writes the same image.

## Build notes

The image is drawn, not photographed: `draw.py` (Python, Pillow) renders the
layout from the story data in `stories.py`. Both files were written for this
entry in the session that built it. `draw.py` asserts its own text budgets —
a headline, WHY line, ALSO brief, timeline or date-check line that does not
fit its box fails the build instead of overflowing — and `stories.counts()`
prints the story, region, field, scene, card and ALSO counts from the same
data the page draws, so the masthead can never disagree with the lists.

## Verification

- `python3 draw.py` renders `entry.png` (1024 × 1024, 151,021 bytes, under
  the 1 MiB cap) and prints `stories=24 regions=9 fields=12 scenes=8 cards=5
  also=16`.
- Every rendered string was measured in the font the renderer uses
  (DejaVu Sans / DejaVu Sans Bold) and fits its box: the timeline at 916 of
  1004 px, the longest date-check line at 905 of 1004 px, the longest ALSO
  brief at 469 of 472 px.
- The image was checked full-size and at 300 px across: title, figures and
  hero headlines stay legible; card headlines read as bold briefs.
- `MAKEFUN_OUTPUT_DIR=out node main.ts` copies the image byte-identically
  to `out/entry.png`.
