"""
queries.py  -  SQL queries for MedTrack
Owner: Gouda Aymn
"""

from database.database import get_connection


def search_medicines_by_name(name):
    """Return all medicines whose name contains the given text."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Medicines WHERE medicine_name LIKE ?",
        (f"%{name}%",),
    ).fetchall()
    conn.close()
    return rows


def get_all_medicines():
    """Return every medicine, ordered by name."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM Medicines ORDER BY medicine_name").fetchall()
    conn.close()
    return rows


def get_all_categories():
    """Return all categories (for dropdown lists)."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM Categories ORDER BY category_name").fetchall()
    conn.close()
    return rows


def filter_medicines_by_category(category_id):
    """Return all medicines that belong to the given category."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Medicines WHERE category_id = ? ORDER BY medicine_name",
        (category_id,),
    ).fetchall()
    conn.close()
    return rows


def get_low_stock_medicines():
    """Return medicines whose quantity is at or below their minimum quantity."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Medicines WHERE quantity <= min_quantity ORDER BY quantity"
    ).fetchall()
    conn.close()
    return rows


def get_expiring_medicines(days=60):
    """Return medicines that expire within the next `days` days."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Medicines "
        "WHERE expiry_date BETWEEN date('now') AND date('now', ?) "
        "ORDER BY expiry_date",
        (f"+{days} days",),
    ).fetchall()
    conn.close()
    return rows


def get_expired_medicines():
    """Return medicines that are already expired."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Medicines WHERE expiry_date < date('now') ORDER BY expiry_date"
    ).fetchall()
    conn.close()
    return rows

def search_suppliers_by_name(name):
    """Return all suppliers whose name contains the given text."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Suppliers WHERE supplier_name LIKE ? ORDER BY supplier_name",
        (f"%{name}%",),
    ).fetchall()
    conn.close()
    return rows


def get_sales_by_date(date_from, date_to):
    """Return sales between two dates (format YYYY-MM-DD), newest first."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Sales WHERE sale_date BETWEEN ? AND ? ORDER BY sale_date DESC",
        (date_from, date_to),
    ).fetchall()
    conn.close()
    return rows