"""Connects the web page to the unchanged console services."""
import builtins, io, json, os, re
from contextlib import redirect_stdout
os.system = lambda *args: 0

from services import data_service as ds, category_service as cat, supplier_service as sup
from services import product_service as prod, purchase_service as pur, sales_service as sal
from services import stock_service as stk, report_service as rep

ACTIONS = {"cat_add": cat.add, "cat_update": cat.update, "cat_delete": cat.delete,
           "sup_add": sup.add, "sup_update": sup.update, "sup_delete": sup.delete,
           "prod_add": prod.add, "prod_update": prod.update, "prod_delete": prod.delete,
           "purchase": pur.create, "sale": sal.create, "adjust": stk.adjust}
STOP = ("Invalid input", "not supplied", "Insufficient", "not found")

def run(action, answers=()):
    values, out = [str(a) for a in answers], io.StringIO()
    def typed(prompt=""):
        if not values or any(word in out.getvalue() for word in STOP):
            raise EOFError
        return values.pop(0)
    original, builtins.input = builtins.input, typed
    try:
        with redirect_stdout(out):
            action()
    except EOFError:
        pass
    finally:
        builtins.input = original
    return re.sub(r"\x1b\[[0-9;]*m", "", out.getvalue()).strip()

def state():
    db = ds.db
    return {"categories": db["categories"], "suppliers": db["suppliers"], "products": db["products"],
            "purchases": pur.rows(db["purchases"]), "sales": sal.rows(db["sales"]),
            "movements": db["stock_movements"],
            "reports": {n: run(f) for n, f in [("Inventory", rep.inventory), ("Suppliers", rep.suppliers),
                                              ("Sales", rep.sales), ("Purchases", rep.purchases)]}}

def call(action, answers="[]"):
    message = run(ACTIONS[action], json.loads(answers)) if action else ""
    return json.dumps({"message": message, "state": state()})

ds.load()
