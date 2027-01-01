from models.purchase import new_purchase
from services.data_service import *
from services.stock_service import change_stock

def create():
    supplier = choose("suppliers")
    if not supplier:
        return
    cart = []
    while True:
        number = ask("Product ID (0 to finish)", int, 0)
        if number == 0:
            break
        p = find("products", number)
        if not p:
            print("Product not found.")
            continue
        if p["supplier_id"] != supplier["supplier_id"]:
            print("This product is not supplied by the selected supplier.")
            continue
        cart.append((p, ask("Quantity", int, 1), ask("Unit cost", float, 0)))
    if not cart or ask("Confirm purchase? (y/n)").lower() != "y":
        return print("Purchase cancelled.")
    with transaction():
        pid = next_id("purchases")
        total = sum(q * cost for _, q, cost in cart)
        db["purchases"].append(new_purchase(pid, supplier["supplier_id"], today(), total, "CONFIRMED"))
        for p, q, cost in cart:
            db["purchase_items"].append({"purchase_item_id": next_id("purchase_items"), "purchase_id": pid,
                "product_id": p["product_id"], "quantity": q, "unit_cost": cost, "subtotal": q * cost})
            change_stock(p, "IN", q, pid, "Purchase")
    print(f"Purchase {pid} saved. Total: Rs. {total:.2f}")

def rows(purchases):
    """Purchase + Supplier + Items + Products."""
    return [{"purchase": pu["purchase_id"], "date": pu["purchase_date"],
             "supplier": find("suppliers", pu["supplier_id"])["supplier_name"],
             "product": find("products", i["product_id"])["product_name"],
             "qty": i["quantity"], "unit_cost": i["unit_cost"], "subtotal": i["subtotal"],
             "total": pu["total_amount"]}
            for pu in purchases for i in db["purchase_items"] if i["purchase_id"] == pu["purchase_id"]]

def view():
    table(rows(db["purchases"]))

def show():
    menu("PURCHASES", [("New purchase", create), ("History", view)])
