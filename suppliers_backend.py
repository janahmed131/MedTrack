import sqlite3
import re
def connect_db():
    return sqlite3.connect("pharmacy.db")
def create_suppliers_table():
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS Suppliers(
        supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT NOT NULL,
        address TEXT
        )
"""
    )
    conn.commit()
    conn.close()
def validate_supplier(name,phone,email):
    if not name or not phone or not email:
        return False
    if not phone.isdigit() or len(phone)!=11:
        return False
    if not re.match(r"^[\w.-]+@[\w.-]+\.\w+$", email):
        return False
    return True
def add_supplier(name,phone,email,address=""):
    if not validate_supplier(name,phone,email):
        return False
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute(
        """SELECT supplier_id FROM Suppliers WHERE phone = ? OR email = ?""",(phone,email)
    )
    existing_supplier=cursor.fetchone()
    if existing_supplier:
        conn.close()
        return False
    cursor.execute("""INSERT INTO Suppliers (name,phone,email,address) 
    VALUES (?,?,?,?)""",(name,phone,email,address)
)
    conn.commit()
    conn.close()
    return True
def get_all_suppliers():
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute("SELECT * FROM Suppliers")
    suppliers=cursor.fetchall()
    conn.close()
    return suppliers
def get_supplier_by_id(supplier_id):
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute("""SELECT * FROM Suppliers 
    WHERE supplier_id = ?
    """, (supplier_id,)) 
    supplier=cursor.fetchone()
    conn.close()
    return supplier
def update_supplier(supplier_id,name,phone,email,address=""):
    if not validate_supplier(name,phone,email):
        return False
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute("""SELECT supplier_id FROM Suppliers
    WHERE (phone = ? OR email = ?)
    AND supplier_id != ?
""",(phone,email,supplier_id))
    existing_supplier=cursor.fetchone()
    if existing_supplier:
        conn.close()
        return False
    cursor.execute("""UPDATE Suppliers SET name = ?, phone = ?, email = ?, address=?
    WHERE supplier_id=?
""",(name,phone,email,address,supplier_id))
    updated=cursor.rowcount>0
    conn.commit()
    conn.close()
    return updated
def delete_supplier(supplier_id):
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute("""DELETE FROM Suppliers WHERE supplier_id=?
""",(supplier_id,))
    deleted=cursor.rowcount>0
    conn.commit()
    conn.close()
    return deleted
if __name__=="__main__":
    create_suppliers_table()
    print("Supplier backend is ready!")
