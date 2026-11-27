import sqlite3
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

if __name__ == "__main__":
    print("Reports backend is ready!")
