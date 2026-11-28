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
    rows = conn.execute(
        "SELECT * FROM Medicines ORDER BY medicine_name"
    ).fetchall()
    conn.close()
    return rows


def get_all_categories():
    """Return all categories (for dropdown lists)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Categories ORDER BY category_name"
    ).fetchall()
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