"""IPL Match Analyzer - Version 3: dataclasses, tuples, Counter, NumPy.
Run:  python main.py            or   python main.py --data path/to/matches.csv
"""
import argparse
import csv

import engine
import viz


class Menu:
    """Menu defined as a tuple of (key, label, handler-name) entries."""

    def __init__(self, raw, df, notes):
        self.raw, self.df, self.notes = raw, df, notes
        self.entries = (("1", "Dataset overview", "overview"), ("2", "Team performance", "teams"),
                        ("3", "Toss analysis", "toss"), ("4", "Venue analysis", "venue"),
                        ("5", "Top Player of the Match winners", "players"),
                        ("6", "Head-to-head record", "h2h"), ("7", "Show charts", "charts"),
                        ("8", "Save report", "save"), ("0", "Exit", None))

    @staticmethod
    def ask(prompt):
        print(prompt)
        return input(">> ").strip()

    # ---- handlers ----
    def overview(self):
        rows, cols, schema = engine.describe(self.raw)
        print(f"\nRows: {rows} | Columns: {cols}\n")
        print(f"{'Column':<22}{'Type':<12}{'Missing':>8}")
        for name, dtype, miss in schema:
            print(f"{name:<22}{dtype:<12}{miss:>8}")
        print("\nCleaning summary")
        print("\n".join("  " + n for n in self.notes))

    def teams(self):
        print("\nOption 2: Team performance")
        print(f"{'Team':<30}{'Played':>7}{'Won':>5}{'Win %':>8}")
        for r in engine.team_records(self.df):
            print(f"{r.team:<30}{r.played:>7}{r.won:>5}{r.win_pct:>8.2f}")

    def toss(self):
        t = engine.toss_result(self.df)
        print("\nOption 3: Toss analysis")
        print(f"Matches with a winner      : {t.total}")
        print(f"Toss winner won the match  : {t.won}")
        print(f"Toss winner lost the match : {t.lost}")
        print(f"Toss winner win percentage : {t.pct:.2f}%")
        print("\nBy toss decision:")
        for choice, r in engine.toss_by_decision(self.df).items():
            print(f"  Chose to {choice:<5}: {r.total:>4} matches, toss winner won {r.pct:.2f}%")

    def venue(self):
        print("\nOption 4: Venue analysis")
        while True:
            text = self.ask("Enter venue name (or 'list'):")
            if text.lower() == "list":
                print("\n".join(sorted(self.df["venue"].unique())))
                continue
            found = engine.find_venues(self.df, text)
            if len(found) == 1:
                break
            print("Venue not found. Please try again." if not found
                  else "Be more specific:\n  " + "\n  ".join(found))
        r = engine.venue_result(self.df, found[0])
        print(f"\nVenue : {r.venue}")
        print(f"Matches with a winner : {r.total}")
        print(f"Won batting first     : {r.bat} ({r.bat_pct:.2f}%)")
        print(f"Won fielding first    : {r.field} ({r.field_pct:.2f}%)")

    def players(self):
        print("\nOption 5: Top 10 Player of the Match winners")
        for i, (name, n) in enumerate(engine.top_players(self.df), 1):
            print(f"{i:>2}. {name:<25}{n}")

    def _team(self, prompt):
        while True:
            team = engine.find_team(self.df, self.ask(prompt))
            if team:
                return team
            print("Team not found. Please try again.")

    def h2h(self):
        print("\nOption 6: Head-to-head record")
        a, b = self._team("Enter first team:"), self._team("Enter second team:")
        if a == b:
            print("Please choose two different teams.")
            return
        r = engine.head_to_head(self.df, a, b)
        print(f"\nMatches played : {r.played}")
        print(f"{a} won : {r.a_won}")
        print(f"{b} won : {r.b_won}")
        print(f"No result : {r.no_result}")

    def charts(self):
        print("Drawing charts (close the windows to continue)...")
        for p in viz.make_all(self.df):
            print("Saved", p)

    def save(self):
        name = self.ask("Enter file name (.txt or .csv):")
        if not name:
            print("File name cannot be empty.")
            return
        rows = engine.summary_rows(self.df)
        try:
            with open(name, "w", encoding="utf-8", newline="") as fh:
                if name.lower().endswith(".csv"):
                    writer = csv.writer(fh)
                    writer.writerow(("section", "item", "value"))
                    writer.writerows(rows)
                else:
                    fh.write("IPL MATCH ANALYZER - SUMMARY REPORT\n")
                    section = None
                    for sec, item, value in rows:
                        if sec != section:
                            fh.write(f"\n[{sec}]\n")
                            section = sec
                        fh.write(f"  {item}: {value}\n")
            print("Report saved to", name)
        except OSError as err:
            print("Could not save report:", err)

    # ---- loop ----
    def run(self):
        valid = {key: handler for key, _, handler in self.entries}
        while True:
            print("\n===== IPL MATCH ANALYZER =====")
            for key, label, _ in self.entries:
                print(f"{key}. {label}")
            try:
                choice = self.ask("Enter your choice:")
            except (EOFError, KeyboardInterrupt):
                choice = "0"
            if choice not in valid:
                print("Invalid input. Please enter a number from 0 to 8.")
            elif choice == "0":
                print("Thank you for using IPL Match Analyzer.")
                return
            else:
                getattr(self, valid[choice])()


def load_until_ok(path):
    while True:
        try:
            raw = engine.read_matches(path)
            df, notes = engine.clean(raw)
            return raw, df, notes
        except FileNotFoundError:
            print(f"Error: '{path}' not found.")
        except (ValueError, OSError) as err:
            print(f"Error: cannot use '{path}': {err}")
        path = input("Enter path to matches.csv (or q to quit):\n>> ").strip()
        if path.lower() == "q":
            raise SystemExit("Goodbye.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IPL Match Analyzer")
    parser.add_argument("--data", default="matches.csv", help="path to matches.csv")
    Menu(*load_until_ok(parser.parse_args().data)).run()
