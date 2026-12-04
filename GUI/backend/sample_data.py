"""
TEMPORARY backend: in-memory sample data.
The GUI only talks to the functions in this file, so later your teammate can
replace the bodies with real database calls without touching any screen.
"""
from datetime import date, timedelta

TODAY = date.today()

# name, category, manufacturer, price, stock, min_stock
_medicines = [
    ["Panadol 500mg",   "Pain relief", "GSK",        50, 120, 30],
    ["Brufen 400mg",    "Pain relief", "Abbott",     65,  15, 25],
    ["Cataflam 50mg",   "Pain relief", "Novartis",   72,  64, 20],
    ["Vitamin C 1000",  "Vitamins",    "Cid",        80, 200, 40],
    ["Centrum Adults",  "Vitamins",    "Pfizer",    210,  35, 15],
    ["Augmentin 1g",    "Antibiotics", "GSK",       160,   8, 20],
    ["Zithromax 500",   "Antibiotics", "Pfizer",    145,  42, 15],
    ["Ventolin Inhaler","Respiratory", "GSK",        95,   0, 10],
    ["Otrivin Spray",   "Respiratory", "Novartis",   55,  27, 12],
    ["Nexium 40mg",     "Digestive",   "AstraZeneca",185,  18, 10],
]

# name, phone, email, city, contact person
_suppliers = [
    ["Nile Pharma",    "0100 123 4567", "info@nilepharma.com", "Cairo",      "Ahmed Samir"],
    ["Delta Medical",  "0111 987 6543", "sales@deltamed.com",  "Tanta",      "Mona Adel"],
    ["Alex Drug Co.",  "0122 555 0101", "orders@alexdrug.com", "Alexandria", "Khaled Nabil"],
    ["Cairo Health",   "0155 222 3344", "hello@cairohealth.eg","Giza",       "Sara Hassan"],
]

# medicine, batch, qty, days until expiry (negative = already expired)
_batches = [
    ["Panadol 500mg",   "P101", 20,  400],
    ["Panadol 500mg",   "P102", 100, 700],
    ["Brufen 400mg",    "B201", 15,   25],
    ["Augmentin 1g",    "A330",  8,    3],
    ["Vitamin C 1000",  "V550", 200, 365],
    ["Cataflam 50mg",   "C410", 64,  -12],
    ["Zithromax 500",   "Z120", 42,  210],
    ["Ventolin Inhaler","V901",  0,   90],
    ["Otrivin Spray",   "O777", 27,   18],
    ["Nexium 40mg",     "N808", 18,  300],
]

_recent_sales = [
    ["INV-1042", "Today",     180],
    ["INV-1041", "Today",      95],
    ["INV-1040", "Yesterday", 420],
    ["INV-1039", "Yesterday",  65],
    ["INV-1038", "2 days ago",310],
]

_purchases = [
    ["PUR-310", "Nile Pharma",   "Today",      3200],
    ["PUR-309", "Delta Medical", "3 days ago", 1850],
    ["PUR-308", "Alex Drug Co.", "Last week",  5400],
]

CATEGORIES = ["Pain relief", "Vitamins", "Antibiotics", "Respiratory", "Digestive"]


# ---------------- Medicines ----------------
def get_medicines():          return [tuple(m) for m in _medicines]
def add_medicine(row):        _medicines.append(list(row))
def update_medicine(old_name, row):
    for i, m in enumerate(_medicines):
        if m[0] == old_name: _medicines[i] = list(row)
def delete_medicine(name):
    _medicines[:] = [m for m in _medicines if m[0] != name]

# ---------------- Suppliers ----------------
def get_suppliers():          return [tuple(s) for s in _suppliers]
def add_supplier(row):        _suppliers.append(list(row))
def update_supplier(old_name, row):
    for i, s in enumerate(_suppliers):
        if s[0] == old_name: _suppliers[i] = list(row)
def delete_supplier(name):
    _suppliers[:] = [s for s in _suppliers if s[0] != name]

# ---------------- Inventory ----------------
def get_inventory():
    """Returns (medicine, batch, category, qty, expiry_date, days_left)."""
    cat = {m[0]: m[1] for m in _medicines}
    rows = []
    for name, batch, qty, days in _batches:
        rows.append((name, batch, cat.get(name, "-"), qty,
                     TODAY + timedelta(days=days), days))
    return rows

def expiry_status(days):
    """Returns (label, colour_kind) for a batch."""
    if days < 0:   return "Expired", "danger"
    if days <= 30: return "Near expiry", "warn"
    return "Valid", "ok"

def stock_status(stock, minimum):
    if stock == 0:        return "Out of stock", "danger"
    if stock <= minimum:  return "Low stock", "warn"
    return "In stock", "ok"

# ---------------- Dashboard / sales / purchases ----------------
def get_recent_sales():       return [tuple(s) for s in _recent_sales]
def get_purchases():          return [tuple(p) for p in _purchases]

def get_dashboard_stats():
    low  = sum(1 for m in _medicines if m[4] <= m[5])
    near = sum(1 for b in _batches if b[3] <= 30)
    return {"medicines": len(_medicines), "today_sales": 4500,
            "low_stock": low, "near_expiry": near}

def save_sale(items):
    """items = [(medicine, qty, total), ...]  ->  returns the new invoice number."""
    number = "INV-%d" % (1043 + len(_recent_sales))
    _recent_sales.insert(0, [number, "Today", sum(i[2] for i in items)])
    for name, qty, _ in items:                       # reduce stock
        for m in _medicines:
            if m[0] == name: m[4] = max(0, m[4] - qty)
    return number

def save_purchase(supplier, items):
    """items = [(medicine, batch, expiry, qty, price, total), ...]"""
    number = "PUR-%d" % (311 + len(_purchases))
    _purchases.insert(0, [number, supplier, "Today", sum(i[5] for i in items)])
    for name, _, _, qty, _, _ in items:              # increase stock
        for m in _medicines:
            if m[0] == name: m[4] += qty
    return number

# ---------------- Reports ----------------
def get_report(name):
    """Returns (labels, values, unit) for the Reports screen."""
    reports = {
        "Daily Sales":   (["Sat", "Sun", "Mon", "Tue", "Wed", "Thu", "Fri"],
                          [3200, 2800, 4100, 3900, 4500, 5200, 4800], "EGP"),
        "Monthly Sales": (["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
                          [82000, 91000, 87000, 99000, 105000, 61000], "EGP"),
        "Purchases":     (["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
                          [60000, 64000, 58000, 71000, 76000, 40000], "EGP"),
        "Top Selling":   (["Panadol", "Vitamin C", "Brufen", "Cataflam", "Otrivin"],
                          [420, 360, 290, 240, 180], "units"),
    }
    if name == "Inventory":
        totals = {}
        for m in _medicines: totals[m[1]] = totals.get(m[1], 0) + m[4]
        return list(totals.keys()), list(totals.values()), "units"
    return reports[name]
