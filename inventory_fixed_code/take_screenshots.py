"""Runs the application on this computer and saves real screenshots of it."""
import builtins, os, shutil, sys, tempfile, time
from pathlib import Path
from PIL import ImageGrab

ROOT = Path(__file__).resolve().parent
SHOTS = ROOT / "screenshots"
work = Path(tempfile.mkdtemp()) / "app"  # copy, so your saved data is not changed
shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", "screenshots"))
sys.path.insert(0, str(work))

import main
from services import data_service as ds
from services import (category_service as cat, supplier_service as sup, product_service as prod,
                      purchase_service as pur, sales_service as sal, stock_service as stk,
                      report_service as rep)

answers = []

def typed(prompt=""):
    if not answers:
        raise EOFError
    value = str(answers.pop(0))
    print(prompt + value)
    return value

builtins.input = typed

def shot(name, title, inputs, *actions):
    os.system("cls" if os.name == "nt" else "clear")
    print(f"{ds.PINK}=== {title} ==={ds.RESET}")
    answers[:] = inputs
    for action in actions:
        try:
            action()
        except EOFError:
            pass
    time.sleep(1.5)
    ImageGrab.grab().save(SHOTS / f"{name}.png")
    captured.append((name, title))

def show_json():
    text = (ds.DATA / "products.json").read_text(encoding="utf-8")
    print("data/products.json")
    print("\n".join(text.splitlines()[:24]))

SHOTS.mkdir(exist_ok=True)
captured = []
ds.load()
shot("01_main_menu", "Main Menu", [], main.main)
shot("02_categories", "Category creation and listing", ["Toys", "Kids toys"], cat.add, cat.view)
shot("03_suppliers", "Supplier creation and listing",
     ["Sample Toy House", "Usman", "0300-0000004", "toys@example.com", "Sahiwal"], sup.add, sup.view)
shot("04_products", "Product creation and listing", ["Toy Car", 4, 4, 200, 350, 5, 20], prod.add, prod.view)
shot("05_product_details", "Product with category and supplier names", ["Toy Car"], prod.search)
shot("06_purchase", "Purchase creation", [4, 8, 10, 200, 0, "y"], pur.create)
shot("07_purchase_history", "Purchase history", [], pur.view)
shot("08_sale_receipt", "Sale and receipt", ["Hina", 8, 2, 0, "y"], sal.create)
shot("09_stock", "Stock change and movement history", [8, -1, "Damaged item", 8], stk.adjust, stk.history)
shot("10_product_join", "Product + Category + Supplier", [], lambda: ds.table(prod.joined(ds.db["products"])))
shot("11_purchase_join", "Purchase join", [], pur.view)
shot("12_sales_join", "Sales join", [], sal.view)
shot("13_filter", "Filter: price 1000 to 10000", [1000, 10000], rep.price_range)
shot("14_sort", "Sort by selling price (high to low)", [2],
     lambda: rep.sorter("products", "selling_price", prod.joined))
shot("15_inventory_report", "Inventory report", [], rep.inventory)
shot("16_sales_report", "Sales report", [], rep.sales)
shot("17_json_data", "Saved JSON records", [], show_json)

readme = ROOT / "README.md"
head, rest = readme.read_text(encoding="utf-8").split("## Screenshots", 1)
tail = rest[rest.index("\n## "):]
images = "\n".join(f"### {title}\n![{title}](screenshots/{name}.png)\n" for name, title in captured)
readme.write_text(f"{head}## Screenshots\n{images}{tail}", encoding="utf-8")
print(f"\nDone: {len(captured)} screenshots saved in the screenshots folder.")
