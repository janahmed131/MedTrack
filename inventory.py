
import sqlite3
from datetime import date, timedelta   #time:to get the date and compare it with expiry dates
                                        #timedelta:to calculate a future date
from auth import get_connection


# 1. View All Inventory
def get_inventory():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            #we joined the medicines and categories tables to get the category name for each medicine, instead of just the category_id
          """
          SELECT Medicines.medicine_id, Medicines.medicine_name,
              Categories.category_name,
              Medicines.quantity, Medicines.min_quantity,
              Medicines.expiry_date
          FROM Medicines
          JOIN Categories
          ON Medicines.category_id = Categories.category_id"""
        )

        inventory = cursor.fetchall() #returns all the rows found by the query and stores them in the variable inventory
        return inventory

    finally:
        conn.close()


# 2. Get Medicine Stock
def get_medicine_stock(medicine_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            #WHERE medicine_id = ? : gets only the medicine with the entered id
            """
            SELECT medicine_id, medicine_name, quantity, min_quantity
            FROM Medicines
            WHERE medicine_id = ?    
            """,
            (medicine_id,)
        )

        medicine = cursor.fetchone()

        if medicine is None:
            return False, "Medicine not found"

        return True, medicine

    finally:
        conn.close()


# 3. Low Stock Alerts
def get_low_stock_medicines():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Find medicines whose quantity reached the minimum limit
        cursor.execute(
            """
            SELECT medicine_id, medicine_name, quantity, min_quantity
            FROM Medicines
            WHERE quantity <= min_quantity
            """
        )

        medicines = cursor.fetchall()
        return medicines

    finally:
        conn.close()


# 4. Expiration Alerts
def get_expiring_medicines(days=30):

    if days < 0:
        return []

    today = date.today()  #gets today's date
    alert_date = today + timedelta(days=days)  #calculates the last day from the entered period

    conn = get_connection()
    cursor = conn.cursor()

# Find medicines that will expire within the given days
    try:
        
        #  AND date(expiry_date) BETWEEN ? AND ?: finds medicines whose expiry dates fall between today and the calculated alert date, including both dates.
        cursor.execute(
            """
            SELECT medicine_id, medicine_name, quantity, expiry_date
            FROM Medicines
            WHERE expiry_date IS NOT NULL
            AND date(expiry_date) BETWEEN ? AND ?
            """,
            (today.isoformat(), alert_date.isoformat())  #today.isoformat(): converts today's date into a string in YYYY-MM-DD format
            #passes both dates into the SQL query
        )

        medicines = cursor.fetchall()
        return medicines  #returns all medicines that match the conditions

    finally:
        conn.close()


# 5. Get Expired Medicines
def get_expired_medicines():

    today = date.today()

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Find medicines whose expiry date is before today
        cursor.execute(
            """
            SELECT medicine_id, medicine_name, quantity, expiry_date
            FROM Medicines
            WHERE expiry_date IS NOT NULL
            AND date(expiry_date) < ?
            """,
            (today.isoformat(),)
        )

        medicines = cursor.fetchall()
        return medicines

    finally:
        conn.close()


# 6. Check Medicine Availability Before Sale
def check_medicine_availability(medicine_id, requested_quantity):

    # Make sure the requested quantity is a positive integer
    if not isinstance(requested_quantity, int) or isinstance(requested_quantity, bool) or requested_quantity <= 0:
        return False, "Quantity must be a positive integer"

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT medicine_name, quantity, expiry_date
            FROM Medicines
            WHERE medicine_id = ?
            """,
            (medicine_id,)
        )

        medicine = cursor.fetchone()

        if medicine is None:
            return False, "Medicine not found"

        name = medicine[0]
        available_quantity = medicine[1]
        expiry_date = medicine[2]

        # Check if the medicine is expired
        if expiry_date:
            try:
                expiry = date.fromisoformat(expiry_date)

                if expiry < date.today():
                    return False, "Cannot sell expired medicine"

            except ValueError:    #handles invalid date formats
                return False, "Invalid expiry date"

        # Check if enough quantity is available
        if requested_quantity > available_quantity:
            return False, "Not enough medicine in stock"

        return True, f"{name} is available"

    finally:
        conn.close()


# 7. Update Medicine Stock
def update_stock(medicine_id, quantity_change):

    if not isinstance(quantity_change, int) or isinstance(quantity_change, bool) or quantity_change == 0:
        return False, "Quantity change must be a non-zero integer"

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Get the current quantity
        cursor.execute(
            """
            SELECT quantity
            FROM Medicines
            WHERE medicine_id = ?
            """,
            (medicine_id,)
        )

        medicine = cursor.fetchone()
        
        if medicine is None:
            return False, "Medicine not found"

        current_quantity = medicine[0]
        new_quantity = current_quantity + quantity_change

        # Prevent negative stock
        if new_quantity < 0:
            return False, "Not enough stock available"

        # Update the medicine quantity
        cursor.execute(
            """
            UPDATE Medicines
            SET quantity = ?
            WHERE medicine_id = ?
            """,
            (new_quantity, medicine_id)
        )

        conn.commit()
        return True, "Stock updated successfully"

    except sqlite3.Error:
        conn.rollback()
        return False, "Database error"

    finally:
        conn.close()
