def order_item_schema(item) -> dict:
    return {
        "product_id": str(item["product_id"]),
        "name": item["name"],
        "sku": item["sku"],
        "price": item["price"],
        "quantity": item["quantity"],
        "subtotal": item["subtotal"],
    }

def order_schema(order) -> dict:
    return {
        "id": str(order["_id"]),
        "items": [order_item_schema(i) for i in order["items"]],
        "total": order["total"],
        "status": order["status"],
        "created_at": order.get("created_at"),
    }

def orders_schema(orders) -> list:
    return [order_schema(o) for o in orders]