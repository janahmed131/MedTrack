
import sqlite3
from datetime import date, timedelta  
                                
from database.database import get_connection
from Backend.roles_backend import has_role

# 1. View All Inventory
def get_inventory():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
          
          """
          SELECT Medicines.medicine_id, Medicines.medicine_name,
              Categories.category_name,
              Medicines.quantity, Medicines.min_quantity,
              Medicines.expiry_date
          FROM Medicines
          JOIN Categories
          ON Medicines.category_id = Categories.category_id"""
        )

        inventory = cursor.fetchall() 
        return inventory

    finally:
        conn.close()


def get_low_stock_medicines():

    conn = get_connection()
    cursor = conn.cursor()

    try:
      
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



def get_expiring_medicines(days=30):

    if days < 0:
        return []

    today = date.today() 
    alert_date = today + timedelta(days=days)  

    conn = get_connection()
    cursor = conn.cursor()

    try:
        
      
        cursor.execute(
            """
            SELECT medicine_id, medicine_name, quantity, expiry_date
            FROM Medicines
            WHERE expiry_date IS NOT NULL
            AND date(expiry_date) BETWEEN ? AND ?
            """,
            (today.isoformat(), alert_date.isoformat()) 
        )

        medicines = cursor.fetchall()
        return medicines  

    finally:
        conn.close()



def get_expired_medicines():

    today = date.today()

    conn = get_connection()
    cursor = conn.cursor()

    try:
      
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

        
        if expiry_date:
            try:
                expiry = date.fromisoformat(expiry_date)

                if expiry < date.today():
                    return False, "Cannot sell expired medicine"

            except ValueError:    
                return False, "Invalid expiry date"

      
        if requested_quantity > available_quantity:
            return False, "Not enough medicine in stock"

        return True, f"{name} is available"

    finally:
        conn.close()


