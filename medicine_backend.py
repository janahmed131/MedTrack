
import sqlite3
from auth import get_connection #importing the connection function


# 1. Add Medicine
def add_medicine(medicine_name, category_id, price, quantity,
                 min_quantity=10, expiry_date=None):

    if not medicine_name or not category_id:# make sure that the name & category is not empty
        return False, "Medicine name and category are required"

    if price <= 0:
        return False, "Price must be greater than zero"

    if quantity < 0 or min_quantity < 0:
        return False, "Quantity cannot be negative"

    conn = get_connection()  #connection to database
    cursor = conn.cursor()

    try: #adding a new medicine in the medicines table
        cursor.execute(
            """
            INSERT INTO Medicines
            (medicine_name, category_id, price, quantity,
             min_quantity, expiry_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (medicine_name, category_id, price, quantity,
             min_quantity, expiry_date)
        )

        conn.commit()
        return True, "Medicine added successfully"

    except sqlite3.Error:
        conn.rollback()
        return False, "Database error"

    finally:
        conn.close()


# 2. View All Medicines
def get_all_medicines():

    conn = get_connection()
    cursor = conn.cursor()

    try:
    
        cursor.execute("SELECT * FROM Medicines")
# select = get the data ,* of all colomns ,from medicines tables
        medicines = cursor.fetchall()
#returns all the results in the query
        return medicines
#returns all medicines to be shown in th gui
    finally:
        conn.close()


# 3. Search Medicine
def search_medicine(medicine_name):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # we used LIKE instead of = to allow searching with a part of the name
        # % : means amy number of letters
        cursor.execute(
            """
            SELECT * FROM Medicines
            WHERE medicine_name LIKE ?
            """,
            ('%' + medicine_name + '%',)
        )
#get all the results and return it
        results = cursor.fetchall()

        return results

    finally:
        conn.close()


# 4. Update Medicine
def update_medicine(medicine_id, medicine_name, category_id, price,
                    quantity, min_quantity, expiry_date):

    if not medicine_name or not category_id:
        return False, "Medicine name and category are required"

    if price <= 0:
        return False, "Price must be greater than zero"

    if quantity < 0 or min_quantity < 0:
        return False, "Quantity cannot be negative"

    conn = get_connection()
    cursor = conn.cursor()

    try:
        #  UPDATE Medicines: edit the data in the tables
        # SET: select the columns the needs editing
        # WHERE medicine_id = ?: edit the the medicine that has this id onlyyyy
        cursor.execute(
            """
            UPDATE Medicines
            SET medicine_name = ?,
                category_id = ?,
                price = ?,
                quantity = ?,
                min_quantity = ?,
                expiry_date = ?
            WHERE medicine_id = ?
            """,
            (medicine_name, category_id, price, quantity,
             min_quantity, expiry_date, medicine_id)
        )

        if cursor.rowcount == 0:  # rowcount: shows the number of edited columns
            conn.rollback() #if 0 then there is no medicine founf=d with this id
            return False, "Medicine not found"

        conn.commit() #if the medicine is found ,save changes
        return True, "Medicine updated successfully"

    except sqlite3.Error:
        conn.rollback()
        return False, "Database error"

    finally:
        conn.close()


# 5. Delete Medicine
def delete_medicine(medicine_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        #deleting the medicine with the entered id 
        cursor.execute(
            "DELETE FROM Medicines WHERE medicine_id = ?",
            (medicine_id,)
        )

        if cursor.rowcount == 0: # law mafesh columns is deleted then the medicine is not found
            return False, "Medicine not found"

        conn.commit()
        return True, "Medicine deleted successfully"

    except sqlite3.Error:
        conn.rollback()
        return False, "Cannot delete this medicine"

    finally:
        conn.close()


# 6. show Medicines by Category
def filter_by_category(category_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT * FROM Medicines
            WHERE category_id = ?
            """,
            (category_id,)
        )
# returning all the medicines in the choosen category
        medicines = cursor.fetchall()

        return medicines

    finally:
        conn.close()
