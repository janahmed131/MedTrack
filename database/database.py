"""
database.py  -  Database connection for MedTrack
Owner: Gouda Aymn
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "medtrack.db"

def get_connection():
    """Open the MedTrack database and return the connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn