"""
db_setup.py  -  MedTrack database setup
Owner: Gouda Aymn
"""

import argparse
import hashlib
import hmac
import os
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "medtrack.db"


# ---------------------------------------------------------------------------
# 1. Password hashing  (agree with the Auth developer to reuse these two functions)
# ---------------------------------------------------------------------------
def hash_password(password: str) -> str:
    """Return 'salt$hash' (both hex). A random salt makes equal passwords look different."""
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Hash the entered password with the stored salt and compare with the stored hash."""
    salt_hex, hash_hex = stored.split("$")
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 100_000
    )
    return hmac.compare_digest(digest.hex(), hash_hex)


# ---------------------------------------------------------------------------
# 2. Schema (8 tables)
# ---------------------------------------------------------------------------
SCHEMA = """
CREATE TABLE Users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('Admin', 'Pharmacist'))
);

CREATE TABLE Categories (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE
);

CREATE TABLE Suppliers (
    supplier_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_name TEXT NOT NULL,
    phone         TEXT,
    address       TEXT
);

CREATE TABLE Medicines (
    medicine_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    medicine_name TEXT NOT NULL,
    category_id   INTEGER NOT NULL,
    price         REAL NOT NULL CHECK (price >= 0),
    quantity      INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    min_quantity  INTEGER NOT NULL DEFAULT 10 CHECK (min_quantity >= 0),
    expiry_date   TEXT NOT NULL,                       -- format YYYY-MM-DD
    FOREIGN KEY (category_id) REFERENCES Categories(category_id)
);

CREATE TABLE Purchases (
    purchase_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id   INTEGER NOT NULL,
    user_id       INTEGER NOT NULL,
    purchase_date TEXT NOT NULL,                       -- format YYYY-MM-DD
    total_amount  REAL NOT NULL DEFAULT 0,
    FOREIGN KEY (supplier_id) REFERENCES Suppliers(supplier_id),
    FOREIGN KEY (user_id)     REFERENCES Users(user_id)
);

CREATE TABLE Purchase_Details (
    detail_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    purchase_id INTEGER NOT NULL,
    medicine_id INTEGER NOT NULL,
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    unit_cost   REAL NOT NULL CHECK (unit_cost >= 0),
    FOREIGN KEY (purchase_id) REFERENCES Purchases(purchase_id),
    FOREIGN KEY (medicine_id) REFERENCES Medicines(medicine_id)
);

CREATE TABLE Sales (
    sale_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL,
    sale_date    TEXT NOT NULL,                        -- format YYYY-MM-DD
    total_amount REAL NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES Users(user_id)
);

CREATE TABLE Sale_Details (
    detail_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_id     INTEGER NOT NULL,
    medicine_id INTEGER NOT NULL,
    quantity    INTEGER NOT NULL CHECK (quantity > 0),
    unit_price  REAL NOT NULL CHECK (unit_price >= 0),
    FOREIGN KEY (sale_id)     REFERENCES Sales(sale_id),
    FOREIGN KEY (medicine_id) REFERENCES Medicines(medicine_id)
);
"""

# 3. Sample data definitions
# (username, plain password, role)  -> passwords are hashed before saving

USERS = [
    ("Judy", "Judy@123", "Admin"),
    ("Jana Ahmed", "Jana@321", "Admin"),
    ("Jana Mohamed", "Jana@123", "Pharmacist"),
    ("Habiba", "Habiba@123", "Pharmacist"),
    ("Gouda", "Gouda@123", "Pharmacist"),
]

CATEGORIES = [
    "Pain Relief",
    "Antibiotics",
    "Vitamins & Supplements",
    "Cold & Flu",
    "Digestive",
    "Allergy",
    "Diabetes",
    "Cardiovascular",
    "Skin Care",
    "First Aid",
]

# (name, phone, address)
SUPPLIERS = [
    ("Nile Pharma Distribution", "01012345601", "12 Tahrir St, Cairo"),
    ("Delta Medical Supplies", "01012345602", "45 El-Gomhoria St, Mansoura"),
    ("Alexandria Drug Co.", "01012345603", "8 Corniche Rd, Alexandria"),
    ("Pyramids Health Trading", "01012345604", "30 Pyramids Rd, Giza"),
    ("Cairo United Pharma", "01012345605", "17 Nasr City, Cairo"),
    ("Sinai Medical Imports", "01012345606", "5 Port Said St, Ismailia"),
]

# (name, category number 1-10, price EGP, FINAL stock quantity, min_quantity, expiry offset in days from today)
#   negative offset  -> already expired
#   small positive   -> expiring soon
#   quantity <= min  -> low stock
MEDICINES = [
    ("Panadol Extra 500mg", 1, 35.0, 120, 20, 540),
    ("Brufen 400mg", 1, 42.5, 8, 20, 400),  # low stock
    ("Cataflam 50mg", 1, 58.0, 65, 15, 480),
    ("Augmentin 1g", 2, 135.0, 45, 15, 25),  # expiring soon
    ("Zithrax 500mg", 2, 98.0, 5, 10, 300),  # low stock
    ("Flagyl 500mg", 2, 28.5, 70, 15, 350),
    ("Vitamin C 1000mg", 3, 55.0, 150, 25, 600),
    ("Neurobion Forte", 3, 80.0, 38, 10, 45),  # expiring soon
    ("Calcium D3 Tablets", 3, 65.0, 0, 15, 450),  # out of stock
    ("Comtrex", 4, 38.0, 90, 20, 380),
    ("Congestal", 4, 32.0, 12, 20, 210),  # low stock
    ("Strepsils Lozenges", 4, 30.0, 110, 25, -15),  # expired
    ("Antodine", 5, 24.0, 85, 20, 500),
    ("Buscopan 10mg", 5, 45.0, 55, 15, 60),  # expiring soon
    ("Motilium 10mg", 5, 40.0, 9, 15, 320),  # low stock
    ("Claritine 10mg", 6, 36.0, 60, 15, 520),
    ("Telfast 120mg", 6, 72.0, 30, 10, 420),
    ("Zyrtec 10mg", 6, 68.0, 48, 10, -40),  # expired
    ("Glucophage 500mg", 7, 33.0, 95, 20, 450),
    ("Diamicron MR 60mg", 7, 60.0, 40, 10, 380),
    ("Amaryl 2mg", 7, 52.0, 14, 15, 20),  # low stock + expiring
    ("Concor 5mg", 8, 85.0, 50, 10, 500),
    ("Aspocid 75mg", 8, 18.0, 130, 30, 650),
    ("Norvasc 5mg", 8, 78.0, 35, 10, 30),  # expiring soon
    ("Fucidin Cream", 9, 82.0, 42, 10, 400),
    ("Betadine Ointment", 9, 35.0, 58, 10, 550),
    ("Panthenol Cream", 9, 48.0, 6, 10, 280),  # low stock
    ("Medical Gauze Pack", 10, 12.0, 200, 40, 900),
    ("Antiseptic Solution 100ml", 10, 22.0, 75, 20, -8),  # expired
    ("Adhesive Bandage Box", 10, 25.0, 88, 20, 720),
]


# ---------------------------------------------------------------------------
# 4. Helper functions
# ---------------------------------------------------------------------------
def get_connection(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")  # IMPORTANT: off by default in SQLite
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)


def insert_basic_data(conn: sqlite3.Connection, today: date) -> None:
    """Users, categories, suppliers and medicines (stock is set later)."""
    conn.executemany(
        "INSERT INTO Users (username, password_hash, role) VALUES (?, ?, ?)",
        [(u, hash_password(p), r) for u, p, r in USERS],
    )
    conn.executemany(
        "INSERT INTO Categories (category_name) VALUES (?)", [(c,) for c in CATEGORIES]
    )
    conn.executemany(
        "INSERT INTO Suppliers (supplier_name, phone, address) VALUES (?, ?, ?)",
        SUPPLIERS,
    )
    # quantity starts at 0; purchases and sales will bring it to the final value
    conn.executemany(
        """INSERT INTO Medicines (medicine_name, category_id, price, quantity,
                                  min_quantity, expiry_date)
           VALUES (?, ?, ?, 0, ?, ?)""",
        [
            (n, c, p, mn, (today + timedelta(days=d)).isoformat())
            for n, c, p, _q, mn, d in MEDICINES
        ],
    )


def insert_transactions(conn: sqlite3.Connection, today: date) -> None:
    """
    Creates sales first, then purchases that cover (sold + final stock), so the
    numbers are consistent:  final quantity = total purchased - total sold.
    """
    rng = random.Random(42)  # fixed seed -> same data every run
    meds = {i + 1: m for i, m in enumerate(MEDICINES)}  # medicine_id -> tuple
    expiry = {i: today + timedelta(days=m[5]) for i, m in meds.items()}

    # ---- Sales: 45 invoices spread over the last 60 days ----
    sold = {i: 0 for i in meds}  # total sold per medicine
    seller_ids = [1, 3, 3, 4, 4]  # mostly pharmacists
    for _ in range(45):
        sale_date = today - timedelta(days=rng.randint(1, 60))
        # only medicines that were not expired on that day
        available = [i for i in meds if expiry[i] > sale_date]
        chosen = rng.sample(available, rng.randint(1, 4))
        lines = [(i, rng.randint(1, 5), meds[i][2]) for i in chosen]
        total = round(sum(q * p for _, q, p in lines), 2)
        cur = conn.execute(
            "INSERT INTO Sales (user_id, sale_date, total_amount) VALUES (?, ?, ?)",
            (rng.choice(seller_ids), sale_date.isoformat(), total),
        )
        for med_id, qty, price in lines:
            conn.execute(
                "INSERT INTO Sale_Details (sale_id, medicine_id, quantity, unit_price) "
                "VALUES (?, ?, ?, ?)",
                (cur.lastrowid, med_id, qty, price),
            )
            sold[med_id] += qty

    # ---- Purchases: each supplier delivers its medicines in 2 shipments ----
    # supplier of a medicine depends on its category (10 categories -> 6 suppliers)
    supplier_of = {i: (m[1] - 1) % len(SUPPLIERS) + 1 for i, m in meds.items()}
    for supplier_id in range(1, len(SUPPLIERS) + 1):
        supplier_meds = [i for i in meds if supplier_of[i] == supplier_id]
        for shipment, days_ago in ((1, rng.randint(95, 110)), (2, rng.randint(65, 80))):
            lines = []
            for i in supplier_meds:
                needed = sold[i] + meds[i][3]  # sold + final stock
                part = (
                    round(needed * 0.6)
                    if shipment == 1
                    else needed - round(needed * 0.6)
                )
                if part > 0:
                    lines.append(
                        (i, part, round(meds[i][2] * 0.75, 2))
                    )  # cost = 75% of price
            if not lines:
                continue
            total = round(sum(q * c for _, q, c in lines), 2)
            purchase_date = (today - timedelta(days=days_ago)).isoformat()
            cur = conn.execute(
                "INSERT INTO Purchases (supplier_id, user_id, purchase_date, total_amount) "
                "VALUES (?, ?, ?, ?)",
                (supplier_id, rng.choice([1, 2]), purchase_date, total),
            )  # admins buy
            for med_id, qty, cost in lines:
                conn.execute(
                    "INSERT INTO Purchase_Details (purchase_id, medicine_id, quantity, unit_cost) "
                    "VALUES (?, ?, ?, ?)",
                    (cur.lastrowid, med_id, qty, cost),
                )

    # ---- Final stock = purchased - sold ----
    conn.execute("""
        UPDATE Medicines SET quantity =
            COALESCE((SELECT SUM(quantity) FROM Purchase_Details
                      WHERE Purchase_Details.medicine_id = Medicines.medicine_id), 0)
          - COALESCE((SELECT SUM(quantity) FROM Sale_Details
                      WHERE Sale_Details.medicine_id = Medicines.medicine_id), 0)
    """)


def print_summary(conn: sqlite3.Connection) -> None:
    print("Database created:", DB_PATH)
    for table in (
        "Users",
        "Categories",
        "Suppliers",
        "Medicines",
        "Purchases",
        "Purchase_Details",
        "Sales",
        "Sale_Details",
    ):
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:<18} {count} rows")
    print("\nDefault accounts:")
    for u, p, r in USERS:
        print(f"  {r:<11} username: {u:<11} password: {p}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create the MedTrack database with sample data."
    )
    parser.add_argument("--today", help="fixed date YYYY-MM-DD (default: real today)")
    args = parser.parse_args()
    today = date.fromisoformat(args.today) if args.today else date.today()

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()  # start from a clean file

    conn = get_connection(DB_PATH)
    try:
        create_tables(conn)
        insert_basic_data(conn, today)
        insert_transactions(conn, today)
        conn.commit()  # save everything at once
        print_summary(conn)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
