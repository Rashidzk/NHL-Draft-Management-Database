#!/usr/bin/env python3
"""
generate_nhl_csvs.py

Generates CSV files for the simplified NHL Draft schema (8 entities).
Default sizes produce ~285k rows total. Adjust parameters below if you want more or fewer rows.

CSV output files (in the current working directory):
- Player.csv
- JuniorTeam.csv
- PlayerJuniorHistory.csv
- PlayerStats.csv
- Club.csv
- Scout.csv
- ScoutReport.csv
- DraftPick.csv

Usage: python generate_nhl_csvs.py
"""

from __future__ import annotations
import csv
import random
import datetime
from pathlib import Path

# -------------------------------------------------------------------
# CONFIG: change these counts to adjust data volume
# -------------------------------------------------------------------
NUM_PLAYERS = 60000                # 60k players
NUM_JUNIOR_TEAMS = 500             # 500 junior teams
NUM_PLAYER_JUNIOR_HISTORY = NUM_PLAYERS   # roughly one record per player
MIN_STATS_PER_PLAYER = 1
MAX_STATS_PER_PLAYER = 3           # average ~2 → ~120k PlayerStats
NUM_CLUBS = 32
NUM_SCOUTS = 500                   # scouts across clubs
NUM_SCOUT_REPORTS = 40000          # 40k reports
DRAFT_START_YEAR = 2005
DRAFT_END_YEAR = 2024              # inclusive (~20 years)
PICKS_PER_DRAFT = 224              # 7 rounds * 32

OUTDIR = Path(".")
random.seed(42)                    # reproducible

# -------------------------------------------------------------------
# Helper lists for synthetic data
# -------------------------------------------------------------------
FIRST_NAMES = [
    "Алекс", "Джон", "Майкл", "Коннор", "Лео", "Иван", "Матвей",
    "Оливер", "Лиам", "Ной", "Итан", "Джейкоб", "Уильям", "Джеймс", "Лукас", "Нико",
    "Якуб", "Филип", "Андерс", "Магнус", "Хенрик", "Самуэль", "Виктор"
]

LAST_NAMES = [
    "Смит", "Джонсон", "Андерсон", "Питерсон", "Ларссон", "Макарлссон",
    "О'Коннор", "Броун", "Мегилсон", "Гарсия", "Мартинес", "Харрис",
    "Клир", "Льюис", "Миллер", "Новак", "Соколов", "Кузнецов", "Коваленко", "Петров"
]

POSITIONS = ["Ц", "ЛВ", "ПВ", "Э", "ВРТ"]   # center, LW, RW, D, goalie
NATIONALITIES = ["Канада", "США", "Швеция", "Финляндия", "Россия", "Чехия", "Словакия", "Швейцария", "Германия"]
LEAGUES = ["WHL", "OHL", "QMJHL", "USHLL", "SHL", "Лига", "MHL", "KXL", "Экстралига"]

# -------------------------------------------------------------------
# Generate Clubs (32)
# -------------------------------------------------------------------
def gen_clubs(num_clubs):
    clubs = []
    base_cities = [
        "Чикаго", "Торонто", "Монреаль", "Ванкувер", "Виннипег", "Оттава", "Калгари", "Эдмонтон",
        "Бостон", "Нью-Йорк", "Лос-Анджелес", "Сан-Хосе", "Анахайм", "Даллас", "Детройт", "Коламбус",
        "Питтсбург", "Филадельфия", "Вашингтон", "Каролина", "Флорида", "Тампа-Бэй", "Нэшвилл", "Сент-Луис",
        "Миннесота", "Колорадо", "Вегас", "Аризона", "Баффало", "Нью-Джерси", "Нью-Айлендерс", "Нью-Рейнджерс", "Сиэтл"
    ]
    for i in range(num_clubs):
        name = f"{base_cities[i % len(base_cities)]} Team"
        city = base_cities[i % len(base_cities)]
        clubs.append((i+1, name, city, random.randint(40, 110)))   # last_season_points
    return clubs

# -------------------------------------------------------------------
# Generate Junior Teams
# -------------------------------------------------------------------
def gen_junior_teams(n):
    teams = []
    for i in range(1, n+1):
        league = random.choice(LEAGUES)
        name = f"{league} Juniors {i}"
        country = random.choice(["Канада", "США", "Швеция", "Финляндия", "Россия", "Чехия"])
        teams.append((i, name, league, country))
    return teams

# -------------------------------------------------------------------
# Generate Players
# -------------------------------------------------------------------
def gen_players(n):
    players = []
    for i in range(1, n+1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        full = f"{first} {last}"
        start = datetime.date(1990,1,1).toordinal()
        end = datetime.date(2008,12,31).toordinal()
        birth = datetime.date.fromordinal(random.randint(start, end)).isoformat()
        position = random.choice(POSITIONS)
        nationality = random.choice(NATIONALITIES)
        players.append((i, full, birth, position, nationality))
    return players

# -------------------------------------------------------------------
# Generate PlayerJuniorHistory: one per player (or 1-2)
# -------------------------------------------------------------------
def gen_player_junior_history(players, junior_teams, target_count):
    rows = []
    history_id = 1
    pids = [p[0] for p in players]
    for pid in pids:
        entries = 1 if random.random() < 0.85 else 2
        for _ in range(entries):
            team = random.choice(junior_teams)[0]
            season_year = random.randint(2015, 2023)
            games_played = random.randint(1, 72)
            rows.append((history_id, pid, team, season_year, games_played))
            history_id += 1
            if len(rows) >= target_count:
                return rows
    # fill remaining if needed
    while len(rows) < target_count:
        pid = random.choice(pids)
        team = random.choice(junior_teams)[0]
        season_year = random.randint(2015, 2023)
        games_played = random.randint(1, 72)
        rows.append((history_id, pid, team, season_year, games_played))
        history_id += 1
    return rows

# -------------------------------------------------------------------
# Generate PlayerStats: 1..3 seasons per player
# -------------------------------------------------------------------
def gen_player_stats(players, min_per=1, max_per=3):
    rows = []
    stat_id = 1
    for p in players:
        pid = p[0]
        pos = p[3]                     # position
        seasons = random.randint(min_per, max_per)
        years = random.sample(range(2017, 2024), k=seasons)
        for year in years:
            games = random.randint(1, 82)
            if pos == "ВРТ":           # goalie
                goals = 0
                assists = 0
                points = 0
            else:
                goals = max(0, int(random.gauss(10 if pos in ("Ц", "ЛВ", "ПВ") else 3, 8)))
                assists = max(0, int(random.gauss(12 if pos in ("Ц", "ЛВ") else 5, 8)))
                points = goals + assists
            avg_court_time = round(random.uniform(8.0, 22.0), 1)
            realized_chances = round(random.uniform(0.05, 0.45), 3)
            rows.append((stat_id, pid, year, games, goals, assists, points, avg_court_time, realized_chances))
            stat_id += 1
    return rows

# -------------------------------------------------------------------
# Generate Scouts
# -------------------------------------------------------------------
def gen_scouts(num_scouts, clubs):
    rows = []
    club_ids = [c[0] for c in clubs]
    for i in range(1, num_scouts+1):
        fn = random.choice(FIRST_NAMES)
        ln = random.choice(LAST_NAMES)
        name = f"{fn} {ln}"
        region = random.choice(["KANADA", "CIIA", "EVROPA", "POCSIA"])
        club_id = random.choice(club_ids)
        rows.append((i, name, region, club_id))
    return rows

# -------------------------------------------------------------------
# Generate ScoutReports
# -------------------------------------------------------------------
def gen_scout_reports(scouts, players, num_reports):
    rows = []
    scout_ids = [s[0] for s in scouts]
    player_ids = [p[0] for p in players]
    strengths_list = ["Speed", "Shot accuracy", "Playmaking", "Defensive awareness", "Physical play"]
    weaknesses_list = ["Injury prone", "Consistency", "Discipline", "Backchecking", "Faceoffs"]
    for i in range(1, num_reports+1):
        scout_id = random.choice(scout_ids)
        player_id = random.choice(player_ids)
        start_date = datetime.date(2020,1,1).toordinal()
        end_date = datetime.date(2024,12,31).toordinal()
        report_date = datetime.date.fromordinal(random.randint(start_date, end_date)).isoformat()
        strengths = ", ".join(random.sample(strengths_list, random.randint(1,3)))
        weaknesses = ", ".join(random.sample(weaknesses_list, random.randint(1,2)))
        overall_grade = random.randint(40, 80)
        rows.append((i, scout_id, player_id, report_date, strengths, weaknesses, overall_grade))
    return rows

# -------------------------------------------------------------------
# Generate DraftPicks
# -------------------------------------------------------------------
def gen_draft_picks(start_year, end_year, picks_per_year, clubs, players):
    rows = []
    pick_id = 1
    player_ids = [p[0] for p in players]
    club_ids = [c[0] for c in clubs]
    for year in range(start_year, end_year+1):
        # Simulate a draft lottery order: random order of clubs
        order = random.sample(club_ids, len(club_ids))
        for round_num in range(1, 8):        # 7 rounds
            for overall in range(1, picks_per_year+1):
                club_id = order[(overall-1) % len(order)]
                # Assign a player (most picks assigned, some left NULL if not enough players)
                if len(player_ids) >= pick_id:
                    player_id = player_ids[pick_id % len(player_ids)]
                else:
                    player_id = None
                rows.append((pick_id, year, round_num, overall, club_id, player_id))
                pick_id += 1
    return rows

# -------------------------------------------------------------------
# Write CSV helper
# -------------------------------------------------------------------
def write_csv(path: Path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        for r in rows:
            writer.writerow(r)
    print(f"Wrote {len(rows)} rows to {path}")

# -------------------------------------------------------------------
# MAIN
# -------------------------------------------------------------------
def main():
    print("Starting generation...")

    clubs = gen_clubs(NUM_CLUBS)
    write_csv(OUTDIR / "Club.csv", ["club_id", "name", "city", "last_season_points"], clubs)

    junior_teams = gen_junior_teams(NUM_JUNIOR_TEAMS)
    write_csv(OUTDIR / "JuniorTeam.csv", ["junior_team_id", "name", "league", "country"], junior_teams)

    players = gen_players(NUM_PLAYERS)
    write_csv(OUTDIR / "Player.csv", ["player_id", "full_name", "birth_date", "position", "nationality"], players)

    player_jun_history = gen_player_junior_history(players, junior_teams, NUM_PLAYER_JUNIOR_HISTORY)
    write_csv(OUTDIR / "PlayerJuniorHistory.csv", ["history_id", "player_id", "junior_team_id", "season_year", "games_played"], player_jun_history)

    player_stats = gen_player_stats(players, MIN_STATS_PER_PLAYER, MAX_STATS_PER_PLAYER)
    write_csv(OUTDIR / "PlayerStats.csv", ["stat_id", "player_id", "season_year", "games_played", "goals", "assists", "points", "avg_court_time", "realized_chances"], player_stats)

    scouts = gen_scouts(NUM_SCOUTS, clubs)
    write_csv(OUTDIR / "Scout.csv", ["scout_id", "full_name", "region", "club_id"], scouts)

    scout_reports = gen_scout_reports(scouts, players, NUM_SCOUT_REPORTS)
    write_csv(OUTDIR / "ScoutReport.csv", ["report_id", "scout_id", "player_id", "report_date", "strengths", "weaknesses", "overall_grade"], scout_reports)

    draft_picks = gen_draft_picks(DRAFT_START_YEAR, DRAFT_END_YEAR, PICKS_PER_DRAFT, clubs, players)
    write_csv(OUTDIR / "DraftPick.csv", ["pick_id", "draft_year", "round_number", "overall_pick_number", "club_id", "player_id"], draft_picks)

    total = sum([
        len(players),
        len(player_stats),
        len(player_jun_history),
        len(junior_teams),
        len(clubs),
        len(scouts),
        len(scout_reports),
        len(draft_picks)
    ])
    print("Generation complete.")
    print("Approx total rows across all files:", total)

if __name__ == "__main__":
    main()