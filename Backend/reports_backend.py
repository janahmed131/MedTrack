import sqlite3
from datetime import date, timedelta
from database.database import get_connection
from Backend.roles_backend import has_role

def get_total_sales(user_id):
    if not has_role(user_id, "admin"):
        return False
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM Sales
        """)
        return cursor.fetchone()[0]
    finally:
        conn.close()


def get_total_purchases(user_id):
    if not has_role(user_id, "admin"):
        return False
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM Purchases
        """)
        return cursor.fetchone()[0]
    finally:
        conn.close()


def get_sales_count(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM Sales")
        return cursor.fetchone()[0]
    finally:
        conn.close()


def get_purchases_count(user_id):
    conn = get_connection()
    if not has_role(user_id, "admin"):
        return False
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM Purchases")
        return cursor.fetchone()[0]
    finally:
        conn.close()


def get_best_selling_medicines(user_id):
    conn = get_connection()
    if not has_role(user_id, "admin"):
        return False
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                Medicines.medicine_id,
                Medicines.medicine_name,
                SUM(Sale_Details.quantity) AS total_quantity
            FROM Sale_Details
            JOIN Medicines
                ON Sale_Details.medicine_id = Medicines.medicine_id
            GROUP BY Medicines.medicine_id, Medicines.medicine_name
            ORDER BY total_quantity DESC
        """)
        return cursor.fetchall()
    finally:
        conn.close()


def get_low_stock_report():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                Medicines.medicine_id,
                Medicines.medicine_name,
                Categories.category_name,
                Medicines.quantity,
                Medicines.min_quantity
            FROM Medicines
            LEFT JOIN Categories
                ON Medicines.category_id = Categories.category_id
            WHERE Medicines.quantity <= Medicines.min_quantity
            ORDER BY Medicines.quantity ASC
        """)
        return cursor.fetchall()
    finally:
        conn.close()


def get_expiring_report(days=30):
    if not isinstance(days, int) or isinstance(days, bool) or days < 0:
        return []

    today = date.today()
    alert_date = today + timedelta(days=days)

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                Medicines.medicine_id,
                Medicines.medicine_name,
                Categories.category_name,
                Medicines.quantity,
                Medicines.expiry_date
            FROM Medicines
            LEFT JOIN Categories
                ON Medicines.category_id = Categories.category_id
            WHERE date(Medicines.expiry_date) BETWEEN ? AND ?
            ORDER BY date(Medicines.expiry_date) ASC
        """, (today.isoformat(), alert_date.isoformat()))
        return cursor.fetchall()
    finally:
        conn.close()


def get_inventory_reports(days=30):
    try:
        low_stock = get_low_stock_report()
        expiring = get_expiring_report(days)

        return {
            "low_stock": low_stock,
            "expiring": expiring
        }

    except sqlite3.Error:
        return {
            "low_stock": [],
            "expiring": [],
            "error": "Database error"
        }


if __name__ == "__main__":
    conn = get_connection()
    try:
        conn.execute("SELECT 1 FROM Medicines LIMIT 1")
        print("Reports backend is ready!")
    except sqlite3.Error as error:
        print("Database check failed:", error)
    finally:
        conn.close()