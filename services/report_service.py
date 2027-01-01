from services.data_service import *
from services import purchase_service, sales_service, stock_service
from services.product_service import joined

def by(field, name):
    record = choose(name)
    if record:
        table(joined([p for p in db["products"] if p[field] == record[field]]))

def supplier_purchases():
    s = choose("suppliers")
    if s:
        table(purchase_service.rows([x for x in db["purchases"] if x["supplier_id"] == s["supplier_id"]]))

def product_transactions():
    p = choose("products")
    if p:
        key = p["product_id"]
        for title, name in [("PURCHASES", "purchase_items"), ("SALES", "sale_items"), ("MOVEMENTS", "stock_movements")]:
            print("\n" + title)
            table([r for r in db[name] if r["product_id"] == key])

def relationships():
    menu("RELATIONSHIP REPORTS", [
        ("Product + category + supplier", lambda: table(joined(db["products"]))),
        ("Products of a category", lambda: by("category_id", "categories")),
        ("Products of a supplier", lambda: by("supplier_id", "suppliers")),
        ("Purchases of a supplier", supplier_purchases),
        ("All purchases joined", purchase_service.view),
        ("All sales joined", sales_service.view),
        ("Items of a sale", sales_service.one),
        ("Transactions of a product", product_transactions),
        ("Product + stock movements", lambda: table([
            {"product": find("products", m["product_id"])["product_name"], "type": m["movement_type"],
             "qty": m["quantity"], "date": m["movement_date"], "reason": m["reason"],
             "ref": m["reference_id"]} for m in db["stock_movements"]]))])

def price_range():
    low, high = ask("Minimum price", float, 0), ask("Maximum price", float, 0)
    found = [p for p in db["products"] if low <= p["selling_price"] <= high]
    table(joined(sorted(found, key=lambda p: p["selling_price"], reverse=True)))

def movement_supplier(m):
    if m["movement_type"] == "IN":  # the supplier of that purchase
        return find("purchases", m["reference_id"])["supplier_id"]
    return find("products", m["product_id"])["supplier_id"]

def transactions():
    start = ask("From date YYYY-MM-DD (Enter for all)", iso_date, default="")
    end = ask("To date (Enter for all)", iso_date, default="9999-12-31")
    if start > end:
        return print("From date cannot be after To date.")
    kind = ask("Type IN/OUT/ADJUSTMENT (Enter for all)", default="").upper()
    product = ask("Product ID (0 for all)", int, 0, 0)
    supplier = ask("Supplier ID (0 for all)", int, 0, 0)
    table([m for m in db["stock_movements"]
           if start <= m["movement_date"] <= end
           and kind in ("", m["movement_type"])
           and product in (0, m["product_id"])
           and supplier in (0, movement_supplier(m))])

def date_filter(name, field, rows):
    day = ask("Date YYYY-MM-DD", iso_date)
    table(rows([r for r in db[name] if r[field] == day]))

def sorter(name, field, show_rows):
    reverse = ask("1 = ascending, 2 = descending", int, 1) == 2
    table(show_rows(sorted(db[name], key=lambda r: str(r[field]).lower() if isinstance(r[field], str) else r[field],
                           reverse=reverse)))

def filtering():
    options = [("Filter: category", lambda: by("category_id", "categories")),
               ("Filter: supplier", lambda: by("supplier_id", "suppliers")),
               ("Filter: price range", price_range),
               ("Filter: in stock", lambda: table(joined([p for p in db["products"] if p["quantity"] > 0]))),
               ("Filter: low stock", stock_service.low), ("Filter: out of stock", stock_service.out),
               ("Filter: transactions", transactions),
               ("Filter: purchase date", lambda: date_filter("purchases", "purchase_date", purchase_service.rows)),
               ("Filter: sale date", lambda: date_filter("sales", "sale_date", sales_service.rows))]
    for label, field in [("name", "product_name"), ("selling price", "selling_price"),
                         ("quantity", "quantity"), ("purchase price", "purchase_price")]:
        options.append((f"Sort: {label}", lambda f=field: sorter("products", f, joined)))
    options += [("Sort: purchase date", lambda: sorter("purchases", "purchase_date", purchase_service.rows)),
                ("Sort: sale date", lambda: sorter("sales", "sale_date", sales_service.rows)),
                ("Sort: sale total", lambda: sorter("sales", "total_amount", sales_service.rows))]
    menu("FILTERING AND SORTING", options)

def totals(rows, key, value):
    result = {}
    for r in rows:
        result[r[key]] = result.get(r[key], 0) + r[value]
    return result

def inventory():
    products = db["products"]
    print("Products:", len(products), "| Categories:", len(db["categories"]))
    print("Total quantity:", sum(p["quantity"] for p in products))
    print("Purchase value:", sum(p["quantity"] * p["purchase_price"] for p in products))
    print("Selling value:", sum(p["quantity"] * p["selling_price"] for p in products))
    if products:
        for label, pick in [("Highest priced", max), ("Lowest priced", min)]:
            print(f"{label}:", pick(products, key=lambda p: p["selling_price"])["product_name"])
    print("\nLow stock"); stock_service.low()
    print("\nOut of stock"); stock_service.out()

def suppliers():
    spent = totals(db["purchases"], "supplier_id", "total_amount")
    print("Total suppliers:", len(db["suppliers"]))
    table([{"supplier": s["supplier_name"],
            "products": ", ".join(p["product_name"] for p in db["products"] if p["supplier_id"] == s["supplier_id"]),
            "purchases": spent.get(s["supplier_id"], 0)} for s in db["suppliers"]])
    if spent:
        print("Highest purchase value:", find("suppliers", max(spent, key=spent.get))["supplier_name"])

def sales():
    sold = totals(db["sale_items"], "product_id", "quantity")
    print("Transactions:", len(db["sales"]))
    print("Revenue:", sum(s["total_amount"] for s in db["sales"]))
    print("Products sold:", sum(sold.values()))
    if sold:
        print("Best seller:", find("products", max(sold, key=sold.get))["product_name"])
        top = max(db["sales"], key=lambda s: s["total_amount"])
        print("Highest sale: #", top["sale_id"], "Rs.", top["total_amount"])
        table([{"date": d, "total": t} for d, t in totals(db["sales"], "sale_date", "total_amount").items()])

def purchases():
    print("Transactions:", len(db["purchases"]))
    print("Expenditure:", sum(p["total_amount"] for p in db["purchases"]))
    if db["purchase_items"]:
        ids = [i["product_id"] for i in db["purchase_items"]]
        print("Most frequently purchased:", find("products", max(set(ids), key=ids.count))["product_name"])
        table([{"supplier": find("suppliers", k)["supplier_name"], "total": v}
               for k, v in totals(db["purchases"], "supplier_id", "total_amount").items()])

def analytics():
    menu("REPORTS", [("Inventory", inventory), ("Supplier", suppliers), ("Sales", sales), ("Purchase", purchases)])
