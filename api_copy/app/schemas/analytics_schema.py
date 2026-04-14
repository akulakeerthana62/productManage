def product_status_schema(stat) -> dict:
    return {
        "status": stat["_id"],
        "count": stat["count"],
        "total_value": stat["total_value"],
    }

def dashboard_schema(data) -> dict:
    return {
        "products_by_status": [product_status_schema(s) for s in data.get("products_by_status", [])],
        "low_stock_count": data.get("low_stock_count", 0),
        "out_of_stock": data.get("out_of_stock", 0),
        "inventory": data.get("inventory", {}),
    }

def daily_sales_schema(sale) -> dict:
    return {
        "date": sale["date"],
        "revenue": sale["revenue"],
        "orders": sale["orders"],
        "avg_order_value": sale["avg_order_value"],
    }

def top_product_schema(product) -> dict:
    return {
        "product_id": str(product["_id"]),
        "product_name": product["product_name"],
        "total_sold": product["total_sold"],
        "revenue": product["revenue"],
    }

def category_schema(cat) -> dict:
    return {
        "category": cat["_id"],
        "revenue": cat["revenue"],
        "units_sold": cat["units_sold"],
    }

def sales_analytics_schema(data) -> dict:
    return {
        "period_days": data["period_days"],
        "daily_sales": [daily_sales_schema(d) for d in data.get("daily_sales", [])],
        "top_products": [top_product_schema(p) for p in data.get("top_products", [])],
        "category_performance": [category_schema(c) for c in data.get("category_performance", [])],
    }