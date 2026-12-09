import sqlite3
from datetime import date
from math import isfinite
from database.database import get_connection
from Backend.roles_backend import has_role

def is_valid_date(sale_date):
    if not isinstance(sale_date, str):
        return False
    try:
        parsed_date = date.fromisoformat(sale_date)
        return parsed_date.isoformat() == sale_date
    except ValueError:
        return False

def increase_medicine_stock(cursor, medicine_id, quantity):
     if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return False
     cursor.execute("""
        UPDATE Medicines
        SET quantity = quantity + ?
        WHERE medicine_id = ?
    """, (quantity, medicine_id))

     return cursor.rowcount > 0

def decrease_medicine_stock(cursor, medicine_id, quantity):
     if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return False
     cursor.execute("""
        UPDATE Medicines
        SET quantity = quantity - ?
        WHERE medicine_id = ? AND quantity >= ? AND expiry_date >= date('now')
    """, (quantity, medicine_id, quantity))
     return cursor.rowcount > 0

def add_sale(user_id, sale_date, items):
    if not has_role(user_id, "admin", "pharmacist"):
        return False
    if not isinstance(user_id, int) or isinstance(user_id, bool) or user_id <= 0:
        return False
    if not is_valid_date(sale_date):
        return False
    if not isinstance(items, (list, tuple)) or not items:
        return False
    
    total_amount = 0
    for item in items:
        if not isinstance(item, (list, tuple)) or len(item) != 3:
            return False
        medicine_id, quantity, unit_price = item
        if not isinstance(medicine_id, int) or isinstance(medicine_id, bool) or medicine_id <= 0:
            return False
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            return False
        if (not isinstance(unit_price, (int, float)) or isinstance(unit_price, bool) or not isfinite(unit_price) or unit_price < 0):
            return False
        total_amount += quantity * unit_price
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO SALES(user_id, sale_date, total_amount)
            VALUES (?, ?, ?)
        """, (user_id, sale_date, total_amount))
        sale_id = cursor.lastrowid
        
        for item in items:
            medicine_id, quantity, unit_price = item
            if not decrease_medicine_stock(cursor, medicine_id, quantity):
                conn.rollback()
                return False
            
            cursor.execute("""
                INSERT INTO Sale_Details
                (sale_id, medicine_id, quantity, unit_price)
                VALUES (?, ?, ?, ?)
            """, (sale_id, medicine_id, quantity, unit_price))
        conn.commit()
        return sale_id
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()


def get_all_sales():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Sales ORDER BY sale_date DESC")
        return cursor.fetchall()
    finally:
        conn.close()

def get_sale_by_id(sale_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM Sales WHERE sale_id = ?",
            (sale_id,)
        )
        return cursor.fetchone()
    finally:
        conn.close()

def get_sale_items(sale_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM Sale_Details WHERE sale_id = ?",
            (sale_id,)
        )
        return cursor.fetchall()
    finally:
        conn.close()


def update_sale(sale_id, sale_date,user_id):
    if not has_role(user_id, "admin"):
        return False
    if not isinstance(sale_id, int) or isinstance(sale_id, bool) or sale_id <= 0:
        return False
    if not is_valid_date(sale_date):
        return False

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE Sales
            SET sale_date = ?
            WHERE sale_id = ?
            """,
            (sale_date, sale_id)
        )
        updated = cursor.rowcount > 0
        conn.commit()
        return updated
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()

def delete_sale(sale_id,user_id):
    if not has_role(user_id, "admin"):
        return False
    if not isinstance(sale_id, int) or isinstance(sale_id, bool) or sale_id <= 0:
        return False
    
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT medicine_id, quantity
            FROM Sale_Details
            WHERE sale_id = ?
            """,
            (sale_id,)
        )
        items = cursor.fetchall()

        cursor.execute(
            "SELECT sale_id FROM Sales WHERE sale_id = ?",
            (sale_id,)
        )
        if cursor.fetchone() is None:
            return False

        for item in items:
            medicine_id = item["medicine_id"]
            quantity = item["quantity"]
            if not increase_medicine_stock(cursor, medicine_id, quantity):
                conn.rollback()
                return False

        cursor.execute(
            "DELETE FROM Sale_Details WHERE sale_id = ?",
            (sale_id,)
        )
        cursor.execute(
            "DELETE FROM Sales WHERE sale_id = ?",
            (sale_id,)
        )
        conn.commit()
        return True
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()


if __name__ == "__main__":
    conn = get_connection()
    try:
        conn.execute("SELECT 1 FROM Sales LIMIT 1")
        print("Sales backend is ready!")
    except sqlite3.Error as error:
        print("Database check failed:", error)
    finally:
        conn.close()