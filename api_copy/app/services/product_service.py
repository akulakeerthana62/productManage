from fastapi import HTTPException
from datetime import datetime
from bson import ObjectId
from pymongo.errors import PyMongoError
from bson.errors import InvalidId
from app.database import get_database
from app.schemas.product_schema import product_schema, products_schema


async def list_products_service(
    page, limit, status, category, min_price, max_price,
    in_stock, low_stock, search, sort_by, sort_order
):
    db = get_database()

    if page <= 0 or limit <= 0:
        raise HTTPException(status_code=400, detail="Page and limit must be greater than 0")
    try:
        query = {}

        if status:
            query["status"] = status
        if category:
            query["category"] = category
        if min_price is not None or max_price is not None:
            query["price"] = {}
            if min_price is not None:
                query["price"]["$gte"] = min_price
            if max_price is not None:
                query["price"]["$lte"] = max_price
        if in_stock is not None:
            query["quantity"] = {"$gt": 0} if in_stock else 0
        if low_stock:
            query["$expr"] = {"$lte": ["$quantity", "$low_stock_threshold"]}
        if search:
            query["$or"] = [
                {"name": {"$regex": search, "$options": "i"}},
                {"description": {"$regex": search, "$options": "i"}},
                {"sku": {"$regex": search, "$options": "i"}},
                {"tags": {"$in": [search]}}
            ]

        skip = (page - 1) * limit
        sort_direction = 1 if sort_order == "asc" else -1

        cursor = db.products.find(query)\
            .sort(sort_by, sort_direction)\
            .skip(skip)\
            .limit(limit)

        products = [p async for p in cursor]
        total = await db.products.count_documents(query)

        return {
            "products": products_schema(products),
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit
            }
        }

    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error while fetching products")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch products: {str(e)}")

async def create_product_service(data, current_user):
    db = get_database()

    try:
        existing = await db.products.find_one({"sku": data.sku})
        if existing:
            raise HTTPException(status_code=400, detail="SKU already exists")

        product = data.model_dump()
        product["created_by"] = str(current_user["_id"])
        product["created_at"] = datetime.utcnow()
        product["updated_at"] = datetime.utcnow()

        result = await db.products.insert_one(product)
        product["_id"] = result.inserted_id

        return product_schema(product)

    except HTTPException:
        raise
    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error while creating product")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Product creation failed: {str(e)}")


async def update_product_service(product_id: str, data):
    db = get_database()

    try:
        oid = ObjectId(product_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid product ID")
    try:
        update_data = {
            k: v for k, v in data.model_dump().items() if v is not None
        }

        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")

        update_data["updated_at"] = datetime.utcnow()

        result = await db.products.find_one_and_update(
            {"_id": oid},
            {"$set": update_data},
            return_document=True
        )

        if not result:
            raise HTTPException(status_code=404, detail="Product not found")
        return product_schema(result)
    except HTTPException:
        raise
    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error while updating product")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Product update failed: {str(e)}")


async def delete_product_service(product_id: str):
    db = get_database()

    try:
        oid = ObjectId(product_id)

        result = await db.products.delete_one({"_id": oid})

        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Product not found")

        return {"message": "Product deleted successfully"}

    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid product ID")
    except HTTPException:
        raise
    except PyMongoError:
        raise HTTPException(status_code=500, detail="Database error while deleting product")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Product deletion failed: {str(e)}")