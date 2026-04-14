from fastapi import HTTPException
from datetime import datetime
from bson import ObjectId
from pymongo.errors import PyMongoError

from app.database import get_database
from app.models.order import OrderStatus
from app.schemas.order_schema import order_schema, orders_schema


async def create_order_service(order_data, current_user):
    db = get_database()

    try:
        order_items = []
        total = 0

        for item in order_data.items:
            try:
                product_oid = ObjectId(item.product_id)
            except Exception:
                raise HTTPException(status_code=400, detail=f"Invalid product ID: {item.product_id}")

            product = await db.products.find_one({"_id": product_oid})

            if not product:
                raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")

            if product["quantity"] < item.quantity:
                raise HTTPException(status_code=400, detail=f"Insufficient stock for {product['name']}. "f"Available: {product['quantity']}, Requested: {item.quantity}")

            await db.products.update_one(
                {"_id": product_oid},
                {"$inc": {"quantity": -item.quantity}}
            )

            item_total = product["price"] * item.quantity

            order_items.append({
                "product_id": product["_id"],
                "name": product["name"],
                "sku": product["sku"],
                "price": product["price"],
                "quantity": item.quantity,
                "subtotal": item_total
            })

            total += item_total

        order_doc = {
            "items": order_items,
            "subtotal": total,
            "tax": round(total * 0.1, 2),
            "total": round(total * 1.1, 2),
            "status": OrderStatus.PENDING,
            "customer_id": ObjectId(current_user["_id"]),
            "customer_email": current_user["email"],
            "shipping_address": order_data.shipping_address.model_dump(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        result = await db.orders.insert_one(order_doc)
        order_doc["_id"] = result.inserted_id

        return order_schema(order_doc)  

    except HTTPException:
        raise
    except PyMongoError as e:
        raise HTTPException(status_code=500, detail="Database error while creating order")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Order creation failed: {str(e)}")

async def list_orders_service():
    db = get_database()

    try:
        orders = [o async for o in db.orders.find().sort("created_at", -1).limit(100)]
        return {"orders": orders_schema(orders)}  

    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error while fetching orders")


async def get_order_service(order_id: str):
    db = get_database()

    try:
        oid = ObjectId(order_id)
        order = await db.orders.find_one({"_id": oid})
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return order_schema(order)

    except HTTPException:
        raise
    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error while fetching order")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid order ID")