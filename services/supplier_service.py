from models.supplier import new_supplier
from services.data_service import *

FIELDS = ["supplier_name", "contact_person", "phone", "email", "address"]

def add():
    values = [ask(f.replace("_", " ").title()) for f in FIELDS]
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
        for f in FIELDS:
            s[f] = ask(f"{f} (Enter to keep)", default=s[f])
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
