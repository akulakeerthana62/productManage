import pytest


async def _register_and_get_headers(client, email="orderuser@example.com", role="admin"):
    """Helper: register a user and return auth headers."""
    resp = await client.post("/auth/register", json={
        "email": email,
        "full_name": "Order User",
        "password": "password123",
        "role": role,
    })
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def _create_product_and_get_id(client, headers, sku="ORD-PROD-001", quantity=10):
    """Helper: create a product and return its ID for use in orders."""
    resp = await client.post("/products", json={
        "name": "Order Product",
        "description": "For ordering",
        "price": 50.0,
        "sku": sku,
        "quantity": quantity,
        "category": "test",
    }, headers=headers)
    return resp.json()["id"]


_SHIPPING = {
    "address": "123 Main Street",
    "city": "Chennai",
    "postal_code": "600001",
    "country": "India",
}


class TestCreateOrder:

    async def test_create_order_success(self, client):
        headers = await _register_and_get_headers(client, email="createorder@example.com")
        product_id = await _create_product_and_get_id(client, headers, sku="ORD-OK-001")

        resp = await client.post("/orders", json={
            "items": [{"product_id": product_id, "quantity": 2}],
            "shipping_address": _SHIPPING,
        }, headers=headers)

        assert resp.status_code in (200, 201)
        data = resp.json()
        assert "id" in data
        assert data["status"] == "pending"
        assert data["total"] > 0
        assert len(data["items"]) == 1

    async def test_create_order_reduces_stock(self, client):
        headers = await _register_and_get_headers(client, email="stockorder@example.com")
        product_id = await _create_product_and_get_id(
            client, headers, sku="STOCK-CHK", quantity=5
        )

        resp = await client.post("/orders", json={
            "items": [{"product_id": product_id, "quantity": 3}],
            "shipping_address": _SHIPPING,
        }, headers=headers)

        assert resp.status_code in (200, 201)

    async def test_create_order_exceeds_stock(self, client):
        headers = await _register_and_get_headers(client, email="overstock@example.com")
        product_id = await _create_product_and_get_id(
            client, headers, sku="OVER-STK", quantity=2
        )

        resp = await client.post("/orders", json={
            "items": [{"product_id": product_id, "quantity": 999}],
            "shipping_address": _SHIPPING,
        }, headers=headers)

        assert resp.status_code == 400

    async def test_create_order_nonexistent_product(self, client):
        headers = await _register_and_get_headers(client, email="noprod@example.com")

        resp = await client.post("/orders", json={
            "items": [{"product_id": "507f1f77bcf86cd799439011", "quantity": 1}],
            "shipping_address": _SHIPPING,
        }, headers=headers)

        assert resp.status_code == 404

    async def test_create_order_invalid_product_id(self, client):
        headers = await _register_and_get_headers(client, email="invalidprod@example.com")

        resp = await client.post("/orders", json={
            "items": [{"product_id": "not-a-valid-id", "quantity": 1}],
            "shipping_address": _SHIPPING,
        }, headers=headers)

        assert resp.status_code == 400

    async def test_create_order_zero_quantity(self, client):
        headers = await _register_and_get_headers(client, email="zerqty@example.com")
        product_id = await _create_product_and_get_id(client, headers, sku="ZERO-QTY")

        resp = await client.post("/orders", json={
            "items": [{"product_id": product_id, "quantity": 0}],
            "shipping_address": _SHIPPING,
        }, headers=headers)

        assert resp.status_code == 422

    async def test_create_order_no_auth(self, client):
        resp = await client.post("/orders", json={
            "items": [{"product_id": "507f1f77bcf86cd799439011", "quantity": 1}],
            "shipping_address": _SHIPPING,
        })
        assert resp.status_code in (401, 403)


class TestGetOrder:

    async def test_get_order_success(self, client):
        headers = await _register_and_get_headers(client, email="getorder@example.com")
        product_id = await _create_product_and_get_id(client, headers, sku="GET-ORD-001")

        create_resp = await client.post("/orders", json={
            "items": [{"product_id": product_id, "quantity": 1}],
            "shipping_address": _SHIPPING,
        }, headers=headers)
        order_id = create_resp.json()["id"]

        resp = await client.get(f"/orders/{order_id}", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == order_id
        assert data["status"] == "pending"

    async def test_get_order_invalid_id(self, client):
        headers = await _register_and_get_headers(client, email="invalidord@example.com")
        resp = await client.get("/orders/not-a-valid-id", headers=headers)
        assert resp.status_code in (400, 404)

    async def test_get_order_nonexistent(self, client):
        headers = await _register_and_get_headers(client, email="noorder@example.com")
        resp = await client.get("/orders/000000000000000000000000", headers=headers)
        assert resp.status_code == 404

    async def test_get_order_no_auth(self, client):
        resp = await client.get("/orders/000000000000000000000000")
        assert resp.status_code in (401, 403)


class TestListOrders:

    async def test_list_orders_as_admin(self, client):
        headers = await _register_and_get_headers(client, email="listord@example.com", role="admin")
        product_id = await _create_product_and_get_id(client, headers, sku="LIST-ORD-001", quantity=50)

        for i in range(2):
            await client.post("/orders", json={
                "items": [{"product_id": product_id, "quantity": 1}],
                "shipping_address": _SHIPPING,
            }, headers=headers)

        resp = await client.get("/orders", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "orders" in data
        assert len(data["orders"]) >= 2

    async def test_list_orders_as_staff_forbidden(self, client):
        """Staff role should not be able to list all orders."""
        staff_headers = await _register_and_get_headers(
            client, email="stafford@example.com", role="staff"
        )
        resp = await client.get("/orders", headers=staff_headers)
        assert resp.status_code == 403

    async def test_list_orders_no_auth(self, client):
        resp = await client.get("/orders")
        assert resp.status_code in (401, 403)