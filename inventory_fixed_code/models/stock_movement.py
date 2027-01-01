def new_stock_movement(movement_id, product_id, movement_type, quantity, reference_id, movement_date, reason):
    return dict(movement_id=movement_id, product_id=product_id, movement_type=movement_type, quantity=quantity, reference_id=reference_id, movement_date=movement_date, reason=reason)
