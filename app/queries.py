import sqlalchemy as sa
from app import db

# For retrieving all franchises from the database (HOME PAGE))
def get_all_franchises():
    rows = db.session.execute(
        sa.text("SELECT franchID, franchName FROM franchises ORDER BY franchName")
    ).mappings().all()
    return [dict(r) for r in rows]

# for putting updated/chosen franchise info into UserHistTable (HOME PAGE)
def update_user_hist_table(user_id: int, franch_id: str):
    db.session.execute(
        sa.text("""
            INSERT INTO userFranchHist (userId, franchID, selectTime)
            VALUES (:user_id, :franch_id, NOW())
        """),
        {"user_id": user_id, "franch_id": franch_id},
    )
    db.session.commit()
    return True

# picking a random person from a franchise (HOME PAGE)
def pick_random_person(franch_id: str):
    row = db.session.execute(
        sa.text("""
            SELECT pool.id, pool.role_hint, p.nameFirst, p.nameLast
            FROM (
                SELECT DISTINCT b.playerId AS id, 'player' AS role_hint
                FROM batting AS b
                JOIN teams AS t ON b.teamId = t.teamId AND b.yearID = t.yearID
                WHERE t.franchID = :franch_id AND b.b_G >= 1

                UNION

                SELECT DISTINCT m.managers_ID AS id, 'manager' AS role_hint
                FROM managers AS m
                JOIN teams AS t ON m.teamId = t.teamId AND m.yearID = t.yearID
                WHERE t.franchID = :franch_id AND m.manager_G >= 1
            ) AS pool
            JOIN people AS p ON pool.id = p.playerId
            ORDER BY RAND()
            LIMIT 1
        """),
        {"franch_id": franch_id},
    ).mappings().first()
    return dict(row) if row else None