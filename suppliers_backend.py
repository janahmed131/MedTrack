import sqlite3
def connect_db():
    conn=sqlite3.connect("pharmacy.db")
    return conn
def create_suppliers_table():
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS SUPPLIERS(
        supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_name TEXT NOT NULL,
        phone TEXT NOT NULL,
        address TEXT
        )
"""
    )
    conn.commit()
    conn.close()
def validate_supplier(supplier_name,phone):
    if not supplier_name or not phone :
        return False
    if not phone.isdigit() or len(phone)!=11:
        return False


    return True
def add_supplier(supplier_name,phone,address=""):
    if not validate_supplier(supplier_name,phone):
        return False
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute(
        """SELECT supplier_id FROM SUPPLIERS WHERE phone = ? """,(phone,)
    )
    existing_supplier=cursor.fetchone()
    if existing_supplier:
        conn.close()
        return False
    cursor.execute("""INSERT INTO SUPPLIERS (supplier_name,phone,address) 
    VALUES (?,?,?)""",(supplier_name,phone,address)
)
    conn.commit()
    conn.close()
    return True
def get_all_suppliers():
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute("SELECT * FROM SUPPLIERS")
    suppliers=cursor.fetchall()
    conn.close()
    return suppliers
def get_supplier_by_id(supplier_id):
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute("""SELECT * FROM SUPPLIERS 
    WHERE supplier_id = ?
    """, (supplier_id,)) 
    supplier=cursor.fetchone()
    conn.close()
    return supplier
def update_supplier(supplier_id,supplier_name,phone,address=""):
    if not validate_supplier(supplier_name,phone):
        return False
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute("""SELECT supplier_id FROM SUPPLIERS
    WHERE (phone = ?)
    AND supplier_id != ?
""",(phone,supplier_id))
    existing_supplier=cursor.fetchone()
    if existing_supplier:
        conn.close()
        return False
    cursor.execute("""UPDATE SUPPLIERS SET supplier_name = ?, phone = ?, address=?
    WHERE supplier_id=?
""",(supplier_name,phone,address,supplier_id))
    updated=cursor.rowcount>0
    conn.commit()
    conn.close()
    return updated
def delete_supplier(supplier_id):
    conn=connect_db()
    cursor=conn.cursor()
    cursor.execute("""DELETE FROM SUPPLIERS WHERE supplier_id=?
""",(supplier_id,))
    deleted=cursor.rowcount>0
    conn.commit()
    conn.close()
    return deleted
if __name__=="__main__":
    create_suppliers_table()
    print("Supplier backend is ready!")
