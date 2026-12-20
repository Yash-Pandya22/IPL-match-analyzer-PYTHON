"""Matplotlib charts for Version 3 (horizontal bar, exploded pie, annotated line)."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import engine


def _save(fig, folder, name):
    Path(folder).mkdir(exist_ok=True)
    fig.tight_layout()
    path = Path(folder) / name
    fig.savefig(path, dpi=130)
    return str(path)


def bar_wins(df, folder):
    recs = sorted(engine.team_records(df), key=lambda r: r.won)
    fig, ax = plt.subplots(figsize=(9, 6))
    bars = ax.barh([r.team for r in recs], [r.won for r in recs], color="#2a9d8f")
    ax.bar_label(bars, padding=3)
    ax.set_title("Wins by Each IPL Team (all seasons)")
    ax.set_xlabel("Matches won")
    ax.set_ylabel("Team")
    return _save(fig, folder, "wins_by_team.png")


def pie_toss(df, folder):
    t = engine.toss_result(df)
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie([t.won, t.lost], labels=[f"Toss winner won ({t.won})", f"Toss winner lost ({t.lost})"],
           autopct="%1.1f%%", explode=(0.06, 0), startangle=140, colors=["#e9c46a", "#e76f51"],
           wedgeprops={"edgecolor": "white"})
    ax.set_title("Toss Winner: Won or Lost the Match?")
    return _save(fig, folder, "toss_pie.png")


def line_seasons(df, folder):
    years, counts = engine.season_counts(df)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(years, counts, marker="o", color="#264653")
    peak = int(np.argmax(counts))
    ax.annotate(f"peak: {counts[peak]}", (years[peak], counts[peak]),
                textcoords="offset points", xytext=(0, 10), ha="center")
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=45)
    ax.set_title("Matches Played in Each IPL Season")
    ax.set_xlabel("Season (year)")
    ax.set_ylabel("Matches played")
    ax.grid(alpha=0.3)
    return _save(fig, folder, "matches_per_season.png")


def make_all(df, folder="charts", show=True):
    paths = [bar_wins(df, folder), pie_toss(df, folder), line_seasons(df, folder)]
    if show:
        plt.show()
    return paths
