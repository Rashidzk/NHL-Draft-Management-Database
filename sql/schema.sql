-- Table: Player
CREATE TABLE Player (
    player_id INT PRIMARY KEY,
    full_name VARCHAR(100),
    birth_date DATE,
    position VARCHAR(10),
    nationality VARCHAR(50)
);

-- Table: JuniorTeam
CREATE TABLE JuniorTeam (
    junior_team_id INT PRIMARY KEY,
    name VARCHAR(100),
    league VARCHAR(100),
    country VARCHAR(50)
);

-- Table: PlayerJuniorHistory
CREATE TABLE PlayerJuniorHistory (
    history_id INT PRIMARY KEY,
    player_id INT,
    junior_team_id INT,
    season_year INT,
    games_played INT,
    FOREIGN KEY (player_id) REFERENCES Player(player_id),
    FOREIGN KEY (junior_team_id) REFERENCES JuniorTeam(junior_team_id)
);

-- Table: PlayerStats
CREATE TABLE PlayerStats (
    stat_id INT PRIMARY KEY,
    player_id INT,
    season_year INT,
    games_played INT,
    goals INT,
    assists INT,
    points INT,
    avg_court_time FLOAT,
    realized_chances FLOAT,
    FOREIGN KEY (player_id) REFERENCES Player(player_id)
);

-- Table: Club
CREATE TABLE Club (
    club_id INT PRIMARY KEY,
    name VARCHAR(100),
    city VARCHAR(100),
    last_season_points INT
);

-- Table: Scout
CREATE TABLE Scout (
    scout_id INT PRIMARY KEY,
    full_name VARCHAR(100),
    region VARCHAR(50),
    club_id INT,
    FOREIGN KEY (club_id) REFERENCES Club(club_id)
);

-- Table: ScoutReport
CREATE TABLE ScoutReport (
    report_id INT PRIMARY KEY,
    scout_id INT,
    player_id INT,
    report_date DATE,
    strengths TEXT,
    weaknesses TEXT,
    overall_grade INT,
    FOREIGN KEY (scout_id) REFERENCES Scout(scout_id),
    FOREIGN KEY (player_id) REFERENCES Player(player_id)
);

-- Table: DraftPick
CREATE TABLE DraftPick (
    pick_id INT PRIMARY KEY,
    draft_year INT,
    round_number INT,
    overall_pick_number INT,
    club_id INT,
    player_id INT,
    FOREIGN KEY (club_id) REFERENCES Club(club_id),
    FOREIGN KEY (player_id) REFERENCES Player(player_id)
);