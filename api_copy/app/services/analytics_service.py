from datetime import datetime, timedelta
from fastapi import HTTPException
from pymongo.errors import PyMongoError
from app.database import get_database
from app.schemas.analytics_schema import (dashboard_schema, sales_analytics_schema)


async def get_dashboard_stats_service():
    db = get_database()

    try:
        products_by_status = await db.products.aggregate([
            {
                "$group": {
                    "_id": "$status",
                    "count": {"$sum": 1},
                    "total_value": {
                        "$sum": {"$multiply": ["$price", "$quantity"]}
                    }
                }
            },
            {"$sort": {"count": -1}}
        ]).to_list(None)

        low_stock_count = await db.products.count_documents({
            "$expr": {"$lte": ["$quantity", "$low_stock_threshold"]},
            "quantity": {"$gt": 0}
        })

        out_of_stock = await db.products.count_documents({
            "quantity": 0
        })

        inventory_value = await db.products.aggregate([
            {
                "$group": {
                    "_id": None,
                    "total_retail": {
                        "$sum": {"$multiply": ["$price", "$quantity"]}
                    },
                    "total_cost": {
                        "$sum": {
                            "$multiply": [
                                {"$ifNull": ["$cost", 0]},
                                "$quantity"
                            ]
                        }
                    },
                    "total_products": {"$sum": 1},
                    "total_units": {"$sum": "$quantity"}
                }
            }
        ]).to_list(1)

        return dashboard_schema({
            "products_by_status": products_by_status,
            "low_stock_count": low_stock_count,
            "out_of_stock": out_of_stock,
            "inventory": inventory_value[0] if inventory_value else {}
        })

    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error while fetching dashboard stats")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dashboard analytics failed: {str(e)}")


async def get_sales_analytics_service(days: int):
    db = get_database()

    if days <= 0:
        raise HTTPException(status_code=400, detail="Days must be greater than 0")

    start_date = datetime.utcnow() - timedelta(days=days)

    try:
        daily_sales = await db.orders.aggregate([
            {
                "$match": {
                    "created_at": {"$gte": start_date, "$ne": None},
                    "status": {"$in": ["completed", "shipped", "delivered", "pending"]}
                }
            },
            {
                "$group": {
                    "_id": {
                        "year": {"$year": "$created_at"},
                        "month": {"$month": "$created_at"},
                        "day": {"$dayOfMonth": "$created_at"}
                    },
                    "revenue": {"$sum": "$total"},
                    "orders": {"$sum": 1},
                    "avg_order_value": {"$avg": "$total"}
                }
            },
            {"$sort": {"_id.year": 1, "_id.month": 1, "_id.day": 1}},
            {
                "$project": {
                    "_id": 0,
                    "date": {
                        "$dateFromParts": {
                            "year": "$_id.year",
                            "month": "$_id.month",
                            "day": "$_id.day"
                        }
                    },
                    "revenue": 1,
                    "orders": 1,
                    "avg_order_value": 1
                }
            }
        ]).to_list(None)

        top_products = await db.orders.aggregate([
            {"$match": {"created_at": {"$gte": start_date}}},
            {"$unwind": "$items"},
            {
                "$group": {
                    "_id": "$items.product_id",
                    "product_name": {"$first": "$items.name"},
                    "total_sold": {"$sum": "$items.quantity"},
                    "revenue": {
                        "$sum": {
                            "$multiply": ["$items.price", "$items.quantity"]
                        }
                    }
                }
            },
            {"$sort": {"total_sold": -1}},
            {"$limit": 10}
        ]).to_list(None)

        category_stats = await db.orders.aggregate([
            {"$match": {"created_at": {"$gte": start_date}}},
            {"$unwind": "$items"},
            {
                "$lookup": {
                    "from": "products",
                    "localField": "items.product_id",
                    "foreignField": "_id",
                    "as": "product"
                }
            },
            {"$unwind": "$product"},
            {
                "$group": {
                    "_id": "$product.category",
                    "revenue": {
                        "$sum": {
                            "$multiply": ["$items.price", "$items.quantity"]
                        }
                    },
                    "units_sold": {"$sum": "$items.quantity"}
                }
            },
            {"$sort": {"revenue": -1}}
        ]).to_list(None)

        return sales_analytics_schema({
            "period_days": days,
            "daily_sales": daily_sales,
            "top_products": top_products,
            "category_performance": category_stats
        })

    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error while fetching sales analytics")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sales analytics failed: {str(e)}")