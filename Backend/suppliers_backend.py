import sqlite3
from database.database import get_connection
from Backend.roles_backend import has_role

def validate_supplier(supplier_name,phone):
     if not supplier_name or not str(supplier_name).strip():
        return False
     if not phone:
        return False
     phone = str(phone)
     if not phone.isdigit() or len(phone) != 11:
        return False
     return True

def add_supplier(user_id,supplier_name, phone, address=""):
    if not has_role(user_id, "admin"):
        return False
    if not validate_supplier(supplier_name, phone):
        return False
    supplier_name = str(supplier_name).strip()
    phone = str(phone)

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT supplier_id FROM Suppliers WHERE phone = ?",
            (phone,)
        )
        existing_supplier = cursor.fetchone()

        if existing_supplier:
            return False
        
        cursor.execute(
            """
            INSERT INTO Suppliers (supplier_name, phone, address)
            VALUES (?, ?, ?)
            """,
            (supplier_name, phone, address)
        )
        conn.commit()
        return True
    except sqlite3.Error:
        conn.rollback()
        return False
    finally:
        conn.close()

def get_all_suppliers():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Suppliers ORDER BY supplier_name")
        suppliers = cursor.fetchall()
        return suppliers
    finally:
        conn.close()

def get_supplier_by_id(supplier_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM Suppliers WHERE supplier_id = ?",
            (supplier_id,)
        )
        supplier = cursor.fetchone()
        return supplier
    finally:
        conn.close()

def update_supplier(user_id,supplier_id, supplier_name, phone, address=""):
    if not has_role(user_id, "admin"):
        return False
    if not validate_supplier(supplier_name, phone):
        return False
    supplier_name = str(supplier_name).strip()
    phone = str(phone)
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT supplier_id FROM Suppliers
            WHERE phone = ? AND supplier_id != ?
            """,
            (phone, supplier_id)
        )
        existing_supplier = cursor.fetchone()
        if existing_supplier:
            return False

        cursor.execute(
            """
            UPDATE Suppliers
            SET supplier_name = ?, phone = ?, address = ?
            WHERE supplier_id = ?
            """,
            (supplier_name, phone, address, supplier_id)
        )
        updated = cursor.rowcount > 0
        conn.commit()
        return updated

    except sqlite3.Error:
        conn.rollback()
        return False

    finally:
        conn.close()

def delete_supplier(supplier_id,user_id):
    if not has_role(user_id, "admin"):
        return False
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM Suppliers WHERE supplier_id = ?",
            (supplier_id,)
        )
        deleted = cursor.rowcount > 0
        conn.commit()
        return deleted
   
    except sqlite3.IntegrityError:
        conn.rollback()
        return False
    except sqlite3.Error:
        conn.rollback()
        return False

    finally:
        conn.close()

if __name__ == "__main__":
    conn = get_connection()
    try:
        conn.execute("SELECT 1 FROM Suppliers LIMIT 1")
        print("Supplier backend is ready!")
    except sqlite3.Error as error:
        print("Database check failed:", error)
    finally:
        conn.close()