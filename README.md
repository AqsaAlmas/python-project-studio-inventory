# Inventory Management System

[![Live Preview](https://img.shields.io/badge/Live%20Preview-Open%20POS%20Dashboard-c2266f?style=for-the-badge)](https://aqsaalmas.github.io/python-project-studio-inventory/)

## Web POS Dashboard
`web/index.html` runs the same Python services in the browser with Pyodide. It needs internet.
Changes made in the live preview stay in that browser only; they do not change the repository files.

- **Deploy:** in GitHub open Settings > Pages and set Source to **GitHub Actions**, then push to `main`.
- **Run locally:** `python -m http.server`, then open `http://localhost:8000/web/`

## Project Overview
A menu-driven inventory system for a retail store, built in Python.
Data is saved in JSON files and copied to an SQLite database (`data/inventory.db`).

## System Features 
- **Categories:** add, view, search, update; delete only if no products.
- **Suppliers:** add, view, search, update; delete only if unreferenced.
- **Products:** add, view, search, update, delete (blocked when history exists).
- **Purchases:** multiple items, totals, confirmation, stock IN, history.
- **Sales:** multiple items, stock check, confirmation, stock OUT, receipt.
- **Stock:** current, low, out of stock, adjustment with reason, history.
- **Reports:** joined reports, inventory, supplier, sales and purchase analytics.

## Database Design
JSON files mirrored to SQLite. ![ER Diagram](database_design/inventory_erd.png)

### Fields
- **categories:** category_id, category_name, description
- **suppliers:** supplier_id, supplier_name, contact_person, phone, email, address
- **products:** product_id, product_name, category_id, supplier_id, purchase_price, selling_price, quantity, reorder_level, created_at
- **purchases:** purchase_id, supplier_id, purchase_date, total_amount, status
- **purchase_items:** purchase_item_id, purchase_id, product_id, quantity, unit_cost, subtotal
- **sales:** sale_id, customer_name, sale_date, total_amount
- **sale_items:** sale_item_id, sale_id, product_id, quantity, unit_price, subtotal
- **stock_movements:** movement_id, product_id, movement_type, quantity, reference_id, movement_date, reason

### Keys
| Table | Primary key | Foreign keys |
|---|---|---|
| categories | category_id | - |
| suppliers | supplier_id | - |
| products | product_id | category_id, supplier_id |
| purchases | purchase_id | supplier_id |
| purchase_items | purchase_item_id | purchase_id, product_id |
| sales | sale_id | - |
| sale_items | sale_item_id | sale_id, product_id |
| stock_movements | movement_id | product_id |

All relationships are one-to-many. Purchases and products, and sales and products, are many-to-many through the item tables.

## Join Operations
Example (product with category and supplier):
```sql
SELECT p.product_id, p.product_name, c.category_name, s.supplier_name,
       p.purchase_price, p.selling_price, p.quantity
FROM products p
JOIN categories c ON c.category_id = p.category_id
JOIN suppliers s ON s.supplier_id = p.supplier_id;
```
In Python the same join is done by matching IDs across lists of dictionaries (`joined()` in `services/product_service.py`).

## Filtering and Sorting 
**Filters:** category, supplier, price range, in stock, low stock, out of stock, transactions (date, product, supplier, type), purchase date, sale date.
**Sorting:** name, selling price, quantity, purchase price, purchase date, sale date, sale total (ascending or descending).
Example: menu 8 -> price range, minimum 1000, maximum 10000 shows matching products from highest to lowest price.

## Python Concepts Used
Lists, dictionaries, functions, loops, conditions, exception handling, JSON file handling, `sorted()`.

## Project Structure
- `main.py`: main menu
- `models/`: record definitions
- `services/`: business logic, storage and reports
- `data/`: JSON files and SQLite copy
- `database_design/`: ER diagram and schema
- `screenshots/`: application screenshots

## Installation and Execution
Python 3.8 or newer. No extra packages. Run: `python main.py`

## Sample Input and Output
| Operation | Input | Output |
|---|---|---|
| Add category | name `Toys` | `Category added.` |
| Oversell | quantity 9999 | `Insufficient stock. Available: ...` |
| Delete used category | ID 1 | `Cannot delete: category has products.` |

## Screenshots
To be added from the running application.

## Testing and Test Results
| Test case | Expected | Actual | Pass/Fail |
|---|---|---|---|
| Sell more than stock | Blocked | Blocked | Pass |
| Delete used category, supplier or product | Blocked | Blocked | Pass |
| Category and supplier add, update, delete | Saved | Saved | Pass |
| Product add, search, update | Saved | Saved | Pass |
| Invalid and negative input | Asked again | Asked again | Pass |
| Purchase | Saved, stock increased | Saved, stock increased | Pass |
| Sale | Receipt shown | Receipt shown | Pass |
| Stock adjustment and history | Quantity updated | Quantity updated | Pass |
| Relationship reports, filters, sorting, analytics | Run without errors | Run without errors | Pass |
| Corrupted or missing referenced file | Program stops with message, data not overwritten | Program stops with message, data not overwritten | Pass |
| All data files missing | Created automatically | Created automatically | Pass |

## Automated Tests
Run: `python -m unittest discover tests`

## Limitations and Future Improvements
Single user, console only, no login. Future: GUI and direct SQL queries.

## Author
Aqsa Almas | GitHub: AqsaAlmas | aqsaalmas24@gmail.com
