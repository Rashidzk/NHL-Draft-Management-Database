-- Query 1: Players who played for junior team 'OHL Juniors 1' and were drafted by 'Торонто Team'
SELECT DISTINCT p.full_name
FROM Player p
JOIN PlayerJuniorHistory pjh ON p.player_id = pjh.player_id
JOIN JuniorTeam jt ON pjh.junior_team_id = jt.junior_team_id
JOIN DraftPick dp ON p.player_id = dp.player_id
JOIN Club c ON dp.club_id = c.club_id
WHERE jt.name = 'OHL Juniors 1' AND c.name = 'Торонто Team';

-- Query 2: For first 21 scouts, count of distinct drafted players they reported on
SELECT fs.full_name, COUNT(DISTINCT dp.player_id) AS drafted_player_count
FROM (
    SELECT scout_id, full_name
    FROM scout
    ORDER BY scout_id
    LIMIT 21
) AS fs
LEFT JOIN ScoutReport sr ON fs.scout_id = sr.scout_id
LEFT JOIN DraftPick dp ON sr.player_id = dp.player_id
GROUP BY fs.scout_id, fs.full_name
ORDER BY fs.scout_id;

-- Query 3: Number of scouts per club (based on reports on drafted players)
SELECT c.name AS club_name, COUNT(DISTINCT s.scout_id) AS scout_count
FROM Club c
LEFT JOIN DraftPick dp ON c.club_id = dp.club_id
LEFT JOIN ScoutReport sr ON dp.player_id = sr.player_id
LEFT JOIN Scout s ON sr.scout_id = s.scout_id
GROUP BY c.club_id, c.name;

-- Query 4: Count clubs by number of players received (drafted)
SELECT players_received, COUNT(*) AS number_of_clubs
FROM (
    SELECT club_id, COUNT(DISTINCT player_id) AS players_received
    FROM DraftPick
    GROUP BY club_id
) AS club_player_counts
GROUP BY players_received
ORDER BY players_received;

-- Query 5: Scouts with low number of clubs they interacted with (here <=1)
SELECT s.scout_id, s.full_name, COUNT(DISTINCT dp.club_id) AS clubs_interacted
FROM Scout s
LEFT JOIN ScoutReport sr ON s.scout_id = sr.scout_id
LEFT JOIN DraftPick dp ON sr.player_id = dp.player_id
GROUP BY s.scout_id, s.full_name
HAVING clubs_interacted <= 1
ORDER BY clubs_interacted;

-- Query 6: Scouts who never reported on a specific player (player_id = 10)
SELECT scout_id, full_name
FROM scout
WHERE scout_id NOT IN (
    SELECT scout_id FROM ScoutReport WHERE player_id = 10
);

-- Query 7: Clubs with more draft picks than 'Монреаль Team'
SELECT c.club_id, c.name, COUNT(DISTINCT dp.player_id) AS picks
FROM Club c
LEFT JOIN DraftPick dp ON c.club_id = dp.club_id
GROUP BY c.club_id, c.name
HAVING picks > (
    SELECT COUNT(DISTINCT dp2.player_id)
    FROM Club c2
    LEFT JOIN DraftPick dp2 ON c2.club_id = dp2.club_id
    WHERE c2.name = 'Монреаль Team'
    GROUP BY c2.club_id
);

-- Query 8: Draft count for first 10 scouts cross joined with first 10 clubs
SELECT s.scout_id, c.club_id, COUNT(DISTINCT dp.player_id) AS draft_count
FROM (
    SELECT scout_id FROM scout ORDER BY scout_id LIMIT 10
) s
CROSS JOIN (
    SELECT club_id FROM Club ORDER BY club_id LIMIT 10
) c
LEFT JOIN ScoutReport sr ON s.scout_id = sr.scout_id
LEFT JOIN DraftPick dp ON dp.player_id = sr.player_id AND dp.club_id = c.club_id
GROUP BY s.scout_id, c.club_id
ORDER BY s.scout_id, c.club_id;