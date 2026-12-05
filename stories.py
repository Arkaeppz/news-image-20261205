# Story data for Saturday 5 December 2026 — V2 FREEZE.
# V1 gathered from a wire sweep Sat 5 Dec 2026, 03:00-06:15 UTC; V2 adds
# an evening re-check (08:00-09:00 UTC) before freezing the list.
# STRICT RULE: the EVENT date governs, not the wire/report date.
# Friday events reported in Saturday editions are DATECHECK traps, never
# cards.
#
# Evening-check changes vs V1:
# - Ukraine's Air Force statement LANDED Saturday morning (as of 10:00
#   local): all 25 Kh-101 cruise missiles downed or suppressed, 92 of
#   123 strike drones stopped, hits at 36 locations. Ukraine is HERO 1;
#   Venezuela drops to a card. Ukrenergo's round-the-clock power cuts
#   for 5 Dec (announced Fri evening, in force all Saturday) are a card.
# - SpiceJet carded: all scheduled flights paused 5-10 Dec (announced
#   Fri), Dubai check-in barred over unpaid dues, its 11 daily Dubai
#   flight rights reassigned to rivals (PTI).
# - Reko Diq carded: Friday-night attack, hostage crisis and rescue
#   operation running through Saturday; 5 killed (CNN).
# - Bitcoin carded: the crash's second day is Saturday — $44,586 at
#   06:44 UTC, ~$4bn liquidated in 24h (CoinStats/CoinGlass).
# - Fort Hood stays SCHEDULED (19:00 UTC): the Supreme Court cleared
#   the execution on Friday; the sub now says so.
#
# Text budgets (enforced by draw.py, which raises on overflow):
# hero headline <= ~28 chars, hero sub <= ~55, hero WHY <= ~58;
# card headline <= ~38, card WHY <= ~62; ALSO <= ~85 incl. source;
# KPI label <= ~32; timeline total <= ~170; date-check <= 3 lines.

KPIS = [
    {"num": "25", "label": "Kh-101 cruise missiles downed", "story": 1},
    {"num": "5", "label": "killed in Reko Diq mine attack", "story": 5},
    {"num": "11", "label": "Dubai flight rights reassigned", "story": 6},
    {"num": "60", "label": "Patriot missiles unsigned", "story": 7},
    {"num": "1.1m", "label": "Gambia voters registered", "story": 9},
    {"num": "$4B", "label": "crypto bets liquidated, 24h", "story": 11},
]

HEROES = [
    {
        "headline": "ALL 25 MISSILES DOWNED",
        "sub": "Air Force: 92 of 123 drones also stopped overnight",
        "why": "Strikes still hit 36 sites; grid cuts run all day.",
        "figure": "25",
        "source": "Ukraine Air Force",
        "badge": "OFFICIAL",
        "scene": "city_drones",
        "region": "Europe",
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
    {
        "headline": "SYDNEY'S HEAT BREAKS",
        "sub": "Coast cools to 27°C after Friday's 41.1°C peak",
        "why": "Bushfire season opens; fire danger stays high.",
        "figure": "27°C",
        "source": "Reuters",
        "badge": "CONFIRMED",
        "scene": "heat",
        "region": "Oceania",
        "field": "Weather",
    },
]

CARDS = [
    {
        "headline": "POWER CUTS ALL DAY IN UKRAINE",
        "why": "Ukrenergo orders round-the-clock cuts in most regions.",
        "source": "Ukrenergo",
        "badge": "OFFICIAL",
        "figure": "24H",
        "scene": "power",
        "region": "Europe",
        "field": "Energy",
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
        "headline": "60 PATRIOTS STILL UNSIGNED",
        "why": "Kyiv rations its best shield as Russian barrages grow.",
        "source": "NBC News",
        "badge": "REPORTED",
        "figure": "60",
        "scene": "missile",
        "region": "North America",
        "field": "Defence",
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
        "headline": "GAMBIA VOTES FOR PRESIDENT",
        "why": "Barrow seeks a third term; 66 ECOWAS observers watch.",
        "source": "ECOWAS",
        "badge": "SCHEDULED",
        "figure": "66",
        "scene": "flag",
        "region": "Africa",
        "field": "Politics",
    },
    {
        "headline": "BRONZE EYES 150TH CAP",
        "why": "Win over Ukraine seals a 2027 World Cup place.",
        "source": "England Football",
        "badge": "SCHEDULED",
        "figure": "150",
        "scene": "flag",
        "region": "Europe",
        "field": "Sport",
    },
    {
        "headline": "BITCOIN CRASH ENTERS DAY TWO",
        "why": "$4bn in leveraged bets force-closed within 24 hours.",
        "source": "CoinStats",
        "badge": "REPORTED",
        "figure": "$4B",
        "scene": "bitcoin",
        "region": "Global",
        "field": "Markets",
    },
    {
        "headline": "OPENAI REVENUE NEARS $50B",
        "why": "Annualised revenue reportedly hits $50bn.",
        "source": "TechCrunch",
        "badge": "REPORTED",
        "figure": "$50B",
        "scene": "money",
        "region": "North America",
        "field": "Tech",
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
        "text": "Sydney heatwave warning holds until Monday",
        "source": "BoM",
        "region": "Oceania",
        "field": "Weather",
    },
    {
        "text": "Ghana's CADEG urges TVET partnerships",
        "source": "Citi Newsroom",
        "region": "Africa",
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
        "text": "Danish Christmas Bazaar opens in Bangkok at 11:00 local",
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
]

# Real UTC times, ALL 5 Dec, each verified against its source.
TIMELINE = [
    {"time": "01:56", "text": "BTC dips"},
    {"time": "08:00", "text": "Gambia opens"},
    {"time": "08:40", "text": "A-League KO"},
    {"time": "16:00", "text": "Coromoto"},
    {"time": "17:00", "text": "Gambia closes"},
    {"time": "17:30", "text": "Lionesses–Ukraine"},
    {"time": "19:00", "text": "Fort Hood"},
]

DATECHECK = [
    "FRI 4 DEC — Brent crude closes $91.63 (Friday's close, not today's) · "
    "Bolton jailed 6 months · Fujian tunnel fire kills 26 · Papua toll "
    "hits 62 · F-16 down near Hormuz, pilot rescued",
    "FRI 4 DEC — Italy's 24h general strike · Lagarde to lead WEF · "
    "Mercosur summit · Fujairah tanker fire · THU 3 DEC — Sarov nuclear "
    "centre blast kills 5 · Mahama AU levy",
    "NOT YET — Gambia results Sun night · Chess Game 10 Sun · SMAT final "
    "Sun · Eisenkot deadline Sun · SpiceJet grounded to 10 Dec · 6 DEC "
    "items excluded",
]

# Pins for the numbered stories: heroes 1-3, cards 4-13. lon/lat are
# approximate city locations.
PINS = [
    {"n": 1, "lon": 30.52, "lat": 50.45},
    {"n": 2, "lon": -97.78, "lat": 31.13},
    {"n": 3, "lon": 151.21, "lat": -33.87},
    {"n": 4, "lon": 34.90, "lat": 48.46},
    {"n": 5, "lon": 62.40, "lat": 28.90},
    {"n": 6, "lon": 72.88, "lat": 19.08},
    {"n": 7, "lon": -77.04, "lat": 38.90},
    {"n": 8, "lon": -69.74, "lat": 9.04},
    {"n": 9, "lon": -16.58, "lat": 13.45},
    {"n": 10, "lon": -0.28, "lat": 51.56},
    {"n": 11, "lon": -74.00, "lat": 40.71},
    {"n": 12, "lon": -122.41, "lat": 37.77},
    {"n": 13, "lon": 51.53, "lat": 25.29},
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
