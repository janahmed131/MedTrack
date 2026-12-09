import sqlite3
from database.database import get_connection
from database.db_setup import hash_password as _hash_password, verify_password
from Backend.roles_backend import has_role

def hash_password(password):
    return _hash_password(password)
#making connection with database to use it in the rest of functions
#we made it in a function to call it when needeed 

# Check if username already exists to not duplicate
def username_exists(username):
    conn = get_connection() #connects with database
    cursor = conn.cursor()#tool for for impleminting SQL orders

    cursor.execute(
        "SELECT user_id FROM Users WHERE username = ?",  (username,)
        #select user id from users:get it fron users table
        #WHERE username = ?: when the entered username is equal to an existing one
        # (username,): put the entered value instead of ?
        #we used ? : to use parameterized Querie
    )

    result = cursor.fetchone()
    #fetchone returns the value from database if the username exists it will return the data if not returns none
    conn.close()
    #close the connectio  with database
    return result is not None
    #returns boolean if exists true if not false


# Register new user
def register_user(username, password_hash, role="Pharmacist"):
    if not username or not password_hash:
        return False, "Username and password are required"

    if role not in ("Admin", "Pharmacist"):
        return False, "Invalid user role"

    if username_exists(username):
        return False, "Username already exists"

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO Users (username, password_hash, role)
            VALUES (?, ?, ?)
            """,
            (username, password_hash, role)
        )
        conn.commit()
        return True, "User registered successfully"

    except sqlite3.IntegrityError:
        conn.rollback()
        return False, "Username already exists"

    except sqlite3.Error:
        conn.rollback()
        return False, "Database error"

    finally:
        conn.close()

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
