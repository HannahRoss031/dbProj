import sqlalchemy as sa
from app import db

# retrieves all franchises from the database 
def get_all_franchises():
    rows = db.session.execute(
        sa.text("SELECT franchID, franchName FROM franchises ORDER BY franchName")
    ).mappings().all()
    return [dict(r) for r in rows]

# inserts updated/chosen franchise info into UserHistTable
def update_user_hist_table(user_id: str, franch_id: str):
    db.session.execute(
        sa.text("""
            INSERT INTO userFranchHist (userId, franchID, selectTime)
            VALUES (:user_id, :franch_id, NOW())
        """),
        {"user_id": user_id, "franch_id": franch_id},
    )
    db.session.commit()
    return True

# chooses a random person from a franchise
# (chances of picking any person from the franchise are equal)
def pick_random_person(franch_id: str):
    row = db.session.execute(
        sa.text("""
            WITH franchise_players AS (
                SELECT b.playerId AS id FROM batting b
                JOIN teams t ON b.teamId = t.teamId AND b.yearID = t.yearID
                WHERE t.franchID = :franch_id AND b.b_G >= 1
                UNION
                SELECT p.playerId AS id FROM pitching p
                JOIN teams t ON p.teamId = t.teamId AND p.yearID = t.yearID
                WHERE t.franchID = :franch_id AND p.p_G >= 1
                UNION
                SELECT f.playerId AS id FROM fielding f
                JOIN teams t ON f.teamId = t.teamId AND f.yearID = t.yearID
                WHERE t.franchID = :franch_id AND f.f_G >= 1
            ),
            franchise_managers AS (
                SELECT m.playerID AS id FROM managers m
                JOIN teams t ON m.teamId = t.teamId AND m.yearID = t.yearID
                WHERE t.franchID = :franch_id AND m.manager_G >= 1
            ),
            pool AS (
                SELECT id FROM franchise_players
                UNION
                SELECT id FROM franchise_managers
            )
            SELECT 
                pool.id,
                pe.nameFirst,
                pe.nameLast,
                CASE 
                    WHEN fp.id IS NOT NULL THEN 'player'
                    ELSE 'manager'
                END AS role_hint
            FROM pool
            JOIN people AS pe ON pool.id = pe.playerId
            LEFT JOIN franchise_players AS fp ON pool.id = fp.id
            ORDER BY RAND()
            LIMIT 1
        """),
        {"franch_id": franch_id},
    ).mappings().first()
    # those who are player-managers will be classified as 'player'
    return dict(row) if row else None

# chooses a random player who appeared for a franchise (for the franchise history link)
def pick_random_player(franch_id: str):
    row = db.session.execute(
        sa.text("""
            SELECT players.id, pe.nameFirst, pe.nameLast
            FROM (
                SELECT b.playerId AS id
                FROM batting AS b
                JOIN teams AS t ON b.teamId = t.teamId AND b.yearID = t.yearID
                WHERE t.franchID = :franch_id AND b.b_G >= 1

                UNION

                SELECT p.playerId AS id
                FROM pitching AS p
                JOIN teams AS t ON p.teamId = t.teamId AND p.yearID = t.yearID
                WHERE t.franchID = :franch_id AND p.p_G >= 1

                UNION

                SELECT f.playerId AS id
                FROM fielding AS f
                JOIN teams AS t ON f.teamId = t.teamId AND f.yearID = t.yearID
                WHERE t.franchID = :franch_id AND f.f_G >= 1
            ) AS players
            JOIN people AS pe ON players.id = pe.playerId
            ORDER BY RAND()
            LIMIT 1
        """),
        {"franch_id": franch_id},
    ).mappings().first()
    return dict(row) if row else None

# Report for Players -------------

# calculates the number of seasons/games played per playerid for a specific franchise
def num_seasons_and_games(player_id: str, franch_id: str):
    row = db.session.execute(
        sa.text("""
            SELECT
                COUNT(DISTINCT appearances.yearID) AS num_seasons,
                SUM(appearances.games) AS num_games
            FROM (
                SELECT combined.yearID, combined.teamID, MAX(combined.games) AS games
                FROM (
                    SELECT b.yearID, b.teamID, SUM(b.b_G) AS games
                    FROM batting AS b
                    JOIN teams AS t ON b.teamId = t.teamId AND b.yearID = t.yearID
                    WHERE b.playerId = :player_id AND t.franchID = :franch_id
                    GROUP BY b.yearID, b.teamID

                    UNION ALL

                    SELECT p.yearID, p.teamID, SUM(p.p_G) AS games
                    FROM pitching AS p
                    JOIN teams AS t ON p.teamId = t.teamId AND p.yearID = t.yearID
                    WHERE p.playerId = :player_id AND t.franchID = :franch_id
                    GROUP BY p.yearID, p.teamID

                    UNION ALL

                    SELECT f.yearID, f.teamID, SUM(f.f_G) AS games
                    FROM fielding AS f
                    JOIN teams AS t ON f.teamId = t.teamId AND f.yearID = t.yearID
                    WHERE f.playerId = :player_id AND t.franchID = :franch_id
                    GROUP BY f.yearID, f.teamID
                ) AS combined
                GROUP BY combined.yearID, combined.teamID
            ) AS appearances
        """),
        {"player_id": player_id, "franch_id": franch_id},
    ).mappings().first()
    if not row:
        return None

    result = dict(row)
    if result["num_seasons"] == 0:
        result["num_games"] = 0
    return result

# Dictionary to map the short position codes to their full names
POSITION_NAMES = {
    "1B": "First Base",
    "2B": "Second Base",
    "3B": "Third Base",
    "C": "Catcher",
    "CF": "Center Field",
    "LF": "Left Field",
    "OF": "Outfield",
    "P": "Pitcher",
    "RF": "Right Field",
    "SS": "Shortstop",
}

# lists the positions played by a player for a specific franchise
def list_positions(player_id: str, franch_id: str):
    rows = db.session.execute(
        sa.text("""
            SELECT DISTINCT f.position
            FROM fielding AS f
            JOIN teams AS t ON f.teamID = t.teamID AND f.yearID = t.yearID
            WHERE f.playerID = :player_id
              AND t.franchID = :franch_id
            ORDER BY f.position
        """),
        {"player_id": player_id, "franch_id": franch_id},
    ).mappings().all()
    # creates mapping from DB respone to the full names defined in POSITION_NAMES
    return [POSITION_NAMES.get(row["position"], row["position"]) for row in rows]

# calculates the total number of seasons played by a player across all franchises
def total_num_seasons(player_id: str):
    row = db.session.execute(
        sa.text("""
            SELECT COUNT(DISTINCT appearances.yearID) AS total_num_seasons
            FROM (
                SELECT yearID FROM batting WHERE playerId = :player_id
                UNION
                SELECT yearID FROM pitching WHERE playerId = :player_id
                UNION
                SELECT yearID FROM fielding WHERE playerId = :player_id
            ) AS appearances
        """),
        {"player_id": player_id},
    ).mappings().first()
    return dict(row) if row else {"total_num_seasons": 0}

# lists the accomplishments of a player, including awards and All-Star appearances
def list_accomplishments(player_id: str):
    rows = db.session.execute(
        sa.text("""
            SELECT awardID, yearID, lgId
            FROM awards
            WHERE playerId = :player_id
            ORDER BY yearID, awardID
        """),
        {"player_id": player_id},
    ).mappings().all()

    accomplishments = [
        (r["yearID"], f"{r['awardID']} ({r['yearID']})")
        for r in rows
    ]
    all_star_rows = db.session.execute(
        sa.text("""
            SELECT DISTINCT yearID
            FROM allstarfull
            WHERE playerID = :player_id
            ORDER BY yearID
        """),
        {"player_id": player_id},
    ).mappings().all()
    accomplishments.extend(
        (r["yearID"], f"All-Star Game ({r['yearID']})")
        for r in all_star_rows
    )
    return [label for _, label in sorted(accomplishments)]

# retrieves the Hall of Fame details for a player
def hall_of_fame(player_id: str):
    rows = db.session.execute(
        sa.text("""
            SELECT yearID, votes, ballots, inducted
            FROM halloffame
            WHERE playerId = :player_id
            ORDER BY yearID
        """),
        {"player_id": player_id},
    ).mappings().all()
    return [dict(r) for r in rows]

# builds a comprehensive report for a player (franchise-specific+career-wide statistics)
def build_player_report(player_id: str, franch_id: str):
    person = db.session.execute(
        sa.text("""
            SELECT playerId, nameFirst, nameLast
            FROM people
            WHERE playerId = :player_id
        """),
        {"player_id": player_id},
    ).mappings().first()

    if not person:
        return None

    franchise = db.session.execute(
        sa.text("""
            SELECT franchID, franchName
            FROM franchises
            WHERE franchID = :franch_id
        """),
        {"franch_id": franch_id},
    ).mappings().first()

    sg = num_seasons_and_games(player_id, franch_id) or {}
    career = total_num_seasons(player_id) or {}

    return {
        "playerId": person["playerId"],
        "nameFirst": person["nameFirst"],
        "nameLast": person["nameLast"],
        "franchID": franch_id,
        "franchName": franchise["franchName"] if franchise else franch_id,
        "franch_seasons": sg.get("num_seasons", 0),
        "franch_games": sg.get("num_games", 0),
        "positions": list_positions(player_id, franch_id),
        "total_seasons": career.get("total_num_seasons", 0),
        "accomplishments": list_accomplishments(player_id),
        "hall_of_fame_details": hall_of_fame(player_id),
    }

# Report for Manager ----- 

# the number of seasons and games managed by that manager for that franchise
def manager_seasons_and_games(player_id: str, franch_id: str):
    row = db.session.execute(
        sa.text("""
            SELECT
                COUNT(DISTINCT m.yearID) AS num_seasons,
                COALESCE(SUM(m.manager_G), 0) AS num_games
            FROM managers AS m
            JOIN teams AS t
                ON m.teamID = t.teamID AND m.yearID = t.yearID
            WHERE m.playerID = :player_id
              AND t.franchID = :franch_id
        """),
        {"player_id": player_id, "franch_id": franch_id},
    ).mappings().first()
    return dict(row) if row else {"num_seasons": 0, "num_games": 0}

# the total number of seasons managed by that manager in baseball
def total_manager_seasons(player_id: str):
    row = db.session.execute(
        sa.text("""
            SELECT COUNT(DISTINCT m.yearID) AS total_num_seasons
            FROM managers AS m
            WHERE m.playerID = :player_id
        """),
        {"player_id": player_id},
    ).mappings().first()
    return dict(row) if row else {"total_num_seasons": 0}

#A list of any post-season series appearances the team enjoyed under that manager. 
#Any manager will get credit for any post-season games for the team in that year.
def post_season_series(player_id: str, franch_id: str):
    rows = db.session.execute(
        sa.text("""
            SELECT DISTINCT m.yearID AS post_season_year,
                sp.round AS post_season_round
            FROM managers AS m
            JOIN seriespost AS sp
                ON m.yearID = sp.yearID
               AND (m.teamID = sp.teamIDwinner OR m.teamID = sp.teamIDloser)
            JOIN teams AS t
                ON m.teamID = t.teamID AND m.yearID = t.yearID
            WHERE m.playerID = :player_id
              AND t.franchID = :franch_id
            ORDER BY m.yearID
        """),
        {"player_id": player_id, "franch_id": franch_id},
    ).mappings().all()
    return [dict(r) for r in rows] if rows else []

# generates a comprehensive report for a manager (franchise-specific+career-wide statistics)
def manager_report(player_id: str, franch_id: str):
    person = db.session.execute(
        sa.text("""
            SELECT playerId, nameFirst, nameLast
            FROM people
            WHERE playerId = :player_id
        """),
        {"player_id": player_id},
    ).mappings().first()

    if not person:
        return None
    person = dict(person)

    franchise = db.session.execute(
    sa.text("""
        SELECT franchID, franchName
        FROM franchises
        WHERE franchID = :franch_id
    """),
    {"franch_id": franch_id},
    ).mappings().first()
    
    sg = manager_seasons_and_games(player_id, franch_id) or {}
    career = total_manager_seasons(player_id) or {}
    post_season = post_season_series(player_id, franch_id) or []

    return {
        "playerId": player_id,
        "franchID": franch_id,
        "franch_seasons": sg.get("num_seasons", 0),
        "franch_games": sg.get("num_games", 0),
        "total_seasons": career.get("total_num_seasons", 0),
        "post_season_series": post_season,
        "franchName": franchise["franchName"] if franchise else franch_id,
        "nameFirst": person["nameFirst"],
        "nameLast": person["nameLast"],
    }

# returns list of players who have been All-Stars for a specific franchise
def cheat_players(franch_id: str):
    rows = db.session.execute(
        sa.text("""
            SELECT DISTINCT p.playerId, p.nameFirst, p.nameLast
            FROM allstarfull AS a
            JOIN people AS p
                ON a.playerID = p.playerId
            JOIN teams AS t
                ON a.teamID = t.teamID AND a.yearID = t.yearID
            WHERE t.franchID = :franch_id AND a.GP >= 1
            ORDER BY p.nameLast, p.nameFirst
        """),
        {"franch_id": franch_id},
    ).mappings().all()
    return [dict(r) for r in rows] if rows else []

# generates 20 random players from a specific franchise
def list_players(franch_id: str):
    rows = db.session.execute(
        sa.text("""
            SELECT DISTINCT p.playerId, p.nameFirst, p.nameLast
            FROM people AS p
            JOIN (
                SELECT b.playerId
                FROM batting AS b
                JOIN teams AS t ON b.teamID = t.teamID AND b.yearID = t.yearID
                WHERE t.franchID = :franch_id AND b.b_G >= 1

                UNION

                SELECT pi.playerId
                FROM pitching AS pi
                JOIN teams AS t ON pi.teamID = t.teamID AND pi.yearID = t.yearID
                WHERE t.franchID = :franch_id AND pi.p_G >= 1

                UNION

                SELECT f.playerId
                FROM fielding AS f
                JOIN teams AS t ON f.teamID = t.teamID AND f.yearID = t.yearID
                WHERE t.franchID = :franch_id AND f.f_G >= 1
            ) AS franchise_players ON p.playerId = franchise_players.playerId
            ORDER BY RAND()
            LIMIT 20
        """),
        {"franch_id": franch_id},
    ).mappings().all()
    return [dict(r) for r in rows] if rows else []

# returns list of managers who never played in a specific franchise
def managers(franch_id: str):
    rows = db.session.execute(
        sa.text("""
            SELECT DISTINCT m.playerID AS id, p.nameFirst, p.nameLast
            FROM managers AS m
            JOIN teams AS t ON m.teamID = t.teamID AND m.yearID = t.yearID
            JOIN people AS p ON m.playerID = p.playerID
            WHERE t.franchID = :franch_id
              AND NOT EXISTS (
                  SELECT 1 FROM batting AS b WHERE b.playerID = m.playerID
              )
              AND NOT EXISTS (
                  SELECT 1 FROM pitching AS pt WHERE pt.playerID = m.playerID
              )
              AND NOT EXISTS (
                  SELECT 1 FROM fielding AS f WHERE f.playerID = m.playerID
              )
            ORDER BY p.nameLast, p.nameFirst
        """),
        {"franch_id": franch_id},
    ).mappings().all()
    return [dict(r) for r in rows]

# returns the last 5 franchise choices for a specific user
def franchise_history(user_id: str):
    rows = db.session.execute(
        sa.text("""
            SELECT uh.franchID, f.franchName
            FROM userFranchHist uh
            JOIN franchises f ON f.franchID = uh.franchID
            WHERE uh.userId = :user_id
            ORDER BY uh.selectTime DESC, uh.historyId DESC
            LIMIT 5
        """),
        {"user_id": user_id},
    ).mappings().all()
    # if a user happens to pick the same franchise multiple times, all selections will be included in the history
    return [dict(r) for r in rows] if rows else []