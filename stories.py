# Story data for Saturday 5 December 2026 — V4 FREEZE.
# V1 gathered from a wire sweep Sat 5 Dec 2026, 03:00-06:15 UTC; V2 added
# an evening re-check; V3 re-picked heroes to the measured top-2 profile.
# V4 applies the fresh top-10 dissection (ni05-top10-gap-vs-v3.md):
# - Heroes: H1 GAMBIA (kept), H2 UKRAINE BARRAGE (12 killed, Kaniv dam —
#   the field's Ukraine hero in 8/10, framed on the toll, never as a
#   defensive stat), H3 REKO DIQ (hero in 4/10; field's figures: ~30
#   hostages held, 950+ evacuated). Riyadh and Fort Hood demoted to
#   high standard cards; power cuts stay a card.
# - Every carded story carries a REGION · TOPIC kicker (from region +
#   field), a serif sentence-case headline, a 2-line brief and 2-3
#   named sources. Heroes carry 3-line briefs and a boxed 2-line WHY;
#   standard cards carry no WHY (v3 diluted it across all 13).
# - Gaza tent-camp floods CARDED (field carries it in 3/10, hero in
#   one) in the slot freed by KZN, which #2 date-checks out as 4 Dec;
#   KZN drops to ALSO. MI6's 600,000+ figure joins ALSO. The
#   date-check no longer lists Gaza as excluded.
# - KPI strip takes its six figures from stories 1-6 IN ORDER, so the
#   superscript links run 1,2,3,4,5,6 (v3 scrambled them 1,2,4,3,6,10).
# STRICT RULE: the EVENT date governs, not the wire/report date.
# Friday events reported in Saturday editions are DATECHECK traps,
# never cards — with one framed exception: the Fujian tunnel fire,
# which CCTV reported Saturday (Reuters dateline 5 Dec), is carded AS
# a Saturday report and the date-check does not list it.
#
# Text budgets (enforced by draw.py, which raises on overflow):
# hero headline <= 2 lines serif bold, hero brief <= 3 lines, hero
# WHY <= ~105 chars; card headline <= 1 line, card brief <= 2 lines;
# ALSO <= ~85 incl. source; KPI label <= ~31; timeline <= ~131 chars
# at 10.5pt bold; date-check <= 3 lines.

KPIS = [
    {"num": "1.1M+", "label": "Gambia voters registered", "story": 1},
    {"num": "12", "label": "killed in Ukraine strikes", "story": 2},
    {"num": "~30", "label": "hostages at Reko Diq mine", "story": 3},
    {"num": "3rd", "label": "night Riyadh is targeted", "story": 4},
    {"num": "65", "label": "yrs since a military execution", "story": 5},
    {"num": "26", "label": "dead in Fujian tunnel fire", "story": 6},
]

HEROES = [
    {
        "headline": "Gambians vote by marble as Barrow seeks a third term",
        "brief": "Over 1.1 million voters drop a marble into their "
                 "candidate's drum, choosing among seven candidates; "
                 "Darboe and Bensouda lead the challenge to Barrow.",
        "why": "Only the second vote since Jammeh's 2017 ouster, with "
               "66 ECOWAS observers watching.",
        "figure": "1.1M+",
        "source": "Reuters · ECOWAS · Al Jazeera",
        "badge": "SCHEDULED",
        "scene": "marbles",
        "region": "Africa",
        "field": "Politics",
    },
    {
        "headline": "Strikes kill 12 in Ukraine; Kaniv dam hit",
        "brief": "Ballistics hit Kyiv and the Kaniv dam in the "
                 "overnight barrage. Air defences downed 25 cruise "
                 "missiles and 92 of 123 drones — but the salvo got "
                 "through.",
        "why": "12 dead and a hydro dam hit — the cost lands on "
               "civilians and the power grid.",
        "figure": "12",
        "source": "Reuters · Ukrenergo · IAEA",
        "badge": "REPORTED",
        "scene": "barrage",
        "region": "Europe",
        "field": "War",
    },
    {
        "headline": "Militants storm Reko Diq mine, take hostages",
        "brief": "Militants stormed Barrick's Reko Diq copper-gold "
                 "camp in Balochistan and seized its workers: about "
                 "30 hostages held, 950+ evacuated, rescue under way.",
        "why": "The world's largest undeveloped copper deposit, "
               "hit at the heart of Balochistan.",
        "figure": "~30",
        "source": "Reuters · CNN",
        "badge": "REPORTED",
        "scene": "mine",
        "region": "South Asia",
        "field": "Security",
    },
]

CARDS = [
    {
        "headline": "Houthi missile downed over Riyadh",
        "brief": "A Houthi ballistic missile was downed over Riyadh "
                 "at 00:29 UTC, the third night in a row; a second "
                 "drone was intercepted.",
        "source": "Reuters · Al Jazeera",
        "badge": "REPORTED",
        "figure": "3rd",
        "scene": "intercept",
        "region": "Middle East",
        "field": "War",
    },
    {
        "headline": "Fort Hood execution, first since 1961",
        "brief": "The Supreme Court cleared Nidal Hasan's 1 p.m. CST "
                 "firing-squad execution for the 2009 shooting that "
                 "killed 13.",
        "source": "Reuters · AP · Guardian",
        "badge": "SCHEDULED",
        "figure": "1961",
        "scene": "execution",
        "region": "North America",
        "field": "Justice",
    },
    {
        "headline": "26 die in Fujian tunnel truck fire",
        "brief": "A lorry burned in the 2.4 km Jikeng tunnel; most "
                 "of the 26 dead were on a bus trapped behind it.",
        "source": "Xinhua · CCTV · Reuters",
        "badge": "REPORTED",
        "figure": "26",
        "scene": "tunnel",
        "region": "Asia",
        "field": "Disaster",
    },
    {
        "headline": "All-day power cuts across Ukraine",
        "brief": "Ukrenergo runs round-the-clock hourly outages "
                 "after the strikes; Zaporizhzhia is on diesel for "
                 "the 28th time.",
        "source": "Ukrenergo · IAEA · ISW",
        "badge": "OFFICIAL",
        "figure": "28th",
        "scene": "power",
        "region": "Europe",
        "field": "Energy",
    },
    {
        "headline": "Floods swamp Gaza tent camps",
        "brief": "12 camps flooded as rain batters the strip; 1.4M "
                 "people live in tents, and the WHO counts 570 "
                 "meningitis cases.",
        "source": "Al Jazeera · WHO",
        "badge": "REPORTED",
        "figure": "1.4M",
        "scene": "rain",
        "region": "Middle East",
        "field": "Health",
    },
    {
        "headline": "SpiceJet halts flights for six days",
        "brief": "The cash-strapped carrier suspends scheduled "
                 "flights 5–10 Dec amid soaring jet-fuel costs; "
                 "charters still run.",
        "source": "PTI · The Hindu · India Today",
        "badge": "CONFIRMED",
        "figure": "6 days",
        "scene": "plane",
        "region": "South Asia",
        "field": "Aviation",
    },
    {
        "headline": "Bitcoin crashes to $42,000",
        "brief": "Lowest since Jan 2024; ~$3.8B liquidated as a "
                 "quantum-crypto scare bites and the crash enters "
                 "day two.",
        "source": "CoinGlass · CoinDesk",
        "badge": "REPORTED",
        "figure": "$42K",
        "scene": "bitcoin",
        "region": "Global",
        "field": "Markets",
    },
    {
        "headline": "Fire bans grip Sydney in 40°C heat",
        "brief": "Dry north-westerlies and El Niño heat keep "
                 "Greater Sydney and NSW under extreme fire danger, "
                 "bans in force.",
        "source": "NSW RFS · BoM",
        "badge": "OFFICIAL",
        "figure": "40°",
        "scene": "heat",
        "region": "Oceania",
        "field": "Weather",
    },
    {
        "headline": "24th Doha Forum opens in Qatar",
        "brief": "'Redefining Global Trust' draws leaders from 126 "
                 "countries to Doha for two days as the Iran war "
                 "reshapes the Gulf.",
        "source": "Euronews · Gulf Times",
        "badge": "SCHEDULED",
        "figure": None,
        "scene": "doha",
        "region": "Middle East",
        "field": "Diplomacy",
    },
    {
        "headline": "González & Machado rally at Coromoto",
        "brief": "Back from exile in Spain, Edmundo González joins "
                 "María Corina Machado at Guanare's patron-saint "
                 "rally.",
        "source": "AP · El País",
        "badge": "SCHEDULED",
        "figure": "321",
        "scene": "pilgrimage",
        "region": "South America",
        "field": "Politics",
    },
]

ALSO = [
    {
        "text": "World Soil Day marked around the world",
        "source": "UN",
        "region": "Global",
        "field": "Environment",
    },
    {
        "text": "MI6: 600,000+ Russian troops killed in the Ukraine war",
        "source": "MI6",
        "region": "Europe",
        "field": "War",
    },
    {
        "text": "CAT 2026 answer key released by IIM Indore",
        "source": "IIM Indore",
        "region": "South Asia",
        "field": "Education",
    },
    {
        "text": "Côte d'Ivoire sets new penalties for gold panning, xenophobia, rape",
        "source": "Linfodrome",
        "region": "Africa",
        "field": "Justice",
    },
    {
        "text": "Nigeria's INEC offers downloadable voter cards ahead of polls",
        "source": "Punch",
        "region": "Africa",
        "field": "Politics",
    },
    {
        "text": "Santa from Rovaniemi meets visitors at Gardens by the Bay, Singapore",
        "source": "Scandasia",
        "region": "Asia",
        "field": "Culture",
    },
    {
        "text": "Kashmir wet spell runs into Saturday after Friday rain and snow",
        "source": "MeT",
        "region": "South Asia",
        "field": "Weather",
    },
    {
        "text": "Gales and hail batter KwaZulu-Natal; warnings stay up",
        "source": "SAWS",
        "region": "Africa",
        "field": "Weather",
    },
    {
        "text": "Gatwick Express runs no trains today for engineering works",
        "source": "National Rail",
        "region": "Europe",
        "field": "Transport",
    },
    {
        "text": "Chelsea host Liverpool in the Premier League's early kick-off",
        "source": "Premier League",
        "region": "Europe",
        "field": "Sport",
    },
    {
        "text": "Meloni moves her Atreju speech to today, 18:00 CET, before a US trip",
        "source": "Pollar",
        "region": "Europe",
        "field": "Politics",
    },
    {
        "text": "Transcript of Huang's closed-door Congress testimony released",
        "source": "The Guardian",
        "region": "North America",
        "field": "Tech",
    },
    {
        "text": "Eurostar skips Rotterdam all weekend for Dutch engineering works",
        "source": "NS International",
        "region": "Europe",
        "field": "Transport",
    },
    {
        "text": "A-League: Wanderers host Perth Glory at 19:40 AEDT",
        "source": "A-League",
        "region": "Oceania",
        "field": "Sport",
    },
    {
        "text": "World's largest wildlife crossing opens over US 101, California",
        "source": "Inshorts",
        "region": "North America",
        "field": "Environment",
    },
    {
        "text": "India, Bangladesh close joint boundary conference in Delhi",
        "source": "NewKerala",
        "region": "South Asia",
        "field": "Diplomacy",
    },
    {
        "text": "US measles cases hit 6,943 in 2026, the most since 1991",
        "source": "NewKerala",
        "region": "North America",
        "field": "Health",
    },
    {
        "text": "Bronze eyes a 150th cap as the Lionesses face Ukraine",
        "source": "England Football",
        "region": "Europe",
        "field": "Sport",
    },
]

# Real UTC times, ALL 5 Dec, each verified against its source.
TIMELINE = [
    {"time": "00:29", "text": "Riyadh down"},
    {"time": "01:56", "text": "BTC dips"},
    {"time": "08:00", "text": "Gambia opens"},
    {"time": "16:00", "text": "Coromoto"},
    {"time": "17:00", "text": "Gambia closes"},
    {"time": "19:00", "text": "Fort Hood"},
]

DATECHECK = [
    "FRI 4 DEC — payrolls −6,000 · Bolton jailed 6 months · Brent "
    "$91.63 Friday close · Papua toll 62 · Italy strike",
    "FRI 4 DEC — Cuba leaflet drop · Lebanon grenade · Sarov blast "
    "kills 5 · Fujairah tanker fire · Mercosur summit",
    "NOT 5 DEC — RBI call · Kuno release · Nepal · Mauritania "
    "boat · Yoon · Putin–Modi · Gambia results Sun",
]

# Pins for the numbered stories: heroes 1-3, cards 4-13. lon/lat are
# approximate city locations.
PINS = [
    {"n": 1, "lon": -16.58, "lat": 13.45},
    {"n": 2, "lon": 30.52, "lat": 50.45},
    {"n": 3, "lon": 62.40, "lat": 28.90},
    {"n": 4, "lon": 46.68, "lat": 24.71},
    {"n": 5, "lon": -97.78, "lat": 31.13},
    {"n": 6, "lon": 120.20, "lat": 27.30},
    {"n": 7, "lon": 34.90, "lat": 48.46},
    {"n": 8, "lon": 34.28, "lat": 31.42},
    {"n": 9, "lon": 72.88, "lat": 19.08},
    {"n": 10, "lon": -74.00, "lat": 40.71},
    {"n": 11, "lon": 151.21, "lat": -33.87},
    {"n": 12, "lon": 51.53, "lat": 25.29},
    {"n": 13, "lon": -69.74, "lat": 9.04},
]

# Region tally, in the order the footer prints it. Filled by counts().
REGION_TALLY = {}


def counts():
    """Counts computed from the same data the page draws, so the masthead
    can never disagree with the lists. Validates pin coverage and warns
    about any region carried by a single story."""
    global REGION_TALLY
    items = list(HEROES) + list(CARDS) + list(ALSO)
    regions = {}
    fields = set()
    for it in items:
        regions[it["region"]] = regions.get(it["region"], 0) + 1
        fields.add(it["field"])
    REGION_TALLY = dict(sorted(
        regions.items(), key=lambda kv: (-kv[1], kv[0])))
    for region, n in regions.items():
        if n < 2:
            print(f"WARNING: region {region!r} has only {n} story")
    n_carded = len(HEROES) + len(CARDS)
    if len(PINS) != n_carded:
        raise ValueError(f"{len(PINS)} pins for {n_carded} carded stories")
    if sorted(p["n"] for p in PINS) != list(range(1, n_carded + 1)):
        raise ValueError("pins must be numbered 1..N over the carded stories")
    if len(KPIS) != 6:
        raise ValueError("BY THE NUMBERS needs exactly 6 figures")
    if not 5 <= len(TIMELINE) <= 9:
        raise ValueError(
            f"timeline needs 5–9 entries, has {len(TIMELINE)}")
    return {
        "stories": len(items),
        "regions": len(regions),
        "fields": len(fields),
        "scenes": n_carded,
        "cards": len(CARDS),
        "also": len(ALSO),
    }
