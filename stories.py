# Story data for Saturday 5 December 2026 — V3 FREEZE.
# V1 gathered from a wire sweep Sat 5 Dec 2026, 03:00-06:15 UTC; V2 added
# an evening re-check (08:00-09:00 UTC); V3 (21:35 UTC) re-picks the
# heroes and cards to the measured top-2 profile of this board.
# STRICT RULE: the EVENT date governs, not the wire/report date.
# Friday events reported in Saturday editions are DATECHECK traps, never
# cards — with one framed exception: the Fujian tunnel fire, which CCTV
# reported Saturday (Reuters dateline 5 Dec), is carded AS a Saturday
# report and the date-check no longer lists it.
#
# V3 changes vs V2:
# - Heroes re-picked: H1 GAMBIA (marble vote; was card 9), H2 RIYADH
#   (Houthi ballistic missile + drone intercepted early Saturday; new),
#   H3 FORT HOOD (kept, redrawn at tall hero scale).
# - Ukraine's Air Force count drops to card 5; power cuts stay card 4
#   and gain the 28th Zaporizhzhia blackout + Rosatom truce float.
# - Fujian tunnel fire (26 dead) promoted from the date-check to card 6.
# - New cards: Sydney total fire bans (10), KZN gales & hail (13).
# - Dropped to make room: Patriots unsigned, Bronze's 150th cap (now an
#   ALSO brief), OpenAI revenue. Bitcoin figures updated ($42,000,
#   -17%/24h, $3.8bn liquidated).
# - KPI strip leads with the day's biggest figure, 1.1M+ Gambia voters.
#
# Text budgets (enforced by draw.py, which raises on overflow):
# hero headline <= ~28 chars, hero sub <= 2 lines, hero WHY <= ~52;
# card headline <= ~38, card WHY <= ~57; ALSO <= ~85 incl. source;
# KPI label <= ~31; timeline total <= ~170; date-check <= 3 lines.

KPIS = [
    {"num": "1.1M+", "label": "Gambia voters registered", "story": 1},
    {"num": "3rd", "label": "night Riyadh is targeted", "story": 2},
    {"num": "28th", "label": "Zaporizhzhia blackout", "story": 4},
    {"num": "65", "label": "yrs since a military execution", "story": 3},
    {"num": "26", "label": "dead in Fujian tunnel fire", "story": 6},
    {"num": "40°", "label": "Sydney heat, total fire bans", "story": 10},
]

HEROES = [
    {
        "headline": "GAMBIA VOTES BY MARBLE",
        "sub": "1.1M+ voters; Darboe and Bensouda challenge "
               "Barrow's third-term bid",
        "why": "Only the second vote since Jammeh's 2017 ouster.",
        "figure": "1.1M+",
        "source": "Reuters",
        "badge": "SCHEDULED",
        "scene": "marbles",
        "region": "Africa",
        "field": "Politics",
    },
    {
        "headline": "RIYADH MISSILE DOWNED",
        "sub": "Ballistic missile and drone intercepted early "
               "Saturday; alert stood down",
        "why": "Third night in a row Riyadh is targeted.",
        "figure": "3rd",
        "source": "Reuters",
        "badge": "REPORTED",
        "scene": "intercept",
        "region": "Middle East",
        "field": "War",
    },
    {
        "headline": "FIRING SQUAD AT 1 P.M.",
        "sub": "Supreme Court clears Hasan's 1 p.m. CST execution",
        "why": "First US military execution since 1961.",
        "figure": "1961",
        "source": "Reuters",
        "badge": "SCHEDULED",
        "scene": "execution",
        "region": "North America",
        "field": "Justice",
    },
]

CARDS = [
    {
        "headline": "POWER CUTS ALL DAY IN UKRAINE",
        "why": "28th Zaporizhzhia blackout; Rosatom truce floated.",
        "source": "Ukrenergo",
        "badge": "OFFICIAL",
        "figure": "28th",
        "scene": "power",
        "region": "Europe",
        "field": "Energy",
    },
    {
        "headline": "ALL 25 MISSILES DOWNED",
        "why": "25 Kh-101 downed; 92 of 123 drones stopped.",
        "source": "Ukraine Air Force",
        "badge": "OFFICIAL",
        "figure": "25",
        "scene": "city_drones",
        "region": "Europe",
        "field": "War",
    },
    {
        "headline": "FUJIAN TUNNEL FIRE KILLS 26",
        "why": "CCTV reports Sat: truck fire traps bus, 26 dead.",
        "source": "Reuters",
        "badge": "REPORTED",
        "figure": "26",
        "scene": "tunnel",
        "region": "Asia",
        "field": "Disaster",
    },
    {
        "headline": "HOSTAGES HELD AT REKO DIQ MINE",
        "why": "Gunmen seized workers at Barrick's mine; rescue on.",
        "source": "CNN",
        "badge": "REPORTED",
        "figure": "5",
        "scene": "mine",
        "region": "South Asia",
        "field": "Security",
    },
    {
        "headline": "SPICEJET GROUNDS EVERY FLIGHT",
        "why": "All scheduled flights off 5-10 Dec; Dubai rights moved.",
        "source": "PTI",
        "badge": "CONFIRMED",
        "figure": "11",
        "scene": "plane",
        "region": "South Asia",
        "field": "Aviation",
    },
    {
        "headline": "BITCOIN CRASH ENTERS DAY TWO",
        "why": "Down 17% in 24h to $42,000; $3.8bn liquidated.",
        "source": "CoinGlass",
        "badge": "REPORTED",
        "figure": "$42K",
        "scene": "bitcoin",
        "region": "Global",
        "field": "Markets",
    },
    {
        "headline": "SYDNEY UNDER TOTAL FIRE BANS",
        "why": "Bans across Greater Sydney as heat nears 40°C.",
        "source": "NSW RFS",
        "badge": "OFFICIAL",
        "figure": "40°",
        "scene": "heat",
        "region": "Oceania",
        "field": "Weather",
    },
    {
        "headline": "DOHA FORUM OPENS TODAY",
        "why": "Iran war reshapes the Gulf as crises top the agenda.",
        "source": "Euronews",
        "badge": "SCHEDULED",
        "figure": None,
        "scene": "doha",
        "region": "Middle East",
        "field": "Diplomacy",
    },
    {
        "headline": "GONZÁLEZ AT COROMOTO",
        "why": "First outing together since his Thursday return.",
        "source": "AP",
        "badge": "SCHEDULED",
        "figure": "321",
        "scene": "pilgrimage",
        "region": "South America",
        "field": "Politics",
    },
    {
        "headline": "GALES AND HAIL BATTER KZN",
        "why": "Gales and hail lash KwaZulu-Natal; warnings up.",
        "source": "SA Weather Service",
        "badge": "REPORTED",
        "figure": None,
        "scene": "rain",
        "region": "Africa",
        "field": "Weather",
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
        "text": "International Volunteer Day marked today",
        "source": "UN",
        "region": "Global",
        "field": "Society",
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
        "text": "India women beat Nepal by 10 wickets to lead series 3-0",
        "source": "NewKerala",
        "region": "South Asia",
        "field": "Sport",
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
    {"time": "08:40", "text": "A-League KO"},
    {"time": "16:00", "text": "Coromoto"},
    {"time": "17:00", "text": "Gambia closes"},
    {"time": "19:00", "text": "Fort Hood"},
]

DATECHECK = [
    "FRI 4 DEC — payrolls −6,000 · Bolton jailed 6 months · Brent "
    "$91.63 Friday close · Papua toll 62 · Italy strike",
    "FRI 4 DEC — Cuba leaflet drop · Lebanon grenade · Sarov blast "
    "kills 5 · Fujairah tanker fire · Mercosur summit",
    "NOT 5 DEC — RBI call · Kuno release · Gaza · Nepal · Mauritania "
    "boat · Yoon · Putin–Modi · Gambia results Sun",
]

# Pins for the numbered stories: heroes 1-3, cards 4-13. lon/lat are
# approximate city locations.
PINS = [
    {"n": 1, "lon": -16.58, "lat": 13.45},
    {"n": 2, "lon": 46.68, "lat": 24.71},
    {"n": 3, "lon": -97.78, "lat": 31.13},
    {"n": 4, "lon": 34.90, "lat": 48.46},
    {"n": 5, "lon": 30.52, "lat": 50.45},
    {"n": 6, "lon": 120.20, "lat": 27.30},
    {"n": 7, "lon": 62.40, "lat": 28.90},
    {"n": 8, "lon": 72.88, "lat": 19.08},
    {"n": 9, "lon": -74.00, "lat": 40.71},
    {"n": 10, "lon": 151.21, "lat": -33.87},
    {"n": 11, "lon": 51.53, "lat": 25.29},
    {"n": 12, "lon": -69.74, "lat": 9.04},
    {"n": 13, "lon": 31.02, "lat": -29.85},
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
