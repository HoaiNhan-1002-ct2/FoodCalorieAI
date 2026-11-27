from pathlib import Path
import os
import time
import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("USDA_API_KEY")

SEARCH_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"


FOOD_SEARCH_MAPPING = {
    "rice": "white rice cooked",
    "pork cutlet on rice": "pork cutlet rice",
    "beef curry": "beef curry",
    "sushi": "sushi",
    "fried rice": "fried rice",
    "toast": "white bread toast",
    "hamburger": "hamburger",
    "pizza": "cheese pizza",
    "sandwiches": "sandwich",
    "udon noodle": "udon noodle",
    "soba noodle": "soba noodle",
    "ramen noodle": "ramen noodle",
    "spaghetti": "spaghetti pasta",
    "jiaozi": "pot sticker dumpling",
    "fried chicken": "fried chicken",
    "steak": "beef steak",
    "egg sunny-side up": "fried egg",
    "green salad": "mixed salad greens",
    "beef bowl": "beef rice",
    "french fries": "french fried potatoes"
}


def search_food(query):

    if not API_KEY:
        raise ValueError(
            "USDA_API_KEY not found in .env"
        )

    params = {
        "api_key": API_KEY,
        "query": query,
        "pageSize": 20
    }

    response = requests.get(
        SEARCH_URL,
        params=params,
        timeout=30
    )

    # Không dùng raise_for_status()
    # vì exception có thể in URL chứa API key
    if response.status_code != 200:
        raise RuntimeError(
            f"USDA API returned HTTP "
            f"{response.status_code}"
        )

    return response.json()


def get_preferred_foods(data):

    foods = data.get("foods", [])

    # Ưu tiên Survey/FNDDS
    survey_foods = [
        food
        for food in foods
        if food.get("dataType") == "Survey (FNDDS)"
    ]

    # Nếu USDA có FNDDS thì dùng FNDDS.
    if survey_foods:
        return survey_foods[:10]

    # Không có thì trả các record khác để xem xét.
    return foods[:10]


def main():

    print("=" * 90)
    print(
        "FOODCALORIEAI - USDA FOOD DATABASE SEARCH"
    )
    print("=" * 90)

    for food_name, query in FOOD_SEARCH_MAPPING.items():

        print()
        print("=" * 90)
        print(f"YOLO CLASS : {food_name}")
        print(f"SEARCH     : {query}")
        print("=" * 90)

        try:
            data = search_food(query)

            foods = get_preferred_foods(data)

            if not foods:
                print("No results found.")
                continue

            for index, food in enumerate(
                foods,
                start=1
            ):

                print(
                    f"[{index}] "
                    f"FDC ID: {food.get('fdcId')}"
                )

                print(
                    f"    Description: "
                    f"{food.get('description')}"
                )

                print(
                    f"    Data Type  : "
                    f"{food.get('dataType')}"
                )

        except Exception as error:

            # Không in request URL/API key.
            print(f"ERROR: {error}")

        # Tránh gửi liên tục quá nhanh
        time.sleep(0.3)


if __name__ == "__main__":
    main()