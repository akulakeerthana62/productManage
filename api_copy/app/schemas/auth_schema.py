def user_schema(user) -> dict:
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "full_name": user["full_name"],
        "role": user["role"],
        "is_active": user.get("is_active", True),
        "created_at": user.get("created_at"),
    }

def users_schema(users) -> list:
    return [user_schema(u) for u in users]