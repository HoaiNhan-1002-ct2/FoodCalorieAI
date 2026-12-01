import os
import io
from uuid import uuid4
from datetime import datetime, timedelta, timezone, date

import pytest
import jwt
from PIL import Image
from sqlalchemy import text

# Isolate database before importing backend.
os.environ["DB_NAME"] = "foodcalorieai_test"

from backend.core.database import engine, SessionLocal
from backend.core.security import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    hash_password,
)
from backend.models.user import User
from backend.models.analysis import AnalysisHistory, AnalysisFood
from backend.main import app
from fastapi.testclient import TestClient
import backend.routers.profile as profile_router


PASSWORD = "FoodTest@2026"
NEW_PASSWORD = "FoodTest@2027"
TODAY = date.today().isoformat()

GOAL = {
    "daily_calories": 2000,
    "daily_protein": 100,
    "daily_carbs": 250,
    "daily_fat": 65,
}

MEAL = {
    "meal_date": TODAY,
    "meal_type": "lunch",
    "notes": "Automated API test",
    "foods": [
        {"food_name": "rice", "grams": 180},
        {"food_name": "fried chicken", "grams": 150},
    ],
}


@pytest.fixture(scope="session", autouse=True)
def verify_database():
    assert engine.url.database == "foodcalorieai_test"

    with engine.connect() as conn:
        actual = conn.execute(
            text("SELECT DATABASE()")
        ).scalar()

        assert actual == "foodcalorieai_test"

    print("\nIsolated test database: OK")


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        profile_router, "AVATAR_DIR", tmp_path
    )

    with TestClient(app) as c:
        yield c


def assert_status(response, expected):
    assert response.status_code == expected, (
        f"Expected HTTP {expected}, "
        f"received HTTP {response.status_code}: "
        f"{response.text[:500]}"
    )
    return response.json()


def register(client, **extra):
    payload = {
        "full_name": "Automated Test User",
        "email": f"test-{uuid4().hex}@example.com",
        "password": PASSWORD,
        **extra,
    }

    result = assert_status(
        client.post("/api/auth/register", json=payload),
        201,
    )

    return result


def login(client, email, password=PASSWORD):
    return client.post(
        "/api/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )


def auth_headers(client, email, password=PASSWORD):
    result = assert_status(
        login(client, email, password), 200
    )

    return {
        "Authorization": f"Bearer {result['access_token']}"
    }


@pytest.fixture
def account(client):
    user = register(client)
    headers = auth_headers(client, user["email"])
    return user, headers


@pytest.fixture
def admin(client):
    email = f"admin-{uuid4().hex}@example.com"

    with SessionLocal() as db:
        user = User(
            full_name="Automated Test Admin",
            email=email,
            password_hash=hash_password(PASSWORD),
            role="admin",
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        user_id = user.id

    return user_id, auth_headers(client, email)


@pytest.fixture
def diary(client, account):
    user, headers = account

    result = assert_status(
        client.post(
            "/api/diary",
            json=MEAL,
            headers=headers,
        ),
        201,
    )

    return result


@pytest.fixture
def analysis(account):
    user, headers = account

    with SessionLocal() as db:
        item = AnalysisHistory(
            user_id=user["id"],
            user_sequence=1,
            total_detected=1,
            total_estimated_grams=100,
            weight_source="ai",
            nutrition_status="calculated",
            total_calories=129,
            total_protein=2.67,
            total_carbs=28,
            total_fat=0.28,
        )

        item.foods.append(
            AnalysisFood(
                food_name="rice",
                confidence=0.95,
                estimated_grams=100,
                calories=129,
                protein=2.67,
                carbs=28,
                fat=0.28,
            )
        )

        db.add(item)
        db.flush()

        db.execute(
            text("""
                INSERT INTO analysis_sequence_counters
                    (user_id, last_sequence)
                VALUES (:uid, 1)
            """),
            {"uid": user["id"]},
        )

        db.commit()
        db.refresh(item)

        return item.id, item.foods[0].id


# ==========================================
# AUTHENTICATION
# ==========================================

def test_auth_register(client):
    user = register(client)
    assert user["role"] == "user"
    assert user["is_active"] is True
    assert "password_hash" not in user
    assert "password" not in user


def test_auth_duplicate_email(client, account):
    user, _ = account

    assert_status(
        client.post(
            "/api/auth/register",
            json={
                "full_name": "Duplicate User",
                "email": user["email"],
                "password": PASSWORD,
            },
        ),
        409,
    )


@pytest.mark.parametrize("field,value", [
    ("email", "invalid-email"),
    ("password", "123"),
    ("full_name", "A"),
])
def test_auth_invalid_register(client, field, value):
    payload = {
        "full_name": "Test User",
        "email": f"{uuid4().hex}@example.com",
        "password": PASSWORD,
    }

    payload[field] = value

    assert_status(
        client.post("/api/auth/register", json=payload),
        422,
    )


def test_auth_login(client, account):
    user, _ = account

    result = assert_status(
        login(client, user["email"]), 200
    )

    assert result["access_token"]
    assert result["user"]["id"] == user["id"]


def test_auth_wrong_password(client, account):
    user, _ = account

    assert_status(
        login(client, user["email"], "WrongPassword"),
        401,
    )


def test_auth_unknown_email(client):
    assert_status(
        login(client, f"{uuid4().hex}@example.com"),
        401,
    )


def test_auth_password_is_hashed(account):
    user, _ = account

    with SessionLocal() as db:
        stored = db.get(User, user["id"])
        assert stored.password_hash != PASSWORD
        assert len(stored.password_hash) > 20


def test_auth_cannot_register_as_admin(client):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "Privilege Test",
            "email": f"{uuid4().hex}@example.com",
            "password": PASSWORD,
            "role": "admin",
        },
    )

    if response.status_code == 201:
        assert response.json()["role"] == "user"
    else:
        assert response.status_code == 422


# ==========================================
# TOKEN AND AUTHORIZATION
# ==========================================

@pytest.mark.parametrize("path", [
    "/api/auth/me",
    "/api/auth/me/avatar",
    "/api/auth/me/statistics",
    "/api/history",
    "/api/diary?meal_date=" + TODAY,
    "/api/diary/summary?meal_date=" + TODAY,
    "/api/goals",
    "/api/goals/progress",
    "/api/foods/search",
    "/api/admin/users",
    "/api/admin/dashboard",
    "/api/admin/goals",
])
def test_security_missing_token(client, path):
    assert_status(client.get(path), 401)


def test_security_invalid_token(client):
    assert_status(
        client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalid"},
        ),
        401,
    )


@pytest.mark.parametrize("token_type,expired", [
    ("access", True),
    ("refresh", False),
])
def test_security_invalid_token_claims(
    client, account, token_type, expired
):
    user, _ = account
    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": str(user["id"]),
            "iat": now - timedelta(hours=2),
            "exp": now + timedelta(
                minutes=-10 if expired else 10
            ),
            "type": token_type,
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    assert_status(
        client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        ),
        401,
    )


@pytest.mark.parametrize("path", [
    "/api/admin/users",
    "/api/admin/dashboard",
    "/api/admin/goals",
    "/api/admin/users/1",
    "/api/admin/users/1/statistics",
    "/api/admin/goals/1",
])
def test_security_user_cannot_access_admin(
    client, account, path
):
    _, headers = account

    assert_status(
        client.get(path, headers=headers), 403
    )


def test_security_user_cannot_lock_account(
    client, account
):
    user, headers = account

    assert_status(
        client.patch(
            f"/api/admin/users/{user['id']}/status",
            json={"is_active": False},
            headers=headers,
        ),
        403,
    )


# ==========================================
# PROFILE
# ==========================================

def test_profile_get_me(client, account):
    user, headers = account

    result = assert_status(
        client.get("/api/auth/me", headers=headers),
        200,
    )

    assert result["id"] == user["id"]
    assert "password_hash" not in result


def test_profile_update_name(client, account):
    _, headers = account

    result = assert_status(
        client.patch(
            "/api/auth/me",
            json={"full_name": "Updated Test Name"},
            headers=headers,
        ),
        200,
    )

    assert result["full_name"] == "Updated Test Name"


def test_profile_invalid_name(client, account):
    _, headers = account

    assert_status(
        client.patch(
            "/api/auth/me",
            json={"full_name": " "},
            headers=headers,
        ),
        422,
    )


def test_profile_change_password(client, account):
    user, headers = account

    assert_status(
        client.post(
            "/api/auth/change-password",
            json={
                "current_password": PASSWORD,
                "new_password": NEW_PASSWORD,
            },
            headers=headers,
        ),
        200,
    )

    assert_status(
        login(client, user["email"], PASSWORD), 401
    )

    assert_status(
        login(client, user["email"], NEW_PASSWORD), 200
    )


@pytest.mark.parametrize("current,new", [
    ("WrongPassword", NEW_PASSWORD),
    (PASSWORD, PASSWORD),
])
def test_profile_reject_password_change(
    client, account, current, new
):
    _, headers = account

    assert_status(
        client.post(
            "/api/auth/change-password",
            json={
                "current_password": current,
                "new_password": new,
            },
            headers=headers,
        ),
        400,
    )


def test_profile_avatar_lifecycle(client, account):
    _, headers = account

    buffer = io.BytesIO()

    Image.new("RGB", (100, 100), "green").save(
        buffer, format="PNG"
    )

    response = client.post(
        "/api/auth/me/avatar",
        files={
            "file": (
                "avatar.png",
                buffer.getvalue(),
                "image/png",
            )
        },
        headers=headers,
    )

    assert_status(response, 200)

    response = client.get(
        "/api/auth/me/avatar",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith(
        "image/"
    )

    assert_status(
        client.delete(
            "/api/auth/me/avatar",
            headers=headers,
        ),
        200,
    )

    assert_status(
        client.get(
            "/api/auth/me/avatar",
            headers=headers,
        ),
        404,
    )


def test_profile_statistics(client, account):
    _, headers = account

    result = assert_status(
        client.get(
            "/api/auth/me/statistics",
            headers=headers,
        ),
        200,
    )

    assert isinstance(result, dict)


# ==========================================
# DIARY
# ==========================================

def test_diary_create(client, diary):
    assert diary["total_foods"] == 2
    assert diary["total_calories"] > 0


def test_diary_list(client, account, diary):
    _, headers = account

    assert_status(
        client.get(
            "/api/diary",
            params={"meal_date": TODAY},
            headers=headers,
        ),
        200,
    )


def test_diary_summary(client, account, diary):
    _, headers = account

    result = assert_status(
        client.get(
            "/api/diary/summary",
            params={"meal_date": TODAY},
            headers=headers,
        ),
        200,
    )

    summary = result["summary"]

    assert summary["total_entries"] == 1
    assert summary["total_foods"] == diary["total_foods"]

    for key in (
        "total_calories",
        "total_protein",
        "total_carbs",
        "total_fat",
    ):
        assert summary[key] == pytest.approx(
            diary[key], abs=0.02
        )

    assert result["meal_types"]["lunch"]["total_entries"] == 1

    assert result["meal_types"]["lunch"]["total_calories"] == pytest.approx(
        diary["total_calories"], abs=0.02
    )


@pytest.mark.parametrize("foods", [
    [],
    [{"food_name": "rice", "grams": -100}],
    [{"food_name": "rice", "grams": 0}],
    [{"food_name": "rice", "grams": 100001}],
    [{"food_name": "unknown_test_food", "grams": 100}],
])
def test_diary_invalid_foods(client, account, foods):
    _, headers = account

    assert_status(
        client.post(
            "/api/diary",
            json={**MEAL, "foods": foods},
            headers=headers,
        ),
        422,
    )


def test_diary_update_delete(client, account, diary):
    _, headers = account
    path = f"/api/diary/{diary['id']}"

    assert_status(
        client.get(path, headers=headers), 200
    )

    assert_status(
        client.patch(
            path,
            json={"notes": "Updated automated test"},
            headers=headers,
        ),
        200,
    )

    assert_status(
        client.delete(path, headers=headers), 200
    )

    assert_status(
        client.get(path, headers=headers), 404
    )


def test_diary_data_isolation(client, diary):
    other = register(client)
    headers = auth_headers(client, other["email"])
    path = f"/api/diary/{diary['id']}"

    assert_status(
        client.get(path, headers=headers), 404
    )

    assert_status(
        client.patch(
            path,
            json={"notes": "Unauthorized update"},
            headers=headers,
        ),
        404,
    )

    assert_status(
        client.delete(path, headers=headers), 404
    )


# ==========================================
# NUTRITION GOALS
# ==========================================

def test_goals_get_default(client, account):
    _, headers = account

    assert_status(
        client.get("/api/goals", headers=headers),
        200,
    )


def test_goals_update(client, account):
    user, headers = account

    assert_status(
        client.put(
            "/api/goals", json=GOAL, headers=headers
        ),
        200,
    )

    assert_status(
        client.put(
            "/api/goals",
            json={**GOAL, "daily_calories": 2200},
            headers=headers,
        ),
        200,
    )

    with SessionLocal() as db:
        rows = db.execute(
            text("""
                SELECT daily_calories
                FROM nutrition_goals
                WHERE user_id = :uid
            """),
            {"uid": user["id"]},
        ).all()

        assert len(rows) == 1
        assert float(rows[0][0]) == 2200


@pytest.mark.parametrize("field,value", [
    ("daily_calories", 0),
    ("daily_protein", -1),
    ("daily_carbs", 2001),
    ("daily_fat", 1001),
])
def test_goals_invalid_input(
    client, account, field, value
):
    _, headers = account

    assert_status(
        client.put(
            "/api/goals",
            json={**GOAL, field: value},
            headers=headers,
        ),
        422,
    )


def test_goals_progress(client, account, diary):
    _, headers = account

    assert_status(
        client.put(
            "/api/goals", json=GOAL, headers=headers
        ),
        200,
    )

    result = assert_status(
        client.get(
            "/api/goals/progress",
            params={"meal_date": TODAY},
            headers=headers,
        ),
        200,
    )

    assert result["has_diary_data"] is True


# ==========================================
# HISTORY
# ==========================================

def test_history_list(client, account, analysis):
    _, headers = account
    analysis_id, _ = analysis

    result = assert_status(
        client.get("/api/history", headers=headers),
        200,
    )

    assert any(
        item["id"] == analysis_id
        for item in result["items"]
    )


def test_history_detail(client, account, analysis):
    _, headers = account
    analysis_id, _ = analysis

    result = assert_status(
        client.get(
            f"/api/history/{analysis_id}",
            headers=headers,
        ),
        200,
    )

    assert result["user_sequence"] == 1
    assert len(result["foods"]) == 1


def test_history_data_isolation(client, analysis):
    analysis_id, food_id = analysis
    other = register(client)
    headers = auth_headers(client, other["email"])
    path = f"/api/history/{analysis_id}"

    assert_status(
        client.get(path, headers=headers), 404
    )

    assert_status(
        client.delete(path, headers=headers), 404
    )

    assert_status(
        client.patch(
            path + "/portions",
            json={
                "foods": [
                    {"food_id": food_id, "grams": 200}
                ]
            },
            headers=headers,
        ),
        404,
    )


def test_history_update_portions(
    client, account, analysis
):
    _, headers = account
    analysis_id, food_id = analysis

    result = assert_status(
        client.patch(
            f"/api/history/{analysis_id}/portions",
            json={
                "foods": [
                    {"food_id": food_id, "grams": 200}
                ]
            },
            headers=headers,
        ),
        200,
    )

    assert result["total_estimated_grams"] == 200
    assert result["weight_source"] == "manual"
    assert result["nutrition_status"] == "calculated"


def test_history_delete(client, account, analysis):
    _, headers = account
    analysis_id, _ = analysis
    path = f"/api/history/{analysis_id}"

    assert_status(
        client.delete(path, headers=headers), 200
    )

    assert_status(
        client.get(path, headers=headers), 404
    )

    with SessionLocal() as db:
        count = db.execute(
            text("""
                SELECT COUNT(*)
                FROM analysis_foods
                WHERE analysis_id = :aid
            """),
            {"aid": analysis_id},
        ).scalar()

        assert count == 0


# ==========================================
# ADMIN
# ==========================================

def test_admin_list_users(client, admin):
    _, headers = admin

    result = assert_status(
        client.get("/api/admin/users", headers=headers),
        200,
    )

    assert isinstance(result, list)
    assert all("password_hash" not in u for u in result)


def test_admin_user_detail(client, admin, account):
    _, headers = admin
    user, _ = account

    assert_status(
        client.get(
            f"/api/admin/users/{user['id']}",
            headers=headers,
        ),
        200,
    )

    assert_status(
        client.get(
            f"/api/admin/users/{user['id']}/statistics",
            headers=headers,
        ),
        200,
    )


def test_admin_lock_unlock(client, admin, account):
    _, admin_headers = admin
    user, user_headers = account

    path = f"/api/admin/users/{user['id']}/status"

    assert_status(
        client.patch(
            path,
            json={"is_active": False},
            headers=admin_headers,
        ),
        200,
    )

    assert_status(
        login(client, user["email"]), 403
    )

    assert_status(
        client.get(
            "/api/auth/me", headers=user_headers
        ),
        401,
    )

    assert_status(
        client.patch(
            path,
            json={"is_active": True},
            headers=admin_headers,
        ),
        200,
    )

    assert_status(
        login(client, user["email"]), 200
    )


def test_admin_cannot_lock_self(client, admin):
    admin_id, headers = admin

    assert_status(
        client.patch(
            f"/api/admin/users/{admin_id}/status",
            json={"is_active": False},
            headers=headers,
        ),
        403,
    )


@pytest.mark.parametrize("days", [7, 30, 90])
def test_admin_dashboard(client, admin, days):
    _, headers = admin

    result = assert_status(
        client.get(
            "/api/admin/dashboard",
            params={"days": days},
            headers=headers,
        ),
        200,
    )

    assert len(result["daily_activity"]) == days

    overview = result["overview"]

    assert overview["total_users"] == (
        overview["active_users"] +
        overview["locked_users"]
    )

    assert overview["total_users"] == (
        overview["admin_users"] +
        overview["normal_users"]
    )


def test_admin_goals(client, admin, account):
    _, admin_headers = admin
    user, user_headers = account

    assert_status(
        client.put(
            "/api/goals",
            json=GOAL,
            headers=user_headers,
        ),
        200,
    )

    assert_status(
        client.get(
            "/api/admin/goals",
            params={"search": user["email"]},
            headers=admin_headers,
        ),
        200,
    )

    assert_status(
        client.get(
            f"/api/admin/goals/{user['id']}",
            headers=admin_headers,
        ),
        200,
    )


# ==========================================
# NUTRITION AND SYSTEM
# ==========================================

def test_nutrition_calculate(client):
    result = assert_status(
        client.post(
            "/api/nutrition/calculate",
            json={"food_name": "rice", "grams": 100},
        ),
        200,
    )

    assert result["nutrition"]["calories"] > 0


def test_nutrition_scaling(client):
    def calculate(grams):
        return assert_status(
            client.post(
                "/api/nutrition/calculate",
                json={
                    "food_name": "rice",
                    "grams": grams,
                },
            ),
            200,
        )["nutrition"]

    a = calculate(100)
    b = calculate(200)

    for key in ("calories", "protein", "carbs", "fat"):
        assert b[key] == pytest.approx(
            a[key] * 2, abs=0.02
        )


def test_nutrition_unknown_food(client):
    assert_status(
        client.post(
            "/api/nutrition/calculate",
            json={
                "food_name": "unknown_test_food",
                "grams": 100,
            },
        ),
        404,
    )


def test_nutrition_negative_weight(client):
    assert_status(
        client.post(
            "/api/nutrition/calculate",
            json={"food_name": "rice", "grams": -100},
        ),
        422,
    )


def test_food_search(client, account):
    _, headers = account

    result = assert_status(
        client.get(
            "/api/foods/search",
            params={"q": "rice"},
            headers=headers,
        ),
        200,
    )

    assert result["total"] > 0


def test_system_health(client):
    assert_status(client.get("/api/health"), 200)


def test_system_root(client):
    assert_status(client.get("/"), 200)
