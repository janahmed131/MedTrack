import sqlite3
def connect_db():
    conn=sqlite3.connect("pharmacy.db")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def increase_medicine_stock(cursor, medicine_id, quantity):
    cursor.execute("""UPDATE Medicines SET quantity = quantity + ? WHERE medicine_id = ?
    """, (quantity, medicine_id))
    return cursor.rowcount > 0


def decrease_medicine_stock(cursor, medicine_id, quantity):
    cursor.execute("""UPDATE Medicines SET quantity = quantity - ? WHERE medicine_id = ? AND quantity >= ?
    """, (quantity, medicine_id, quantity))
    return cursor.rowcount > 0

def create_purchases_tables():
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS PURCHASES(
    purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    purchase_date TEXT NOT NULL,
    total_amount REAL NOT NULL,
    FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id),
    FOREIGN KEY (user_id) REFERENCES Users(user_id)
)""")

    cursor.execute("""CREATE TABLE IF NOT EXISTS PURCHASE_DETAILS(
      detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
      purchase_id INTEGER NOT NULL,
      medicine_id INTEGER NOT NULL,
      quantity INTEGER NOT NULL,
      unit_cost REAL NOT NULL,
      FOREIGN KEY (purchase_id) REFERENCES Purchases(purchase_id),
      FOREIGN KEY (medicine_id) REFERENCES Medicines(medicine_id)
    )
""")
    conn.commit()
    conn.close()
def add_purchase(supplier_id, user_id, purchase_date, items):

    if not isinstance(supplier_id, int) or isinstance(supplier_id, bool) or supplier_id <= 0:
        return False
    if not isinstance(user_id, int) or isinstance(user_id, bool) or user_id <= 0:
        return False
    if not isinstance(purchase_date, str) or not purchase_date.strip():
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
        if not isinstance(unit_cost, (int, float)) or isinstance(unit_cost, bool) or unit_cost < 0:
            return False
        total_amount += quantity * unit_cost
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO PURCHASES
            (supplier_id, user_id, purchase_date, total_amount)
            VALUES (?, ?, ?, ?)
        """, (supplier_id, user_id, purchase_date, total_amount))
        purchase_id = cursor.lastrowid
        for item in items:
            medicine_id, quantity, unit_cost = item
            cursor.execute("""
                INSERT INTO PURCHASE_DETAILS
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
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM PURCHASES
    """)
    purchases = cursor.fetchall()
    conn.close()
    return purchases       
def get_purchase_by_id(purchase_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM PURCHASES
        WHERE purchase_id = ?
    """, (purchase_id,))
    purchase = cursor.fetchone()
    conn.close()
    return purchase 
def get_purchase_items(purchase_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM PURCHASE_DETAILS
        WHERE purchase_id = ?
    """, (purchase_id,))
    items = cursor.fetchall()
    conn.close()
    return items
def delete_purchase(purchase_id):
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            DELETE FROM PURCHASE_DETAILS
            WHERE purchase_id = ?
        """, (purchase_id,))
        cursor.execute("""
            DELETE FROM PURCHASES
            WHERE purchase_id = ?
        """, (purchase_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        return deleted
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()
def update_purchase(purchase_id, supplier_id, purchase_date):
    if (not isinstance(purchase_id, int) or isinstance(purchase_id, bool) or purchase_id <= 0):
        return False
    if (not isinstance(supplier_id, int)or isinstance(supplier_id, bool)or supplier_id <= 0):
        return False
    if not isinstance(purchase_date, str) or not purchase_date.strip():
        return False
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE PURCHASES
            SET supplier_id = ?, purchase_date = ?
            WHERE purchase_id = ?
        """, (supplier_id, purchase_date, purchase_id))

        updated = cursor.rowcount > 0 #ده بيتأكد هل الفاتورة اتعدلت فعلًا ولا رقمها مش موجود.

        conn.commit()
        return updated

    except sqlite3.Error:
        conn.rollback()
        return False

    finally:
        conn.close()        
if __name__ == "__main__":
    create_purchases_tables()
    print("Purchases backend is ready!")
