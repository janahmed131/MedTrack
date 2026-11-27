
import sqlite3
import hashlib     #for hashing the password


#3la 7asab esm file el database h edit it
DB_NAME = "pharmacy.db"


#making connection with database to use it in the rest of functions
#we made it in a function to call it when needeed 
def get_connection():
    return sqlite3.connect(DB_NAME)


# encode:make the pass in bytes bec SHA-256 deals with bytes
#hashlib.sha256 :do the hashing
#transform the hashed result into a string of hexadecimal nums & letters
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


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
#defult value for thr role is pharmacist
    if not username or not password_hash:
        return False, "Username and password are required"

    if role not in ("Admin", "Pharmacist"):
        return False, "Invalid user role"

    if username_exists(username):  # calling the usernameExists funtion 
        return False, "Username already exists" # if the username exists the register stops

    hashed_password = password_hash # using the pre-hashed password

    conn = get_connection()
    cursor = conn.cursor()  


    #hena we use exceptional handling 3lshan law fe error , it tries to handle it
    try:
        #  INSERT INTO Users :adds the data to users table
        # (username, password_hash, role)  :the columns used
        #values(?,?,?): the values that will be added
        #  (username, hashed_password, role): the entered data
        cursor.execute(
            """
            INSERT INTO Users (username, password_hash, role)  
            VALUES (?, ?, ?)
            """,
            (username, hashed_password, role)
        )

        conn.commit() #saves the changes
        return True, "User registered successfully"

    except sqlite3.Error: #handles the error of the sqlite
        conn.rollback() # returns the changes that isn't commited(btl8'ieha)
        return False, "Database error"

    finally:  #executec whether the operation is done or not
        conn.close()


# Login user
def login_user(username, password):

    if not username or not password: #makes sure neither is empty
        return False, "Please enter username and password"

    hashed_password = hash_password(password)  #hashing the entered pass to compare with the one stored in database

    conn = get_connection()
    cursor = conn.cursor()

    try:
        #get the user from users table & check if the username & the hashed pass entered equal to the stored
        cursor.execute(
            """
            SELECT user_id, username, role
            FROM Users
            WHERE username = ? AND password_hash = ?
            """,
            (username, hashed_password)
        )
        
        user = cursor.fetchone()
          #if the user is found return the data in the form of dictonary
        if user:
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
