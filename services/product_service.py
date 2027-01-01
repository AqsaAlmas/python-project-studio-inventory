from models.product import new_product
from services.data_service import *
from services.stock_service import change_stock

def joined(products):
    """Product + Category + Supplier (join by matching IDs)."""
    return [{"id": p["product_id"], "name": p["product_name"],
             "category": find("categories", p["category_id"])["category_name"],
             "supplier": find("suppliers", p["supplier_id"])["supplier_name"],
             "buy": p["purchase_price"], "sell": p["selling_price"], "qty": p["quantity"]} for p in products]

def add():
    if not db["categories"] or not db["suppliers"]:
        return print("Add a category and a supplier first.")
    name = ask("Product name")
    if any(p["product_name"].lower() == name.lower() for p in db["products"]):
        return print("Product already exists.")
    category = choose("categories")
    supplier = choose("suppliers") if category else None
    if not supplier:
        return
    p = new_product(next_id("products"), name, category["category_id"], supplier["supplier_id"],
                    ask("Purchase price", float, 0), ask("Selling price", float, 0), 0,
                    ask("Reorder level", int, 0), today())
    quantity = ask("Opening quantity", int, 0)
    db["products"].append(p)
    if quantity:
        change_stock(p, "ADJUSTMENT", quantity, None, "Opening stock")
    save(); print("Product added.")

def view():
    table(joined(db["products"]))

def search():
    text = ask("Name or ID").lower()
    table(joined([p for p in db["products"] if text in p["product_name"].lower() or text == str(p["product_id"])]))

def update():
    p = choose("products")
    if p:
        name = ask("Name (Enter to keep)", default=p["product_name"])
        if any(x is not p and x["product_name"].lower() == name.lower() for x in db["products"]):
            return print("Product already exists.")
        p["product_name"] = name
        for field, name in [("category_id", "categories"), ("supplier_id", "suppliers")]:
            new = ask(f"{field} (Enter to keep)", int, default=p[field])
            if find(name, new):
                p[field] = new
            else:
                print("ID not found, old value kept.")
        for field, kind in [("purchase_price", float), ("selling_price", float), ("reorder_level", int)]:
            p[field] = ask(f"{field} (Enter to keep)", kind, 0, p[field])
        save(); print("Updated.")

def delete():
    p = choose("products")
    if p:
        history = db["purchase_items"] + db["sale_items"] + db["stock_movements"]
        if any(r["product_id"] == p["product_id"] for r in history):
            return print("Cannot delete: product has transaction history.")
        db["products"].remove(p); save(); print("Deleted.")

def show():
    menu("PRODUCTS", [("Add", add), ("View", view), ("Search", search), ("Update", update), ("Delete", delete)])
