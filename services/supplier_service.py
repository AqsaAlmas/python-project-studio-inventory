from models.supplier import new_supplier
from services.data_service import *

FIELDS = ["supplier_name", "contact_person", "phone", "email", "address"]

KINDS = {"phone": phone, "email": email}

def add():
    values = [ask(f.replace("_", " ").title(), KINDS.get(f, str)) for f in FIELDS]
    if any(s["supplier_name"].lower() == values[0].lower() for s in db["suppliers"]):
        return print("Supplier already exists.")
    db["suppliers"].append(new_supplier(next_id("suppliers"), *values))
    save(); print("Supplier added.")

def view():
    table(db["suppliers"])

def search():
    text = ask("Name or ID").lower()
    table([s for s in db["suppliers"] if text in s["supplier_name"].lower() or text == str(s["supplier_id"])])

def update():
    s = choose("suppliers")
    if s:
        new = {f: ask(f"{f} (Enter to keep)", KINDS.get(f, str), default=s[f]) for f in FIELDS}
        if any(x is not s and x["supplier_name"].lower() == new["supplier_name"].lower() for x in db["suppliers"]):
            return print("Supplier already exists.")
        s.update(new)
        save(); print("Updated.")

def delete():
    s = choose("suppliers")
    if s:
        used = db["products"] + db["purchases"]
        if any(r["supplier_id"] == s["supplier_id"] for r in used):
            return print("Cannot delete: supplier is used in other records.")
        db["suppliers"].remove(s); save(); print("Deleted.")

def show():
    menu("SUPPLIERS", [("Add", add), ("View", view), ("Search", search), ("Update", update), ("Delete", delete)])
