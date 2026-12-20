"""Analysis engine: dataclasses + tuples + Counter + NumPy. No printing, no input()."""
from collections import Counter
from dataclasses import dataclass

import numpy as np
import pandas as pd

from constants import (NO_RESULT_WORDS, REQUIRED_COLUMNS, TEAM_COLUMNS,
                       normalize_team, normalize_venue, season_from_text)


# ------------------------------------------------------------------ result containers
def _pct(part, whole):
    return round(float(part) * 100 / whole, 2) if whole else 0.0


@dataclass(frozen=True)
class TeamRecord:
    team: str
    played: int
    won: int

    @property
    def win_pct(self):
        return _pct(self.won, self.played)


@dataclass(frozen=True)
class TossResult:
    total: int
    won: int

    @property
    def lost(self):
        return self.total - self.won

    @property
    def pct(self):
        return _pct(self.won, self.total)


@dataclass(frozen=True)
class VenueResult:
    venue: str
    total: int
    bat: int

    @property
    def field(self):
        return self.total - self.bat

    @property
    def bat_pct(self):
        return _pct(self.bat, self.total)

    @property
    def field_pct(self):
        return _pct(self.field, self.total)


@dataclass(frozen=True)
class H2HResult:
    team_a: str
    team_b: str
    played: int
    a_won: int
    b_won: int

    @property
    def no_result(self):
        return self.played - self.a_won - self.b_won


# ------------------------------------------------------------------ loading / cleaning
def read_matches(path):
    """Returns the raw DataFrame. FileNotFoundError / ValueError for the caller to handle."""
    try:
        raw = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        raise ValueError("file is empty")
    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError("missing column(s): " + ", ".join(missing))
    return raw


def describe(raw):
    """(rows, columns, [(name, dtype, n_missing), ...])"""
    schema = [(c, str(raw[c].dtype), int(raw[c].isna().sum())) for c in raw.columns]
    return len(raw), len(raw.columns), schema


def clean(raw):
    """Returns (clean_df, notes). Uses dictionary look-ups built from the unique values."""
    notes = []
    df = raw.drop_duplicates().copy()
    notes.append(f"duplicates removed      : {len(raw) - len(df)}")

    team_map = {t: normalize_team(t) for col in TEAM_COLUMNS for t in df[col].dropna().unique()}
    for col in TEAM_COLUMNS:
        df[col] = df[col].map(team_map)
    renamed = sum(1 for old, new in team_map.items() if old != new)
    notes.append(f"team spellings merged   : {renamed}")

    venue_map = {v: normalize_venue(v) for v in df["venue"].dropna().unique()}
    notes.append(f"venue spellings merged  : {len(venue_map) - len(set(venue_map.values()))}"
                 f" (+ city suffixes removed)")
    df["venue"] = df["venue"].map(venue_map).fillna("Unknown Venue")

    blank = df["winner"].astype(str).str.strip().str.lower().isin(NO_RESULT_WORDS)
    df.loc[blank, "winner"] = np.nan
    notes.append(f"matches with no winner  : {int(df['winner'].isna().sum())} (excluded from win %)")

    notes.append(f"player of match filled  : {int(df['player_of_match'].isna().sum())} -> 'Unknown'")
    df["player_of_match"] = df["player_of_match"].fillna("Unknown")
    df["toss_decision"] = df["toss_decision"].astype(str).str.strip().str.lower()

    if "date" in df.columns:
        year = pd.to_datetime(df["date"], errors="coerce").dt.year
    else:
        year = pd.Series(np.nan, index=df.index)
    df["season"] = year.fillna(df["season"].map(season_from_text)).astype("Int64")
    notes.append("season                 : converted to one year per season")

    opponent = np.where(df["toss_winner"] == df["team1"], df["team2"], df["team1"])
    df["bat_first"] = np.where(df["toss_decision"] == "bat", df["toss_winner"], opponent)
    df.loc[df["toss_winner"].isna(), "bat_first"] = np.nan
    return df, notes


def decided(df):
    return df[df["winner"].notna()]


# ------------------------------------------------------------------ look-ups
def find_team(df, text):
    wanted = normalize_team(text).lower()
    names = set(df["team1"].dropna()) | set(df["team2"].dropna())
    return next((t for t in names if t.lower() == wanted), None)


def find_venues(df, text):
    text = text.strip().lower()
    names = sorted(df["venue"].unique())
    exact = [v for v in names if v.lower() == text]
    return exact or [v for v in names if text and text in v.lower()]


# ------------------------------------------------------------------ analyses
def team_records(df):
    """Requirement 3. Counter-based; returns list[TeamRecord] sorted by win %."""
    played, won = Counter(), Counter()
    d = decided(df)
    for t1, t2, w in zip(d["team1"], d["team2"], d["winner"]):
        played[t1] += 1
        played[t2] += 1
        won[w] += 1
    rows = [TeamRecord(t, played[t], won[t]) for t in played]
    return sorted(rows, key=lambda r: (r.win_pct, r.played), reverse=True)


def toss_result(df):
    """Requirement 4 (NumPy comparison of two arrays)."""
    d = decided(df)
    same = d["toss_winner"].to_numpy() == d["winner"].to_numpy()
    return TossResult(total=len(d), won=int(np.sum(same)))


def toss_by_decision(df):
    """Bonus: how often does the toss winner win after choosing to bat / to field? -> dict"""
    d = decided(df)
    out = {}
    for choice in ("bat", "field"):
        sub = d[d["toss_decision"] == choice]
        out[choice] = TossResult(total=len(sub), won=int((sub["toss_winner"] == sub["winner"]).sum()))
    return out


def venue_result(df, venue):
    """Requirement 5."""
    d = decided(df[df["venue"] == venue])
    return VenueResult(venue, len(d), int(np.sum(d["winner"].to_numpy() == d["bat_first"].to_numpy())))


def top_players(df, n=10):
    """Requirement 6 -> list of (player, awards) tuples."""
    counter = Counter(p for p in df["player_of_match"] if p != "Unknown")
    return counter.most_common(n)


def head_to_head(df, a, b):
    """Requirement 7."""
    pair = df[df["team1"].isin((a, b)) & df["team2"].isin((a, b)) & (df["team1"] != df["team2"])]
    return H2HResult(a, b, len(pair), int((pair["winner"] == a).sum()), int((pair["winner"] == b).sum()))


def season_counts(df):
    """Requirement for the line chart -> (years_array, counts_array)."""
    counts = df.groupby("season").size()
    return counts.index.to_numpy(dtype=int), counts.to_numpy()


# ------------------------------------------------------------------ report
def summary_rows(df):
    """Single source of truth for the report: list of (section, item, value) tuples."""
    rows = [("Dataset", "Matches", len(df)),
            ("Dataset", "First season", int(df["season"].min())),
            ("Dataset", "Last season", int(df["season"].max()))]
    for r in team_records(df):
        rows.append(("Teams", r.team, f"played={r.played}; won={r.won}; win%={r.win_pct:.2f}"))
    t = toss_result(df)
    rows += [("Toss", "Matches with a winner", t.total), ("Toss", "Toss winner won", t.won),
             ("Toss", "Toss winner lost", t.lost), ("Toss", "Toss winner win %", f"{t.pct:.2f}")]
    for choice, res in toss_by_decision(df).items():
        rows.append(("Toss by decision", f"Chose to {choice}", f"{res.total} matches; toss winner won {res.pct:.2f}%"))
    for v in sorted(df["venue"].unique()):
        r = venue_result(df, v)
        rows.append(("Venues", v, f"bat first {r.bat} ({r.bat_pct:.2f}%); field first {r.field} ({r.field_pct:.2f}%)"))
    for i, (p, n) in enumerate(top_players(df), 1):
        rows.append(("Top 10 Player of the Match", f"{i}. {p}", n))
    return rows
