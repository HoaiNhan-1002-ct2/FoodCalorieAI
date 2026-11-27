
import json
from datetime import date
from pathlib import Path
from getpass import getpass

import requests


BASE_URL = "http://127.0.0.1:8000"

AUTH_FILE = Path(
    "tests/.local/history_test_auth.json"
)



def load_token():
    print("===== DANG NHAP TAI KHOAN =====")

    email = input("Email: ").strip()
    password = getpass("Mat khau: ")

    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": email,
            "password": password,
        },
        timeout=30,
    )

    if response.status_code != 200:
        raise RuntimeError(
            "Dang nhap that bai. "
            f"HTTP {response.status_code}: "
            f"{response.text}"
        )

    token = response.json().get("access_token")

    if not token:
        raise RuntimeError(
            "API dang nhap khong tra ve access_token."
        )

    print("Dang nhap thanh cong.")
    return token


def main():
    token = load_token()

    headers = {
        "Authorization": f"Bearer {token}"
    }

    payload = {
        "meal_date": date.today().isoformat(),
        "meal_type": "lunch",
        "notes": "Kiem thu nhat ky dinh duong",
        "foods": [
            {
                "food_name": "rice",
                "grams": 180
            },
            {
                "food_name": "fried chicken",
                "grams": 150
            }
        ]
    }

    print("===== TEST 1: CREATE DIARY =====")

    response = requests.post(
        f"{BASE_URL}/api/diary",
        json=payload,
        headers=headers,
        timeout=30,
    )

    print("Status:", response.status_code)
    print(
        json.dumps(
            response.json(),
            ensure_ascii=False,
            indent=2,
            default=str,
        )
    )

    assert response.status_code == 201, (
        "Tao nhat ky that bai"
    )

    result = response.json()
    assert result["total_foods"] == 2
    assert result["total_calories"] > 0

    print("TEST 1: PASS")

    print("\n===== TEST 2: NO TOKEN =====")

    response = requests.post(
        f"{BASE_URL}/api/diary",
        json=payload,
        timeout=30,
    )

    print("Status:", response.status_code)

    assert response.status_code in (401, 403)
    print("TEST 2: PASS")

    print("\n===== TEST 3: UNKNOWN FOOD =====")

    invalid_payload = {
        **payload,
        "foods": [
            {
                "food_name": (
                    "unknown_food_for_diary_test_12345"
                ),
                "grams": 100,
            }
        ],
    }

    response = requests.post(
        f"{BASE_URL}/api/diary",
        json=invalid_payload,
        headers=headers,
        timeout=30,
    )

    print("Status:", response.status_code)

    assert response.status_code == 422
    print("TEST 3: PASS")

    print("\nALL DIARY API TESTS PASSED")


if __name__ == "__main__":
    main()
