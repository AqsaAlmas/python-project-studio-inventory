def new_purchase(purchase_id, supplier_id, purchase_date, total_amount, status):
    return dict(purchase_id=purchase_id, supplier_id=supplier_id, purchase_date=purchase_date, total_amount=total_amount, status=status)
