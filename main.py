from services.data_service import load, ask, PINK, GREEN, RESET
from services import (category_service, supplier_service, product_service,
                      purchase_service, sales_service, stock_service, report_service)

MENU = [("Category Management", category_service.show), ("Supplier Management", supplier_service.show),
        ("Product Management", product_service.show), ("Purchase Management", purchase_service.show),
        ("Sales Management", sales_service.show), ("Stock Management", stock_service.show),
        ("Product Relationship Reports", report_service.relationships),
        ("Filtering and Sorting", report_service.filtering),
        ("Inventory Reports and Analytics", report_service.analytics)]

def main():
    load()
    while True:
        print(f"\n{PINK}===== INVENTORY MANAGEMENT SYSTEM ====={RESET}")
        for number, (label, _) in enumerate(MENU, 1):
            print(f"{GREEN}{number}.{RESET} {label}")
        print("10. Exit")
        choice = ask("Choice", int, 1)
        if choice == 10:
            break
        if choice <= len(MENU):
            MENU[choice - 1][1]()
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
