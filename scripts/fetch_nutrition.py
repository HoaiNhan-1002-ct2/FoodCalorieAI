from pathlib import Path
import os
import requests
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("USDA_API_KEY")

SEARCH_URL = "https://api.nal.usda.gov/fdc/v1/foods/search"
FOOD_DETAIL_URL = "https://api.nal.usda.gov/fdc/v1/food"


def search_food(query):
    if not API_KEY:
        raise ValueError(
            "USDA_API_KEY not found in .env"
        )

    params = {
        "api_key": API_KEY,
        "query": query,
        "pageSize": 5
    }

    response = requests.get(
        SEARCH_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def get_food_detail(fdc_id):
    if not API_KEY:
        raise ValueError(
            "USDA_API_KEY not found in .env"
        )

    url = f"{FOOD_DETAIL_URL}/{fdc_id}"

    params = {
        "api_key": API_KEY
    }

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def extract_nutrition(food_data):
    nutrition = {
        "calories": None,
        "protein": None,
        "carbs": None,
        "fat": None
    }

    nutrients = food_data.get(
        "foodNutrients",
        []
    )

    for item in nutrients:

        nutrient = item.get("nutrient", {})

        name = nutrient.get(
            "name",
            ""
        ).lower()

        unit = nutrient.get(
            "unitName",
            ""
        ).lower()

        amount = item.get("amount")

        if amount is None:
            continue

        # Calories
        if (
            name == "energy"
            and unit == "kcal"
        ):
            nutrition["calories"] = amount

        # Protein
        elif name == "protein":
            nutrition["protein"] = amount

        # Carbohydrate
        elif (
            "carbohydrate" in name
            and "difference" in name
        ):
            nutrition["carbs"] = amount

        # Fat
        elif name == "total lipid (fat)":
            nutrition["fat"] = amount

    return nutrition


def main():

    print("=" * 70)
    print("FOODCALORIEAI - USDA NUTRITION TEST")
    print("=" * 70)

    # Selected USDA record
    fdc_id = 2708408

    print()
    print(f"Loading FDC ID: {fdc_id}")

    food = get_food_detail(fdc_id)

    print(
        f"Food      : "
        f"{food.get('description')}"
    )

    print(
        f"Data Type : "
        f"{food.get('dataType')}"
    )

    nutrition = extract_nutrition(
        food
    )

    print()
    print("-" * 70)
    print("NUTRITION PER 100 G")
    print("-" * 70)

    print(
        f"Calories : "
        f"{nutrition['calories']} kcal"
    )

    print(
        f"Protein  : "
        f"{nutrition['protein']} g"
    )

    print(
        f"Carbs    : "
        f"{nutrition['carbs']} g"
    )

    print(
        f"Fat      : "
        f"{nutrition['fat']} g"
    )


if __name__ == "__main__":
    main()