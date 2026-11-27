import sqlite3
def connect_db():
    conn = sqlite3.connect("pharmacy.db")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def increase_medicine_stock(cursor, medicine_id, quantity):
    cursor.execute("""
        UPDATE Medicines
        SET quantity = quantity + ?
        WHERE medicine_id = ?
    """, (quantity, medicine_id))

    return cursor.rowcount > 0

def decrease_medicine_stock(cursor, medicine_id, quantity):
    cursor.execute("""
        UPDATE Medicines
        SET quantity = quantity - ?
        WHERE medicine_id = ? AND quantity >= ?
    """, (quantity, medicine_id, quantity))

    return cursor.rowcount > 0

def create_sales_tables():
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS SALES(
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                sale_date TEXT NOT NULL,
                total_amount REAL NOT NULL,
                FOREIGN KEY (user_id) REFERENCES Users(user_id)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS SALE_DETAILS(
                detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL,
                medicine_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                FOREIGN KEY (sale_id) REFERENCES SALES(sale_id),
                FOREIGN KEY (medicine_id) REFERENCES Medicines(medicine_id)
            )
        """)
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()

def add_sale(user_id, sale_date, items):
    if not isinstance(user_id, int) or isinstance(user_id, bool) or user_id <= 0:
        return False
    if not isinstance(sale_date, str) or not sale_date.strip():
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
        if not isinstance(unit_price, (int, float)) or isinstance(unit_price, bool) or unit_price < 0:
            return False
        total_amount += quantity * unit_price
    conn = connect_db()
    cursor = conn.cursor()
    try:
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
                INSERT INTO SALE_DETAILS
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
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM SALES")

    sales = cursor.fetchall()
    conn.close()

    return sales

def get_sale_by_id(sale_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM SALES
        WHERE sale_id = ?
    """, (sale_id,))

    sale = cursor.fetchone()
    conn.close()

    return sale

def get_sale_items(sale_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM SALE_DETAILS
        WHERE sale_id = ?
    """, (sale_id,))

    items = cursor.fetchall()
    conn.close()

    return items


def update_sale(sale_id, sale_date):
    if not isinstance(sale_id, int) or isinstance(sale_id, bool) or sale_id <= 0:
        return False
    if not isinstance(sale_date, str) or not sale_date.strip():
        return False
    
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE SALES
            SET sale_date = ?
            WHERE sale_id = ?
        """, (sale_date, sale_id))
        updated = cursor.rowcount > 0
        conn.commit()
        return updated
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()

def delete_sale(sale_id):
    if not isinstance(sale_id, int) or isinstance(sale_id, bool) or sale_id <= 0:
        return False
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT medicine_id, quantity
            FROM SALE_DETAILS
            WHERE sale_id = ?
        """, (sale_id,))
        items = cursor.fetchall()
        cursor.execute("""
            SELECT sale_id FROM SALES
            WHERE sale_id = ?
        """, (sale_id,))
        if cursor.fetchone() is None:
            return False
        for medicine_id, quantity in items:
            if not increase_medicine_stock(cursor, medicine_id, quantity):
                conn.rollback()
                return False
        cursor.execute("""
            DELETE FROM SALE_DETAILS
            WHERE sale_id = ?
        """, (sale_id,))
        cursor.execute("""
            DELETE FROM SALES
            WHERE sale_id = ?
        """, (sale_id,))
        conn.commit()
        return True
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()
if __name__ == "__main__":
    create_sales_tables()
    print("Sales backend is ready!")
