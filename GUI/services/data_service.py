"""
data_service.py  -  the BRIDGE between the GUI and the real backend.

The GUI screens never import Backend/ or database/ directly; they only call the
functions in this file.  Each function here:
  1. calls the matching function in  Backend/*.py  (your teammates' code),
  2. reshapes the result (sqlite rows) into simple tuples the screens can show,
  3. turns the backend's True/False answers into (ok, message) pairs.
"""
import sys
from datetime import date, datetime
from pathlib import Path

# ---- make "Backend/" modules and the "database" package importable ----------
ROOT = Path(__file__).resolve().parents[2]            # .../MedTrack-main
for _p in (ROOT, ROOT / "Backend"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from database.database import DB_PATH                  # noqa: E402
from database import queries                           # noqa: E402
import auth                                            # noqa: E402
import medicine_backend                                # noqa: E402
import inventory_backend                               # noqa: E402
import suppliers_backend                               # noqa: E402
import purchases_backend                               # noqa: E402
import sales_backend                                   # noqa: E402
import reports_backend                                 # noqa: E402


def ensure_database():
    """If data/medtrack.db is missing, create it with sample data (db_setup.py)."""
    if not Path(DB_PATH).exists():
        from database import db_setup
        argv, sys.argv = sys.argv, [sys.argv[0]]       # db_setup uses argparse
        try:
            db_setup.main()
        finally:
            sys.argv = argv


# ============================================================ helpers
def fmt_date(iso):
    """'2026-12-01' -> '01/12/2026'  (the format shown in the GUI)."""
    try:
        return datetime.strptime(iso, "%Y-%m-%d").strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return str(iso)


def _relative_day(iso):
    d = datetime.strptime(iso, "%Y-%m-%d").date()
    gap = (date.today() - d).days
    return "Today" if gap == 0 else "Yesterday" if gap == 1 else fmt_date(iso)


def invoice_no(sale_id):  return f"INV-{sale_id:04d}"
def purchase_no(pid):     return f"PUR-{pid:04d}"


def stock_status(stock, minimum):
    """(label, colour kind) used for the coloured badges."""
    if stock == 0:         return "Out of stock", "danger"
    if stock <= minimum:   return "Low stock", "warn"
    return "In stock", "ok"


def expiry_status(days):
    if days < 0:    return "Expired", "danger"
    if days <= 30:  return "Near expiry", "warn"
    return "Valid", "ok"


# ============================================================ login / roles
CURRENT_USER = None                # the logged-in user, set at login


def _uid():
    return CURRENT_USER["user_id"] if CURRENT_USER else None


def login(username, password):
    """-> (True, {'user_id','username','role'})  or  (False, 'error message')"""
    global CURRENT_USER
    ok, result = auth.login_user(username.strip(), password)
    CURRENT_USER = result if ok else None
    return ok, result


def is_admin(user):
    return auth.is_admin(user)


def add_pharmacist(username, password):
    """Create a pharmacist using the currently logged-in admin account."""
    if not CURRENT_USER:
        return False, "Please sign in first"

    create_account = (
        getattr(auth, "add_pharmacist", None)
        or getattr(auth, "create_pharmacist", None)
    )

    if create_account is None:
        return False, "Pharmacist creation is unavailable"

    return create_account(CURRENT_USER["user_id"], username, password)


# ============================================================ categories
def get_categories():
    return [(r["category_id"], r["category_name"]) for r in queries.get_all_categories()]


def get_category_names():
    return [name for _, name in get_categories()]


def _category_id(name):
    return next((cid for cid, n in get_categories() if n == name), None)


# ============================================================ medicines
def get_medicines():
    """-> [(id, name, category, price, stock, min_stock, expiry_iso), ...]"""
    cats = dict(get_categories())
    rows = [(r["medicine_id"], r["medicine_name"], cats.get(r["category_id"], "-"),
             r["price"], r["quantity"], r["min_quantity"], r["expiry_date"])
            for r in medicine_backend.get_all_medicines()]
    return sorted(rows, key=lambda r: r[1].lower())


def add_medicine(name, category, price, qty, minimum, expiry):
    return medicine_backend.add_medicine(_uid(), name, _category_id(category), price, qty, minimum, expiry)


def update_medicine(med_id, name, category, price, qty, minimum, expiry):
    return medicine_backend.update_medicine(_uid(), med_id, name, _category_id(category), price, qty, minimum, expiry)


def delete_medicine(med_id):
    ok, msg = medicine_backend.delete_medicine(_uid(), med_id)
    if not ok and msg.startswith("Cannot"):
        msg = "Cannot delete: this medicine already appears in sales or purchases"
    return ok, msg


# ============================================================ suppliers
_SUPPLIER_RULES = "Name is required, phone must be 11 digits and not used by another supplier"


def get_suppliers():
    """-> [(id, name, phone, address), ...]"""
    return [(r["supplier_id"], r["supplier_name"], r["phone"] or "", r["address"] or "")
            for r in suppliers_backend.get_all_suppliers()]


def add_supplier(name, phone, address):
    ok = suppliers_backend.add_supplier(_uid(), name, phone, address)
    return ok, "Supplier added" if ok else _SUPPLIER_RULES


def update_supplier(supplier_id, name, phone, address):
    ok = suppliers_backend.update_supplier(_uid(), supplier_id, name, phone, address)
    return ok, "Supplier updated" if ok else _SUPPLIER_RULES


def delete_supplier(supplier_id):
    ok = suppliers_backend.delete_supplier(_uid(), supplier_id)
    return ok, "Supplier deleted" if ok else "Cannot delete: this supplier already has purchases"


# ============================================================ inventory / alerts
def get_inventory():
    """-> [(id, name, category, qty, min_qty, expiry_date, days_left), ...]"""
    today, rows = date.today(), []
    for r in inventory_backend.get_inventory():
        exp = date.fromisoformat(r["expiry_date"])
        rows.append((r["medicine_id"], r["medicine_name"], r["category_name"], r["quantity"],
                     r["min_quantity"], exp, (exp - today).days))
    return sorted(rows, key=lambda r: r[1].lower())


def get_low_stock():
    """-> [(id, name, qty, min_qty)]"""
    return [tuple(r) for r in inventory_backend.get_low_stock_medicines()]


def get_alert_items():
    """Short list for the dashboard: [(text, label, kind)] for every stock / expiry problem."""
    out = []
    for _, name, _, qty, minimum, _, days in get_inventory():
        label, kind = stock_status(qty, minimum)
        if kind != "ok":
            out.append((name, label, kind))
        label, kind = expiry_status(days)
        if kind != "ok":
            out.append((name, label, kind))
    return sorted(out, key=lambda a: a[2] != "danger")      # red ones first


# ============================================================ sales
def check_availability(med_id, qty):
    """Backend check: exists, not expired, enough stock.  -> (ok, message)"""
    return inventory_backend.check_medicine_availability(med_id, qty)


def save_sale(user_id, items):
    """items = [(medicine_id, qty, unit_price)]  -> (True, sale_id) or (False, message)"""
    sale_id = sales_backend.add_sale(user_id, date.today().isoformat(),
                                     [(int(m), int(q), float(p)) for m, q, p in items])
    if sale_id:
        return True, sale_id
    return False, "Sale failed: not enough stock or an expired medicine"


def get_recent_sales(limit=8):
    """-> [(invoice_no, day, total)] newest first"""
    rows = sorted(sales_backend.get_all_sales(), key=lambda r: (r["sale_date"], r["sale_id"]), reverse=True)
    return [(invoice_no(r["sale_id"]), _relative_day(r["sale_date"]), round(r["total_amount"]))
            for r in rows[:limit]]


# ============================================================ purchases
def save_purchase(supplier_id, user_id, items):
    """items = [(medicine_id, qty, unit_cost)]  -> (True, purchase_id) or (False, message)"""
    pid = purchases_backend.add_purchase(int(supplier_id), int(user_id), date.today().isoformat(),
                                         [(int(m), int(q), float(c)) for m, q, c in items])
    if pid:
        return True, pid
    return False, "Purchase failed: check the supplier, medicines and quantities"


def get_purchases():
    """-> [(purchase_no, supplier_name, date, total)] newest first"""
    names = {sid: n for sid, n, _, _ in get_suppliers()}
    rows = sorted(purchases_backend.get_all_purchases(), key=lambda r: (r["purchase_date"], r["purchase_id"]), reverse=True)
    return [(purchase_no(r["purchase_id"]), names.get(r["supplier_id"], "?"),
             fmt_date(r["purchase_date"]), round(r["total_amount"])) for r in rows]


# ============================================================ dashboard
def get_dashboard_stats():
    today = date.today().isoformat()
    todays = sum(r["total_amount"] for r in queries.get_sales_by_date(today, today))
    return {"medicines": len(medicine_backend.get_all_medicines()),
            "today_sales": round(todays),
            "low_stock": len(inventory_backend.get_low_stock_medicines()),
            "near_expiry": len(inventory_backend.get_expiring_medicines(30))}


# ============================================================ reports
# Each bridge function below matches a function in Backend/reports_backend.py:
#
#   get_report_totals()          get_total_sales / get_total_purchases /
#                                get_sales_count / get_purchases_count
#   get_report("Top Selling")    get_best_selling_medicines
#   get_low_stock_report()       get_low_stock_report
#   get_expiring_report(days)    get_expiring_report   (today .. today+days only)
#   get_expired_report()         inventory_backend.get_expired_medicines  (already expired;
#                                reports_backend has no expired report, so the inventory one is used)
#   get_expiry_overview(days)    expired + expiring together (what the Expiry tab shows)
#   get_inventory_report(days)   get_inventory_reports  (low stock + expiring) + expired
#
# "Sales" and "Purchases" charts show the WHOLE history in one chart (no daily / monthly split).

def get_report_totals():
    """
    Overview numbers for the Reports screen cards.
    The backend answers False when the user is not allowed (Pharmacists), so those
    entries are left out.   -> {"Total Sales": 16239, "Sales Count": 45, ...}
    """
    uid = _uid()
    totals = {"Total Sales":     reports_backend.get_total_sales(uid),
              "Total Purchases": reports_backend.get_total_purchases(uid),
              "Sales Count":     reports_backend.get_sales_count(uid),
              "Purchases Count": reports_backend.get_purchases_count(uid)}
    return {name: round(value) for name, value in totals.items() if value is not False}


def _low_stock_row(r):
    """sqlite row -> (medicine, category, qty, min_qty, (status label, colour kind))"""
    return (r["medicine_name"], r["category_name"] or "-", r["quantity"], r["min_quantity"],
            stock_status(r["quantity"], r["min_quantity"]))


def _expiring_row(r):
    """sqlite row -> (medicine, category, qty, 'dd/mm/yyyy', days_left, (status label, colour kind))"""
    left = (date.fromisoformat(r["expiry_date"]) - date.today()).days
    return (r["medicine_name"], r["category_name"] or "-", r["quantity"],
            fmt_date(r["expiry_date"]), left, expiry_status(left))


def get_low_stock_report():
    """Backend: reports_backend.get_low_stock_report()  (lowest stock first)."""
    return [_low_stock_row(r) for r in reports_backend.get_low_stock_report()]


def get_expiring_report(days=30):
    """Backend: reports_backend.get_expiring_report(days)  (medicines expiring from today to today+days)."""
    return [_expiring_row(r) for r in reports_backend.get_expiring_report(days)]


def get_expired_report():
    """
    Medicines that are ALREADY expired (expiry date before today), most overdue first.
    Backend: inventory_backend.get_expired_medicines()  - the reports backend only looks forward in time.
    Rows have the same shape as get_expiring_report (days_left is negative).
    """
    category = {m[0]: m[2] for m in get_medicines()}            # medicine_id -> category name
    rows = []
    for r in inventory_backend.get_expired_medicines():
        left = (date.fromisoformat(r["expiry_date"]) - date.today()).days
        rows.append((r["medicine_name"], category.get(r["medicine_id"], "-"), r["quantity"],
                     fmt_date(r["expiry_date"]), left, expiry_status(left)))
    return sorted(rows, key=lambda row: row[4])


def get_expiry_overview(days=30):
    """Expired medicines + medicines expiring within `days`, most urgent first."""
    return sorted(get_expired_report() + get_expiring_report(days), key=lambda row: row[4])


def get_inventory_report(days=30):
    """
    Backend: reports_backend.get_inventory_reports(days)  (+ the expired list from above)
    -> {"low_stock": [...], "expiring": [...], "expired": [...], "error": None or "message"}
    """
    report = reports_backend.get_inventory_reports(days)
    return {"low_stock": [_low_stock_row(r) for r in report["low_stock"]],
            "expiring": [_expiring_row(r) for r in report["expiring"]],
            "expired": get_expired_report(),
            "error": report.get("error")}


def _per_date(rows, date_column):
    """Adds up total_amount per day -> (labels like '05 Nov', values), oldest first."""
    per_day = {}
    for r in rows:
        per_day[r[date_column]] = per_day.get(r[date_column], 0) + r["total_amount"]
    days = sorted(per_day)
    return [datetime.strptime(d, "%Y-%m-%d").strftime("%d %b") for d in days], [round(per_day[d], 2) for d in days]


def get_report(name):
    """-> (labels, values, unit) for the charts: "Sales", "Purchases", "Top Selling", "Inventory"."""
    if name in ("Sales", "Purchases", "Top Selling") and not is_admin(CURRENT_USER):   # financial: admins only
        return ["Admin only"], [0], "EGP"

    if name in ("Sales", "Purchases"):                          # the whole history in one chart
        if name == "Sales":
            labels, values = _per_date(sales_backend.get_all_sales(), "sale_date")
        else:
            labels, values = _per_date(purchases_backend.get_all_purchases(), "purchase_date")
        return (labels, values, "EGP") if values else ([f"No {name.lower()} yet"], [0], "EGP")

    if name == "Top Selling":                                   # Backend: get_best_selling_medicines
        top = reports_backend.get_best_selling_medicines(_uid())[:5]
        if not top:
            return ["No sales yet"], [0], "units"
        return [r["medicine_name"][:16] for r in top], [r["total_quantity"] for r in top], "units"

    totals = {}                                                 # "Inventory": stock per category
    for _, _, cat, qty, *_ in get_inventory():
        totals[cat] = totals.get(cat, 0) + qty
    return list(totals), list(totals.values()), "units"
