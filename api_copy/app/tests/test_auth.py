import pytest


async def _register_and_get_headers(client):
    resp = await client.post("/auth/register", json={
        "email": "testuser@example.com",
        "full_name": "Test User",
        "password": "password123",
        "role": "admin",
    })
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


class TestRegister:

    async def test_register_success(self, client):
        resp = await client.post("/auth/register", json={
            "email": "newuser@example.com",
            "full_name": "New User",
            "password": "password123",
            "role": "admin",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == "newuser@example.com"

    async def test_register_duplicate_email(self, client):
        payload = {
            "email": "duplicate@example.com",
            "full_name": "Dup User",
            "password": "password123",
            "role": "staff",
        }
        await client.post("/auth/register", json=payload)
        resp = await client.post("/auth/register", json=payload)
        assert resp.status_code == 400

    async def test_register_invalid_email(self, client):
        resp = await client.post("/auth/register", json={
            "email": "not-an-email",
            "full_name": "Bad Email",
            "password": "password123",
            "role": "staff",
        })
        assert resp.status_code == 422

    async def test_register_short_password(self, client):
        resp = await client.post("/auth/register", json={
            "email": "shortpass@example.com",
            "full_name": "Short Pass",
            "password": "abc",
            "role": "staff",
        })
        assert resp.status_code == 422


class TestLogin:

    async def test_login_success(self, client):
        await client.post("/auth/register", json={
            "email": "loginuser@example.com",
            "full_name": "Login User",
            "password": "password123",
            "role": "staff",
        })
        resp = await client.post("/auth/login", json={
            "email": "loginuser@example.com",
            "password": "password123",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    async def test_login_wrong_password(self, client):
        await client.post("/auth/register", json={
            "email": "wrongpass@example.com",
            "full_name": "Wrong Pass",
            "password": "password123",
            "role": "staff",
        })
        resp = await client.post("/auth/login", json={
            "email": "wrongpass@example.com",
            "password": "wrongpassword",
        })
        assert resp.status_code == 401

    async def test_login_nonexistent_user(self, client):
        resp = await client.post("/auth/login", json={
            "email": "ghost@example.com",
            "password": "password123",
        })
        assert resp.status_code == 401


class TestGetMe:

    async def test_get_me_success(self, client):
        headers = await _register_and_get_headers(client)
        resp = await client.get("/auth/me", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == "testuser@example.com"
        assert data["full_name"] == "Test User"
        assert "id" in data

    async def test_get_me_no_token(self, client):
        resp = await client.get("/auth/me")
        assert resp.status_code in (401, 403)

    async def test_get_me_invalid_token(self, client):
        resp = await client.get("/auth/me", headers={"Authorization": "Bearer invalidtoken"})
        assert resp.status_code == 401