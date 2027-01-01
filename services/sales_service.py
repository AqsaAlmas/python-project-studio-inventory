from models.sale import new_sale
from services.data_service import *
from services.stock_service import change_stock

def create():
    customer = ask("Customer name")
    cart = {}
    while True:
        number = ask("Product ID (0 to finish)", int, 0)
        if number == 0:
            break
        p = find("products", number)
        if not p:
            print("Product not found.")
            continue
        quantity = ask("Quantity", int, 1)
        if cart.get(number, 0) + quantity > p["quantity"]:
            print("Insufficient stock. Available:", p["quantity"])
        else:
            cart[number] = cart.get(number, 0) + quantity
    if not cart or ask("Confirm sale? (y/n)").lower() != "y":
        return print("Sale cancelled.")
    with transaction():
        sid = next_id("sales")
        sale = new_sale(sid, customer, today(), 0)
        db["sales"].append(sale)
        for number, q in cart.items():
            p = find("products", number)
            price = p["selling_price"]
            db["sale_items"].append({"sale_item_id": next_id("sale_items"), "sale_id": sid,
                "product_id": number, "quantity": q, "unit_price": price, "subtotal": q * price})
            sale["total_amount"] += q * price
            change_stock(p, "OUT", -q, sid, "Sale")
    print("\n===== SALE RECEIPT =====")
    table(rows([sale]))
    print(f"TOTAL: Rs. {sale['total_amount']:.2f}")

def rows(sales):
    """Sale + Items + Products."""
    return [{"sale": s["sale_id"], "customer": s["customer_name"], "date": s["sale_date"],
             "product": find("products", i["product_id"])["product_name"], "qty": i["quantity"],
             "unit_price": i["unit_price"], "subtotal": i["subtotal"], "total": s["total_amount"]}
            for s in sales for i in db["sale_items"] if i["sale_id"] == s["sale_id"]]

def view():
    table(rows(db["sales"]))

def one():
    s = choose("sales")
    if s:
        table(rows([s]))

def show():
    menu("SALES", [("New sale", create), ("History", view), ("Items of one sale", one)])
