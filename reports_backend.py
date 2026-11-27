
import sqlite3
from datetime import date, timedelta
from auth import get_connection

def connect_db():
    conn = sqlite3.connect("pharmacy.db")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def get_total_sales():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(total_amount), 0)
        FROM SALES
    """)

    total = cursor.fetchone()[0]
    conn.close()

    return total

def get_total_purchases():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(total_amount), 0)
        FROM PURCHASES
    """)

    total = cursor.fetchone()[0]
    conn.close()

    return total

def get_sales_count():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM SALES
    """)

    count = cursor.fetchone()[0]
    conn.close()

    return count

def get_purchases_count():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM PURCHASES
    """)

    count = cursor.fetchone()[0]
    conn.close()

    return count

def get_best_selling_medicines():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            Medicines.medicine_id,
            Medicines.medicine_name,
            SUM(SALE_DETAILS.quantity) AS total_quantity
        FROM SALE_DETAILS
        JOIN Medicines
        ON SALE_DETAILS.medicine_id = Medicines.medicine_id
        GROUP BY Medicines.medicine_id, Medicines.medicine_name
        ORDER BY total_quantity DESC
    """)

    medicines = cursor.fetchall()
    conn.close()
    return medicines


# 6. Get Low Stock Report
def get_low_stock_report():

    conn = connect_db()
    cursor = conn.cursor()

    try:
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

        medicines = cursor.fetchall()
        return medicines

    finally:
        conn.close()


# 7. Get Expiring Medicines Report
def get_expiring_report(days=30):

    if days < 0:
        return []

    today = date.today()
    alert_date = today + timedelta(days=days)

    conn = connect_db()
    cursor = conn.cursor()

    try:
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
            WHERE Medicines.expiry_date IS NOT NULL
            AND date(Medicines.expiry_date) BETWEEN ? AND ?
            ORDER BY date(Medicines.expiry_date) ASC
        """, (today.isoformat(), alert_date.isoformat()))

        medicines = cursor.fetchall()
        return medicines

    finally:
        conn.close()


# 8. Get All Inventory Reports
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
    print("Reports backend is ready!")
