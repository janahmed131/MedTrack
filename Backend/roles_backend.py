from database.database import get_connection

def has_role(user_id, *allowed_roles):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT role FROM Users WHERE user_id = ?", (user_id,)
        ).fetchone()
        return row is not None and row[0].lower() in allowed_roles
    finally:
        conn.close()