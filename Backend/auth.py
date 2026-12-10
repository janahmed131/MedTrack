import sqlite3
from database.database import get_connection
from database.db_setup import hash_password as _hash_password, verify_password
from Backend.roles_backend import has_role

def hash_password(password):
    return _hash_password(password)
#making connection with database to use it in the rest of functions
#we made it in a function to call it when needeed 


# Login user
def login_user(username, password):
    if not username or not password:
        return False, "Please enter username and password"

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT user_id, username, role, password_hash
               FROM Users WHERE username = ?""",
            (username,)
        )
        user = cursor.fetchone()

        if user and verify_password(password, user[3]):
            return True, {
                "user_id": user[0],
                "username": user[1],
                "role": user[2]
            }

        return False, "Invalid username or password"
    finally:
        conn.close()
# user permissions
def is_admin(user):   
    return user is not None and user.get("role") == "Admin"
#user is not None: check if there is user logged in
# user.get("role"): get the role from dictionary
#  == "Admin": compare with the word admin
def is_pharmacist(user):
    return user is not None and user.get("role") == "Pharmacist"
def add_pharmacist(admin_user_id, username, password):
    username = username.strip() if isinstance(username, str) else ""
    if not username or not password:
        return False, "Username and password are required"

    if not has_role(admin_user_id, "admin"):
        return False, "Only an admin can create pharmacist accounts"

    password_hash = hash_password(password)
    conn = get_connection()

    try:
        conn.execute(
            "INSERT INTO Users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, password_hash, "Pharmacist"),
        )
        conn.commit()
        return True, "Pharmacist account created successfully"

    except sqlite3.IntegrityError:
        conn.rollback()
        return False, "Username already exists"

    except sqlite3.Error:
        conn.rollback()
        return False, "Database error"

    finally:
        conn.close()