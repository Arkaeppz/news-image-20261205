# Story data for Saturday 5 December 2026 — FREEZE version.
# Gathered from a fresh wire sweep Sat 5 Dec 2026, 03:00-06:15 UTC.
# STRICT RULE: the EVENT date governs, not the wire/report date.
# Friday events reported in Saturday editions are DATECHECK traps, never
# cards. Ukraine's Air Force morning statement had NOT landed by the
# freeze (06:15 UTC); the overnight Kyiv hits are the Friday-evening
# attack (2 killed, 12 injured) reported overnight, so Ukraine sits in
# DATECHECK and the Hegseth card only. If the statement lands with a
# Saturday count before the build closes, promote Ukraine to H1.
#
# Text budgets (enforced by draw.py, which raises on overflow):
# hero headline <= ~28 chars, hero sub <= ~55, hero WHY <= ~58;
# card headline <= ~38, card WHY <= ~62; ALSO <= ~85 incl. source;
# KPI label <= ~32; timeline total <= ~170; date-check <= 3 lines.

KPIS = [
    {"num": "27°C", "label": "Sydney's Saturday top"},
    {"num": "60", "label": "Patriot missiles unsigned"},
    {"num": "150", "label": "Bronze's England caps"},
    {"num": "1.1m", "label": "Gambia voters registered"},
    {"num": "321", "label": "Venezuela political prisoners"},
    {"num": "$50B", "label": "OpenAI revenue, reported"},
]

HEROES = [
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
    {
        "headline": "FIRING SQUAD AT 1 P.M.",
        "sub": "Nidal Hasan dies by firing squad at 1 p.m. CST",
        "why": "First US military execution since 1961.",
        "figure": "1961",
        "source": "Reuters",
        "badge": "SCHEDULED",
        "scene": "court",
        "region": "North America",
        "field": "Justice",
    },
    {
        "headline": "GONZÁLEZ AT COROMOTO",
        "sub": "Opposition pair due at pilgrimage in Guanare",
        "why": "First outing together since his Thursday return.",
        "figure": "321",
        "source": "AP",
        "badge": "SCHEDULED",
        "scene": "pilgrimage",
        "region": "South America",
        "field": "Politics",
    },
]

CARDS = [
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
        "scene": "globe",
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
]

# Real UTC times, ALL 5 Dec, each verified against its source.
TIMELINE = [
    {"time": "08:00", "text": "Gambia polls open"},
    {"time": "08:40", "text": "A-League kick-off"},
    {"time": "16:00", "text": "Coromoto pilgrimage"},
    {"time": "17:30", "text": "Lionesses–Ukraine"},
    {"time": "19:00", "text": "Fort Hood execution"},
]

DATECHECK = [
    "FRI 4 DEC — F-16 down near Hormuz, pilot rescued · Tuam: 21 more remains "
    "(130) · Burnham–Macron call fake · Holiday pardoned · Sweden cabinet "
    "sworn in · Kyiv: 2 killed, 12 hurt",
    "FRI 4 DEC — Italy's 24h general strike · Lagarde to lead WEF · Trappes "
    "tribute · DWP sites back · Manipur speech · Bhutan chiefs meet · "
    "Mercosur summit · Fujairah tanker fire",
    "THU 3 DEC — Mahama AU levy · Kindiki DP warning · Clipper flyby · Gaza "
    "floods · Houthi strike · NOT YET: Gambia results · Fort Hood outcome · "
    "SMAT final Sun · Chess Game 10 Sun",
]

# Pins for the numbered stories: heroes 1–3, cards 4–8. lon/lat are
# approximate city locations.
PINS = [
    {"n": 1, "lon": 151.21, "lat": -33.87},
    {"n": 2, "lon": -97.78, "lat": 31.13},
    {"n": 3, "lon": -69.74, "lat": 9.04},
    {"n": 4, "lon": -77.04, "lat": 38.90},
    {"n": 5, "lon": -16.58, "lat": 13.45},
    {"n": 6, "lon": -0.28, "lat": 51.56},
    {"n": 7, "lon": -122.41, "lat": 37.77},
    {"n": 8, "lon": 51.53, "lat": 25.29},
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
