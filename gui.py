"""Tkinter frontend. Uses the same services and data as main.py."""
import builtins, io, re, tkinter as tk
from contextlib import redirect_stdout
from tkinter import ttk, messagebox

from services import data_service as ds
from services import (category_service as cat, supplier_service as sup, product_service as prod,
                      purchase_service as pur, sales_service as sal, stock_service as stk,
                      report_service as rep)

PINK, PURPLE, LIGHT = "#d63384", "#7b2d8e", "#fdf0f7"

def run(action, answers=()):
    """Run a console service with form values as its input; return what it printed."""
    values, out = [str(a) for a in answers], io.StringIO()

    def fake_input(prompt=""):
        if any(x in out.getvalue() for x in ("Invalid input", "not supplied")) or not values:
            raise EOFError
        return values.pop(0)

    original, builtins.input = builtins.input, fake_input
    try:
        with redirect_stdout(out):
            action()
    except EOFError:
        pass
    finally:
        builtins.input = original
    return re.sub(r"\x1b\[[0-9;]*m", "", out.getvalue()).strip()

def options(name, label):
    return [f"{r[ds.KEYS[name]]} - {r[label]}" for r in ds.db[name]]

# tab name: (rows to show, form fields, button text, service, answers builder)
# a field is (label, None) for a text box or (label, (table, name column)) for a list
TABS = {
    "Categories": (lambda: ds.db["categories"], [("Name", None), ("Description", None)],
                   "Add Category", cat.add, lambda v: v),
    "Suppliers": (lambda: ds.db["suppliers"],
                  [(x, None) for x in ("Name", "Contact person", "Phone", "Email", "Address")],
                  "Add Supplier", sup.add, lambda v: v),
    "Products": (lambda: prod.joined(ds.db["products"]),
                 [("Name", None), ("Category", ("categories", "category_name")),
                  ("Supplier", ("suppliers", "supplier_name")), ("Purchase price", None),
                  ("Selling price", None), ("Reorder level", None), ("Opening qty", None)],
                 "Add Product", prod.add, lambda v: v),
    "Purchases": (lambda: pur.rows(ds.db["purchases"]),
                  [("Supplier", ("suppliers", "supplier_name")), ("Product", ("products", "product_name")),
                   ("Quantity", None), ("Unit cost", None)],
                  "Save Purchase", pur.create, lambda v: v + [0, "y"]),
    "Sales": (lambda: sal.rows(ds.db["sales"]),
              [("Customer", None), ("Product", ("products", "product_name")), ("Quantity", None)],
              "Save Sale", sal.create, lambda v: v + [0, "y"]),
    "Stock": (lambda: stk.stock_rows(ds.db["products"]),
              [("Product", ("products", "product_name")), ("Change (+/-)", None), ("Reason", None)],
              "Adjust Stock", stk.adjust, lambda v: v),
    "History": (lambda: ds.db["stock_movements"], [], "", None, None),
}

def build_tab(book, title, rows, fields, button, service, answers):
    frame = ttk.Frame(book, padding=10)
    book.add(frame, text=title)
    form = ttk.Frame(frame)
    form.pack(fill="x")
    widgets = []
    for i, (label, source) in enumerate(fields):
        ttk.Label(form, text=label).grid(row=i // 4 * 2, column=i % 4, sticky="w", padx=4)
        box = ttk.Combobox(form, state="readonly") if source else ttk.Entry(form)
        box.grid(row=i // 4 * 2 + 1, column=i % 4, sticky="ew", padx=4, pady=(0, 8))
        widgets.append((box, source))
    tree = ttk.Treeview(frame, show="headings")

    def refresh():
        for box, source in widgets:
            if source:
                box["values"] = options(*source)
        data = rows()
        tree.delete(*tree.get_children())
        tree["columns"] = list(data[0]) if data else []
        for col in tree["columns"]:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=100)
        for row in data:
            tree.insert("", "end", values=list(row.values()))

    def submit():
        values = [box.get().split(" - ")[0] if source else box.get().strip() for box, source in widgets]
        optional = {"Description", "Address"} if title == "Categories" else set()
        if any(not v and label not in optional for v, (label, _) in zip(values, fields)):
            return messagebox.showwarning("Missing", "Please fill all fields.")
        message = run(service, answers(values))
        messagebox.showinfo(title, message or "Done")
        if "Invalid" not in message:
            for box, source in widgets:
                box.set("") if source else box.delete(0, "end")
        refresh()

    if service:
        ttk.Button(form, text=button, command=submit).grid(row=9, column=0, sticky="w", padx=4, pady=4)
    tree.pack(fill="both", expand=True, pady=8)
    frame.refresh = refresh
    refresh()

def build_reports(book):
    frame = ttk.Frame(book, padding=10)
    book.add(frame, text="Reports")
    bar = ttk.Frame(frame)
    bar.pack(fill="x")
    text = tk.Text(frame, font=("Consolas", 10), bg=LIGHT, wrap="none")

    def show(report):
        text.delete("1.0", "end")
        text.insert("end", run(report))

    for label, report in [("Inventory", rep.inventory), ("Supplier", rep.suppliers),
                          ("Sales", rep.sales), ("Purchase", rep.purchases)]:
        ttk.Button(bar, text=label, command=lambda r=report: show(r)).pack(side="left", padx=4)
    text.pack(fill="both", expand=True, pady=8)
    frame.refresh = lambda: None

def main():
    ds.load()
    window = tk.Tk()
    window.title("Inventory Management System - Aqsa Almas")
    window.geometry("1000x600")
    style = ttk.Style(window)
    style.theme_use("clam")
    style.configure(".", background=LIGHT, font=("Segoe UI", 10))
    style.configure("TButton", background=PINK, foreground="white", padding=6)
    style.map("TButton", background=[("active", PURPLE)])
    style.configure("TNotebook.Tab", padding=(14, 6))
    style.map("TNotebook.Tab", background=[("selected", PINK)], foreground=[("selected", "white")])
    style.configure("Treeview.Heading", background=PURPLE, foreground="white")
    tk.Label(window, text="Inventory Management System", bg=PURPLE, fg="white",
             font=("Segoe UI", 18, "bold"), pady=10).pack(fill="x")
    book = ttk.Notebook(window)
    book.pack(fill="both", expand=True)
    for title, parts in TABS.items():
        build_tab(book, title, *parts)
    build_reports(book)
    book.bind("<<NotebookTabChanged>>", lambda e: book.nametowidget(book.select()).refresh())
    window.mainloop()

if __name__ == "__main__":
    main()
