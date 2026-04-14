import pytest


async def _register_and_get_headers(client, email="adminuser@example.com", role="admin"):
    """Helper: register a user with the given role and return auth headers."""
    resp = await client.post("/auth/register", json={
        "email": email,
        "full_name": "Admin User",
        "password": "password123",
        "role": role,
    })
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def _create_product(client, headers, overrides=None):
    """Helper: create a product and return the response JSON."""
    payload = {
        "name": "Test Product",
        "description": "A test product",
        "price": 100.0,
        "sku": "TEST-SKU-001",
        "quantity": 10,
        "category": "electronics",
    }
    if overrides:
        payload.update(overrides)
    resp = await client.post("/products", json=payload, headers=headers)
    return resp


class TestCreateProduct:

    async def test_create_product_success(self, client):
        headers = await _register_and_get_headers(client)
        resp = await _create_product(client, headers, {
            "name": "iPhone",
            "sku": "IPHONE-001",
            "price": 999.0,
            "category": "electronics",
        })
        assert resp.status_code in (200, 201)
        data = resp.json()
        assert data["name"] == "iPhone"
        assert data["sku"] == "IPHONE-001"
        assert data["price"] == 999.0
        assert "id" in data

    async def test_create_product_duplicate_sku(self, client):
        headers = await _register_and_get_headers(client, email="dup@example.com")
        await _create_product(client, headers, {"sku": "DUP-SKU"})
        resp = await _create_product(client, headers, {"sku": "DUP-SKU", "name": "Another"})
        assert resp.status_code == 400

    async def test_create_product_missing_required_fields(self, client):
        headers = await _register_and_get_headers(client, email="miss@example.com")
        resp = await client.post("/products", json={"name": "No SKU"}, headers=headers)
        assert resp.status_code == 422

    async def test_create_product_negative_price(self, client):
        headers = await _register_and_get_headers(client, email="negprice@example.com")
        resp = await _create_product(client, headers, {"price": -10, "sku": "NEG-PRICE"})
        assert resp.status_code == 422


class TestListProducts:

    async def test_list_products_paginated(self, client):
        headers = await _register_and_get_headers(client, email="listuser@example.com")

        for i in range(3):
            await _create_product(client, headers, {
                "name": f"Product {i}",
                "sku": f"LIST-SKU-{i}",
            })

        resp = await client.get("/products?page=1&limit=2", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "products" in data
        assert len(data["products"]) <= 2
        assert "pagination" in data

    async def test_list_products_filter_by_category(self, client):
        headers = await _register_and_get_headers(client, email="catuser@example.com")

        await _create_product(client, headers, {"sku": "CAT-ELEC", "category": "electronics"})
        await _create_product(client, headers, {"sku": "CAT-BOOK", "category": "books"})

        resp = await client.get("/products?category=electronics", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        for product in data["products"]:
            assert product["category"] == "electronics"

    async def test_list_products_search(self, client):
        headers = await _register_and_get_headers(client, email="srchuser@example.com")
        await _create_product(client, headers, {
            "name": "UniqueSearchableName",
            "sku": "SEARCH-001",
        })
        resp = await client.get("/products?search=UniqueSearchableName", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert any("UniqueSearchableName" in p["name"] for p in data["products"])

    async def test_list_products_no_auth(self, client):
        resp = await client.get("/products")
        assert resp.status_code in (401, 403)


class TestUpdateProduct:

    async def test_update_product_price(self, client):
        headers = await _register_and_get_headers(client, email="upduser@example.com")
        create_resp = await _create_product(client, headers, {"sku": "UPD-001", "price": 100.0})
        product_id = create_resp.json()["id"]

        resp = await client.patch(f"/products/{product_id}", json={"price": 250.0}, headers=headers)
        assert resp.status_code == 200
        assert resp.json()["price"] == 250.0

    async def test_update_product_quantity(self, client):
        headers = await _register_and_get_headers(client, email="updqty@example.com")
        create_resp = await _create_product(client, headers, {"sku": "UPD-QTY", "quantity": 5})
        product_id = create_resp.json()["id"]

        resp = await client.patch(f"/products/{product_id}", json={"quantity": 50}, headers=headers)
        assert resp.status_code == 200
        assert resp.json()["quantity"] == 50

    async def test_update_nonexistent_product(self, client):
        headers = await _register_and_get_headers(client, email="updnone@example.com")
        resp = await client.patch(
            "/products/000000000000000000000000",
            json={"price": 99.0},
            headers=headers,
        )
        assert resp.status_code == 404

    async def test_update_invalid_product_id(self, client):
        headers = await _register_and_get_headers(client, email="updinv@example.com")
        resp = await client.patch("/products/not-an-id", json={"price": 99.0}, headers=headers)
        assert resp.status_code == 400


class TestDeleteProduct:

    async def test_delete_product_success(self, client):
        headers = await _register_and_get_headers(client, email="deluser@example.com")
        create_resp = await _create_product(client, headers, {"sku": "DEL-001"})
        product_id = create_resp.json()["id"]

        resp = await client.delete(f"/products/{product_id}", headers=headers)
        assert resp.status_code == 204

    async def test_delete_nonexistent_product(self, client):
        headers = await _register_and_get_headers(client, email="delnone@example.com")
        resp = await client.delete("/products/000000000000000000000000", headers=headers)
        assert resp.status_code == 404

    async def test_delete_invalid_id(self, client):
        headers = await _register_and_get_headers(client, email="delinv@example.com")
        resp = await client.delete("/products/bad-id", headers=headers)
        assert resp.status_code == 400


class TestUnauthorizedAccess:

    async def test_list_products_no_token(self, client):
        resp = await client.get("/products")
        assert resp.status_code in (401, 403)

    async def test_create_product_no_token(self, client):
        resp = await client.post("/products", json={
            "name": "Hack",
            "price": 1.0,
            "sku": "HACK",
            "quantity": 1,
            "category": "test",
        })
        assert resp.status_code in (401, 403)

    async def test_create_product_insufficient_role(self, client):
        """Staff role should not be allowed to create products (admin only)."""
        headers = await _register_and_get_headers(
            client, email="staffuser@example.com", role="staff"
        )
        resp = await _create_product(client, headers, {"sku": "STAFF-DENY"})
        assert resp.status_code == 403

    async def test_delete_product_insufficient_role(self, client):
        """Staff should not be able to delete products."""
        admin_headers = await _register_and_get_headers(client, email="admindel@example.com")
        # Create using admin
        create_resp = await client.post("/products", json={
            "name": "Protected",
            "price": 10.0,
            "sku": "STAFF-DEL",
            "quantity": 1,
            "category": "test",
        }, headers=admin_headers)
        product_id = create_resp.json()["id"]
 
        staff_headers = await _register_and_get_headers(
            client, email="staffdel@example.com", role="staff"
        )
        resp = await client.delete(f"/products/{product_id}", headers=staff_headers)
        assert resp.status_code == 403