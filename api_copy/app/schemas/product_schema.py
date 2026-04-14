from bson import ObjectId

def product_schema(product) -> dict:
    return {
        "id": str(product["_id"]),
        "name": product["name"],
        "description": product.get("description"),
        "price": product["price"],
        "quantity": product["quantity"],
        "category": product.get("category"),
        "sku": product.get("sku"),
        "status": product.get("status"),
        "created_by": str(product.get("created_by")) if product.get("created_by") else None,
        "created_at": product.get("created_at"),
        "updated_at": product.get("updated_at"),
        "is_low_stock": product["quantity"] <= product.get("low_stock_threshold", 10),
    }

def products_schema(products) -> list:
    return [product_schema(p) for p in products]