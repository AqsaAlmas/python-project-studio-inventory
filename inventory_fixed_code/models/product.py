def new_product(product_id, product_name, category_id, supplier_id, purchase_price, selling_price, quantity, reorder_level, created_at):
    return dict(product_id=product_id, product_name=product_name, category_id=category_id, supplier_id=supplier_id, purchase_price=purchase_price, selling_price=selling_price, quantity=quantity, reorder_level=reorder_level, created_at=created_at)
