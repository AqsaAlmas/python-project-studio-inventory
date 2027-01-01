from models.category import new_category
from services.data_service import *

def name_taken(name, own=None):
    return any(c["category_name"].lower() == name.lower() and c is not own for c in db["categories"])

def add():
    name = ask("Category name")
    if name_taken(name):
        return print("Category already exists.")
    db["categories"].append(new_category(next_id("categories"), name, ask("Description", default="")))
    save(); print("Category added.")

def view():
    table(db["categories"])

def search():
    text = ask("Name or ID").lower()
    table([c for c in db["categories"] if text in c["category_name"].lower() or text == str(c["category_id"])])

def update():
    c = choose("categories")
    if c:
        name = ask("New name (Enter to keep)", default=c["category_name"])
        if name_taken(name, c):
            return print("Category already exists.")
        c.update(category_name=name, description=ask("Description (Enter to keep)", default=c["description"]))
        save(); print("Updated.")

def delete():
    c = choose("categories")
    if c:
        if any(p["category_id"] == c["category_id"] for p in db["products"]):
            return print("Cannot delete: category has products.")
        db["categories"].remove(c); save(); print("Deleted.")

def show():
    menu("CATEGORIES", [("Add", add), ("View", view), ("Search", search), ("Update", update), ("Delete", delete)])
