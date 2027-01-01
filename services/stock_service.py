from models.stock_movement import new_stock_movement
from services.data_service import *

def change_stock(product, kind, change, reference, reason):
    """Every stock change passes through here, so history is complete."""
    if kind not in ("IN", "OUT", "ADJUSTMENT") or change == 0 or product["quantity"] + change < 0:
        raise ValueError("Invalid stock movement")
    product["quantity"] += change
    db["stock_movements"].append(new_stock_movement(next_id("stock_movements"), product["product_id"],
        kind, change if kind == "ADJUSTMENT" else abs(change), reference, today(), reason))

def stock_rows(products):
    return [{"id": p["product_id"], "name": p["product_name"], "qty": p["quantity"], "reorder": p["reorder_level"],
             "status": "OUT" if p["quantity"] == 0 else "LOW" if p["quantity"] <= p["reorder_level"] else "OK"}
            for p in products]

def view():
    table(stock_rows(db["products"]))

def low():
    table(stock_rows([p for p in db["products"] if 0 < p["quantity"] <= p["reorder_level"]]))

def out():
    table(stock_rows([p for p in db["products"] if p["quantity"] == 0]))

def adjust():
    p = choose("products")
    if p:
        change = ask("Change (+5 or -2)", int, -p["quantity"])
        if change:
            change_stock(p, "ADJUSTMENT", change, None, ask("Reason"))
            save(); print("New quantity:", p["quantity"])

def history():
    p = choose("products")
    if p:
        table([m for m in db["stock_movements"] if m["product_id"] == p["product_id"]])

def show():
    menu("STOCK", [("Current stock", view), ("Adjust", adjust), ("Low stock", low),
                   ("Out of stock", out), ("Product history", history)])
