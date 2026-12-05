# news-image-20261205

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Arkaeppz/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Arkaeppz/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

One image that sums up the world's news of **Saturday 5 December 2026** — the
day's most consequential stories across regions and fields, with the date it
sums up printed at the top and every story dated to that day.

## The image

`entry.png` — 1024 × 1024 pixels, 214,753 bytes.

- **31 stories, 9 regions, 17 fields.** Three heroes, ten cards, and a
  numbered ALSO list of eighteen briefs, each with its named source.
  Every carded story carries a REGION · TOPIC kicker, a serif headline,
  a two-line brief and two or three named sources; the heroes carry
  three-line briefs and a boxed WHY IT MATTERS.
- **Heroes:** Gambians vote by marble as Barrow seeks a third term —
  1.1M+ voters, Darboe and Bensouda challenging (Reuters · ECOWAS ·
  Al Jazeera); Russia's overnight barrage kills 12 in Ukraine and hits
  the Kaniv dam, the toll first and the intercept count as support
  (Reuters · Ukrenergo · IAEA); militants storm Barrick's Reko Diq
  copper-gold camp in Balochistan — about 30 hostages held, 950+
  evacuated, rescue under way (Reuters · CNN).
- **Cards:** the Houthi missile downed over Riyadh, third night in a
  row; Fort Hood's first US military execution since 1961; 26 dead in
  the Fujian tunnel truck fire; all-day power cuts across Ukraine;
  floods swamping Gaza's tent camps; SpiceJet's six-day flight halt;
  Bitcoin's crash to $42,000; Sydney's total fire bans in 40 °C heat;
  the 24th Doha Forum; González & Machado at the Coromoto pilgrimage.
- **Also on Saturday:** MI6's estimate of 600,000+ Russian troops
  killed; gales and hail in KwaZulu-Natal; World Soil Day; the CAT
  2026 answer key; Chelsea–Liverpool; Meloni's Atreju speech; the
  Huang testimony transcript; US measles at a 34-year high; and more —
  eighteen briefs, each with its source.
- **Saturday in numbers:** 1.1M+¹, 12², ~30³, 3rd⁴, 65⁵, 26⁶ — the six
  figures taken from stories 1–6 in order, so the superscript links
  run 1, 2, 3, 4, 5, 6.
- **The day in UTC:** six real times, all 5 December, printed directly
  under the masthead — Riyadh down 00:29, BTC dips 01:56, Gambia polls
  open 08:00, Coromoto 16:00, Gambia closes 17:00, Fort Hood 19:00.
- **Where it happened:** a saturated pin map of the thirteen numbered
  stories, continents drawn at proper aspect; every pin audited onto
  its landmass, no two pins overlapping.
- **Date-check — not 5 December:** the Friday traps a Saturday paper
  tempts you with (payrolls, the Bolton sentence, Brent's Friday
  close, the Papua toll, Italy's strike, the Cuba leaflet drop, the
  Sarov blast, and more) and what has not happened yet (Putin–Modi,
  Gambia results) — named and day-tagged, so nothing on the page is a
  Friday story dressed as Saturday's.

Figures were re-verified from the named sources at build time.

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
entry in the sessions that built it. `draw.py` asserts its own text budgets —
a headline, brief, WHY line, ALSO brief, timeline or date-check line that does
not fit its box fails the build instead of overflowing — and `stories.counts()`
prints the story, region, field, scene, card and ALSO counts from the same
data the page draws, so the masthead can never disagree with the lists.

## Verification

- `python3 draw.py` renders `entry.png` (1024 × 1024, 214,753 bytes, under
  the 1 MiB cap) and prints `stories=31 regions=9 fields=17 scenes=13
  cards=10 also=18`. The region tallies in the footer sum to 31.
- The map's pins were audited against the renderer's own land polygons
  (point-in-polygon for every pin centre, pairwise distances for
  overlaps): all 13 on land, none overlapping. The rendered map block
  measures 360 × 122 px (landmass 285 × 108) in the finished artifact.
- The image was checked full-size and at 300 px across: the top half
  stays light and hierarchical, hero headlines and KPI numerals stay
  legible, and the boxed WHY blocks sit on the heroes only.
- `MAKEFUN_OUTPUT_DIR=out node main.ts` copies the image byte-identically
  to `out/entry.png`.
