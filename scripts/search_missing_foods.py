from pathlib import Path
import os
import time
import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("USDA_API_KEY")

SEARCH_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"


SEARCH_QUERIES = {

    "pork cutlet on rice": [
        "pork cutlet",
        "breaded pork cutlet",
        "pork cutlet rice",
        "pork breaded fried"
    ],

    "pizza": [
        "pizza cheese",
        "pizza cheese regular crust",
        "pizza NFS"
    ],

    "udon noodle": [
        "udon",
        "udon noodles cooked",
        "Japanese noodles cooked"
    ],

    "soba noodle": [
        "soba",
        "buckwheat noodles",
        "buckwheat noodles cooked"
    ],

    "spaghetti": [
        "spaghetti noodles cooked",
        "pasta cooked",
        "macaroni spaghetti cooked"
    ],

    "fried chicken": [
        "chicken fried",
        "chicken fried breaded",
        "chicken breast fried",
        "chicken thigh fried"
    ]
}


def search_food(query):

    if not API_KEY:
        raise ValueError(
            "USDA_API_KEY not found in .env"
        )

    response = requests.get(
        SEARCH_URL,
        params={
            "api_key": API_KEY,
            "query": query,
            "pageSize": 20
        },
        timeout=30
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"USDA API returned HTTP "
            f"{response.status_code}"
        )

    return response.json()


def get_results(data):

    foods = data.get("foods", [])

    # Ưu tiên FNDDS
    fndds = [
        food
        for food in foods
        if food.get("dataType") == "Survey (FNDDS)"
    ]

    if fndds:
        return fndds[:10]

    # Nếu không có FNDDS,
    # hiển thị record khác để xem xét
    return foods[:10]


def main():

    print("=" * 90)
    print("SEARCHING 6 MISSING FOOD CLASSES")
    print("=" * 90)

    for food_name, queries in SEARCH_QUERIES.items():

        print()
        print("#" * 90)
        print(f"YOLO CLASS: {food_name}")
        print("#" * 90)

        for query in queries:

            print()
            print(f"SEARCH: {query}")
            print("-" * 90)

            try:

                data = search_food(query)

                foods = get_results(data)

                if not foods:
                    print("No results.")
                    continue

                for index, food in enumerate(
                    foods,
                    start=1
                ):

                    print(
                        f"[{index}] "
                        f"{food.get('fdcId')} | "
                        f"{food.get('description')} | "
                        f"{food.get('dataType')}"
                    )

            except Exception as error:
                print(f"ERROR: {error}")

            time.sleep(0.3)


if __name__ == "__main__":
    main()