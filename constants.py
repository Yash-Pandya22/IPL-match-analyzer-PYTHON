"""Shared reference data and name-normalising helpers (user-defined module)."""
import re

# Columns every matches.csv must contain (works for the 2008-2020 and 2008-2024 Kaggle versions)
REQUIRED_COLUMNS = ("season", "team1", "team2", "toss_winner",
                    "toss_decision", "winner", "venue", "player_of_match")

TEAM_COLUMNS = ("team1", "team2", "toss_winner", "winner")

# lower-case spelling found in the data (or a short code typed by the user) -> canonical name
TEAM_ALIASES = {
    "delhi daredevils": "Delhi Capitals",
    "delhi capitals": "Delhi Capitals",
    "kings xi punjab": "Punjab Kings",
    "punjab kings": "Punjab Kings",
    "royal challengers bangalore": "Royal Challengers Bengaluru",
    "royal challengers bengaluru": "Royal Challengers Bengaluru",
    "rising pune supergiant": "Rising Pune Supergiants",
    "rising pune supergiants": "Rising Pune Supergiants",
    "pune warriors india": "Pune Warriors",
    "pune warriors": "Pune Warriors",
    # short codes, handy when typing in the menu
    "csk": "Chennai Super Kings", "mi": "Mumbai Indians",
    "rcb": "Royal Challengers Bengaluru", "kkr": "Kolkata Knight Riders",
    "srh": "Sunrisers Hyderabad", "dc": "Delhi Capitals",
    "pbks": "Punjab Kings", "kxip": "Punjab Kings", "rr": "Rajasthan Royals",
    "gt": "Gujarat Titans", "lsg": "Lucknow Super Giants",
}

# key = lower-case venue with the part after the first comma and all dots removed
VENUE_ALIASES = {
    "m chinnaswamy stadium": "M Chinnaswamy Stadium",
    "mchinnaswamy stadium": "M Chinnaswamy Stadium",
    "feroz shah kotla": "Arun Jaitley Stadium",
    "feroz shah kotla ground": "Arun Jaitley Stadium",
    "arun jaitley stadium": "Arun Jaitley Stadium",
    "punjab cricket association stadium": "Punjab Cricket Association IS Bindra Stadium",
    "punjab cricket association is bindra stadium": "Punjab Cricket Association IS Bindra Stadium",
    "is bindra stadium": "Punjab Cricket Association IS Bindra Stadium",
    "ma chidambaram stadium": "MA Chidambaram Stadium",
    "m a chidambaram stadium": "MA Chidambaram Stadium",
    "rajiv gandhi international stadium": "Rajiv Gandhi International Stadium",
    "rajiv gandhi international cricket stadium": "Rajiv Gandhi International Stadium",
    "sardar patel stadium": "Narendra Modi Stadium",
    "narendra modi stadium": "Narendra Modi Stadium",
    "subrata roy sahara stadium": "Maharashtra Cricket Association Stadium",
    "maharashtra cricket association stadium": "Maharashtra Cricket Association Stadium",
    "zayed cricket stadium": "Sheikh Zayed Stadium",
    "sheikh zayed stadium": "Sheikh Zayed Stadium",
    "wankhede stadium": "Wankhede Stadium",
    "eden gardens": "Eden Gardens",
}

NO_RESULT_WORDS = {"", "nan", "none", "na", "n/a", "no result", "no_result", "abandoned"}


def _squash(text):
    """Trim and collapse repeated whitespace."""
    return " ".join(str(text).split())


def normalize_team(name):
    """Return the canonical franchise name for any spelling / short code."""
    clean = _squash(name)
    return TEAM_ALIASES.get(clean.lower(), clean)


def normalize_venue(name):
    """Drop the city suffix and map spelling variants to one canonical venue."""
    base = _squash(name).split(",")[0].strip()
    key = base.lower().replace(".", "")
    key = " ".join(key.split())
    return VENUE_ALIASES.get(key, base)


def season_from_text(text):
    """'2008' -> 2008 ; '2007/08' -> 2008 (fallback when the date column is unusable)."""
    match = re.search(r"(\d{4})(?:/(\d{2}))?", str(text))
    if not match:
        return None
    year = int(match.group(1))
    return year + 1 if match.group(2) else year
