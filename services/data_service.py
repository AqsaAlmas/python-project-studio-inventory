import copy, json, math, os, re, sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
KEYS = {"categories": "category_id", "suppliers": "supplier_id", "products": "product_id",
        "purchases": "purchase_id", "purchase_items": "purchase_item_id", "sales": "sale_id",
        "sale_items": "sale_item_id", "stock_movements": "movement_id"}
db = {}
os.system("")  # enables colours in the Windows terminal
PINK, PURPLE, GREEN, RESET = "\033[95m", "\033[35m", "\033[92m", "\033[0m"

def load():
    DATA.mkdir(exist_ok=True)
    for name in KEYS:
        path = DATA / f"{name}.json"
        try:
            db[name] = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(db[name], list):
                raise ValueError
        except FileNotFoundError:
            db[name] = []
        except ValueError:
            raise SystemExit(f"Error: data/{path.name} is corrupted. Restore or fix it, then run again.")
    check_integrity()
    check_values()
    save()

def check_integrity():
    """Stop before saving if IDs repeat or a reference is broken."""
    try:
        for name, key in KEYS.items():
            ids = [row[key] for row in db[name]]
            if len(ids) != len(set(ids)):
                raise SystemExit(f"Error: duplicate IDs in data/{name}.json")
        for name, rows in db.items():
            for row in rows:
                for parent, key in KEYS.items():
                    if key in row and parent != name and find(parent, row[key]) is None:
                        raise SystemExit(f"Error: data/{name}.json refers to a missing {key} {row[key]}")
    except (KeyError, TypeError):
        raise SystemExit("Error: a data file has a damaged record.")

def save():
    """Write each file to a temporary file first, then swap it in."""
    for name, rows in db.items():
        temp = DATA / f"{name}.tmp"
        temp.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        os.replace(temp, DATA / f"{name}.json")
    sync_sqlite()

@contextmanager
def transaction():
    """All changes are saved together, or all are undone."""
    snapshot = copy.deepcopy(db)
    try:
        yield
        save()
    except BaseException:
        db.clear()
        db.update(snapshot)
        save()
        raise

def fill(con):
    con.executescript((ROOT / "database_design" / "schema.sql").read_text())
    for name in KEYS:
        for row in db[name]:
            marks = ",".join("?" * len(row))
            con.execute(f"INSERT INTO {name} ({','.join(row)}) VALUES ({marks})", list(row.values()))
    con.commit()

def sync_sqlite():
    """Build a new SQLite copy and replace the old one only if it succeeds."""
    temp = DATA / "inventory.tmp"
    try:
        temp.unlink(missing_ok=True)
        con = sqlite3.connect(temp)
        try:
            fill(con)
        finally:
            con.close()
        os.replace(temp, DATA / "inventory.db")
    except (sqlite3.Error, OSError) as error:
        print("SQLite warning (close DB Browser and try again):", error)

def check_values():
    """Reject missing fields, wrong types and negative values."""
    con = sqlite3.connect(":memory:")
    try:
        con.executescript((ROOT / "database_design" / "schema.sql").read_text())
        for name, rows in db.items():
            columns = {c[1] for c in con.execute(f"PRAGMA table_info({name})")}
            for row in rows:
                numbers = [v for k, v in row.items() if k.endswith(("_id", "price", "cost", "quantity",
                           "total", "amount", "level")) and k != "reference_id"]
                if set(row) != columns or not all(isinstance(v, (int, float)) for v in numbers):
                    raise SystemExit(f"Error: invalid record in data/{name}.json")
        empty = sqlite3.connect(":memory:")
        fill(empty)
        empty.close()
    except sqlite3.Error as error:
        raise SystemExit(f"Error: invalid data: {error}")
    finally:
        con.close()

def next_id(name):
    return max((r[KEYS[name]] for r in db[name]), default=0) + 1

def find(name, value):
    return next((r for r in db[name] if r[KEYS[name]] == value), None)

def today():
    return date.today().isoformat()

def ask(prompt, kind=str, minimum=None, default=None):
    while True:
        text = " ".join(input(prompt + ": ").split())
        if not text and default is not None:
            return default
        try:
            value = kind(text)
            if value == "" or (kind is float and not math.isfinite(value)) or (minimum is not None and not value >= minimum):
                raise ValueError
            return value
        except ValueError:
            print("Invalid input, try again.")

def phone(text):
    if not re.fullmatch(r"\+?[\d -]+", text) or not 7 <= sum(c.isdigit() for c in text) <= 15:
        raise ValueError
    return text

def email(text):
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", text):
        raise ValueError
    return text

def iso_date(text):
    return date.fromisoformat(text).isoformat()

def choose(name):
    record = find(name, ask(f"Enter {KEYS[name]}", int))
    if record is None:
        print("Record not found.")
    return record

def table(rows):
    if not rows:
        print("No records found.")
        return
    heads = list(rows[0])
    widths = [max(len(h), *(len(str(r[h])) for r in rows)) for h in heads]
    for number, line in enumerate([heads] + [[r[h] for h in heads] for r in rows]):
        text = " | ".join(str(v).ljust(w) for v, w in zip(line, widths))
        print(PURPLE + text + RESET if number == 0 else text)

def menu(title, options):
    while True:
        print(f"\n{PINK}--- {title} ---{RESET}")
        for number, (label, _) in enumerate(options, 1):
            print(f"{GREEN}{number}.{RESET} {label}")
        print("0. Back")
        choice = ask("Choice", int, 0)
        if choice == 0:
            return
        if choice <= len(options):
            options[choice - 1][1]()
        else:
            print("Invalid choice.")
