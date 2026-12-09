import sqlite3
from datetime import date
from math import isfinite
from database.database import get_connection
from Backend.roles_backend import has_role

def is_valid_date(purchase_date):
    if not isinstance(purchase_date, str):
        return False
    try:
        parsed_date = date.fromisoformat(purchase_date)
        return parsed_date.isoformat() == purchase_date
    except ValueError:
        return False

def increase_medicine_stock(cursor, medicine_id, quantity):
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return False
    cursor.execute(
        """
        UPDATE Medicines
        SET quantity = quantity + ?
        WHERE medicine_id = ?
        """,
        (quantity, medicine_id)
    )
    return cursor.rowcount > 0


def decrease_medicine_stock(cursor, medicine_id, quantity):
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return False
    cursor.execute(
        """
        UPDATE Medicines
        SET quantity = quantity - ?
        WHERE medicine_id = ? AND quantity >= ?
        """,
        (quantity, medicine_id, quantity)
    )
    return cursor.rowcount > 0


def add_purchase(supplier_id, user_id, purchase_date, items):
    if not has_role(user_id, "admin"):
        return False
    if not isinstance(supplier_id, int) or isinstance(supplier_id, bool) or supplier_id <= 0:
        return False
    if not isinstance(user_id, int) or isinstance(user_id, bool) or user_id <= 0:
        return False
    if not is_valid_date(purchase_date):
        return False
    if not isinstance(items, (list, tuple)) or not items:
        return False
    
    total_amount = 0
    for item in items:
        if not isinstance(item, (list, tuple)) or len(item) != 3:
            return False
        medicine_id, quantity, unit_cost = item
        if not isinstance(medicine_id, int) or isinstance(medicine_id, bool) or medicine_id <= 0:
            return False
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            return False
        if(not isinstance(unit_cost, (int, float)) or isinstance(unit_cost, bool) or not isfinite(unit_cost)
            or unit_cost < 0 ):
            return False

        total_amount += quantity * unit_cost
    conn =get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Purchases
            (supplier_id, user_id, purchase_date, total_amount)
            VALUES (?, ?, ?, ?)
        """, (supplier_id, user_id, purchase_date, total_amount))
        purchase_id = cursor.lastrowid
        for item in items:
            medicine_id, quantity, unit_cost = item
            cursor.execute("""
                INSERT INTO Purchase_Details
                (purchase_id, medicine_id, quantity, unit_cost)
                VALUES (?, ?, ?, ?)
            """, (purchase_id, medicine_id, quantity, unit_cost))
            if not increase_medicine_stock(cursor, medicine_id, quantity):
                conn.rollback()
                return False
        conn.commit()
        return purchase_id
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()

def get_all_purchases():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Purchases ORDER BY purchase_date DESC")
        return cursor.fetchall()
    finally:
        conn.close()      

def get_purchase_by_id(purchase_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM Purchases WHERE purchase_id = ?",
            (purchase_id,)
        )
        return cursor.fetchone()
    finally:
        conn.close()


def get_purchase_items(purchase_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM Purchase_Details WHERE purchase_id = ?",
            (purchase_id,)
        )
        return cursor.fetchall()
    finally:
        conn.close()
 
def delete_purchase(purchase_id,user_id):
    conn = get_connection()
    if not has_role(user_id, "admin"):
        return False
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT medicine_id, quantity
            FROM Purchase_Details
            WHERE purchase_id = ?
            """,
            (purchase_id,)
        )
        items = cursor.fetchall()
        for item in items:
            medicine_id = item["medicine_id"]
            quantity = item["quantity"]
            if not decrease_medicine_stock(cursor, medicine_id, quantity):
                conn.rollback()
                return False
        cursor.execute(
            "DELETE FROM Purchase_Details WHERE purchase_id = ?",
            (purchase_id,)
        )
        cursor.execute(
            "DELETE FROM Purchases WHERE purchase_id = ?",
            (purchase_id,)
        )
        deleted = cursor.rowcount > 0
        if not deleted:
            conn.rollback()
            return False
        conn.commit()
        return True
    
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()

def update_purchase(purchase_id, supplier_id, purchase_date,user_id):
    if not has_role(user_id, "admin"):
        return False
    if not isinstance(purchase_id, int) or isinstance(purchase_id, bool) or purchase_id <= 0:
        return False
    if not isinstance(supplier_id, int) or isinstance(supplier_id, bool) or supplier_id <= 0:
        return False
    if not is_valid_date(purchase_date):
        return False

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE Purchases
            SET supplier_id = ?, purchase_date = ?
            WHERE purchase_id = ?
            """,
            (supplier_id, purchase_date, purchase_id)
        )
        updated = cursor.rowcount > 0
        conn.commit()
        return updated
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()
       
if __name__ == "__main__":
    conn = get_connection()
    try:
        conn.execute("SELECT 1 FROM Purchases LIMIT 1")
        print("Purchases backend is ready!")
    except sqlite3.Error as error:
        print("Database check failed:", error)
    finally:
        conn.close()
