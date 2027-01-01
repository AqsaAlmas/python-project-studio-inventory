PRAGMA foreign_keys = ON;
CREATE TABLE categories(category_id INTEGER PRIMARY KEY, category_name TEXT NOT NULL UNIQUE, description TEXT);
CREATE TABLE suppliers(supplier_id INTEGER PRIMARY KEY, supplier_name TEXT NOT NULL, contact_person TEXT, phone TEXT, email TEXT, address TEXT);
CREATE TABLE products(product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL,
 category_id INTEGER NOT NULL REFERENCES categories, supplier_id INTEGER NOT NULL REFERENCES suppliers,
 purchase_price REAL NOT NULL CHECK(purchase_price>=0), selling_price REAL NOT NULL CHECK(selling_price>=0),
 quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity>=0), reorder_level INTEGER NOT NULL DEFAULT 5 CHECK(reorder_level>=0),
 created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE purchases(purchase_id INTEGER PRIMARY KEY, supplier_id INTEGER NOT NULL REFERENCES suppliers, purchase_date TEXT NOT NULL, total_amount REAL NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'CONFIRMED');
CREATE TABLE purchase_items(purchase_item_id INTEGER PRIMARY KEY, purchase_id INTEGER NOT NULL REFERENCES purchases, product_id INTEGER NOT NULL REFERENCES products, quantity INTEGER NOT NULL CHECK(quantity>0), unit_cost REAL NOT NULL, subtotal REAL NOT NULL);
CREATE TABLE sales(sale_id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL, sale_date TEXT NOT NULL, total_amount REAL NOT NULL DEFAULT 0);
CREATE TABLE sale_items(sale_item_id INTEGER PRIMARY KEY, sale_id INTEGER NOT NULL REFERENCES sales, product_id INTEGER NOT NULL REFERENCES products, quantity INTEGER NOT NULL CHECK(quantity>0), unit_price REAL NOT NULL, subtotal REAL NOT NULL);
CREATE TABLE stock_movements(movement_id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products, movement_type TEXT NOT NULL CHECK(movement_type IN('IN','OUT','ADJUSTMENT')), quantity INTEGER NOT NULL, reference_id INTEGER, movement_date TEXT NOT NULL, reason TEXT);

CREATE VIEW IF NOT EXISTS product_details AS
SELECT p.product_id, p.product_name, c.category_name, s.supplier_name, p.purchase_price, p.selling_price, p.quantity
FROM products p JOIN categories c USING(category_id) JOIN suppliers s USING(supplier_id);
CREATE VIEW IF NOT EXISTS sale_details AS
SELECT s.sale_id, s.customer_name, s.sale_date, p.product_name, i.quantity, i.unit_price, i.subtotal
FROM sales s JOIN sale_items i USING(sale_id) JOIN products p USING(product_id);
