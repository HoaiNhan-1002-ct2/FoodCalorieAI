
from datetime import date

from pydantic import ValidationError

from backend.schemas.nutrition_diary import DiaryCreateRequest


def test_valid_request():
    request = DiaryCreateRequest(
        meal_date=date.today(),
        meal_type="lunch",
        foods=[
            {"food_name": "rice", "grams": 180},
            {"food_name": "fried chicken", "grams": 150},
        ],
    )

    assert len(request.foods) == 2
    print("TEST 1: VALID REQUEST - PASS")


def test_invalid_meal_type():
    try:
        DiaryCreateRequest(
            meal_date=date.today(),
            meal_type="invalid",
            foods=[{"food_name": "rice", "grams": 180}],
        )
    except ValidationError:
        print("TEST 2: INVALID MEAL TYPE - PASS")
        return

    raise AssertionError("Invalid meal type was accepted")


def test_negative_grams():
    try:
        DiaryCreateRequest(
            meal_date=date.today(),
            meal_type="lunch",
            foods=[{"food_name": "rice", "grams": -10}],
        )
    except ValidationError:
        print("TEST 3: NEGATIVE GRAMS - PASS")
        return

    raise AssertionError("Negative grams were accepted")


def test_empty_foods():
    try:
        DiaryCreateRequest(
            meal_date=date.today(),
            meal_type="lunch",
            foods=[],
        )
    except ValidationError:
        print("TEST 4: EMPTY FOODS - PASS")
        return

    raise AssertionError("Empty foods were accepted")


if __name__ == "__main__":
    test_valid_request()
    test_invalid_meal_type()
    test_negative_grams()
    test_empty_foods()

    print("\nALL DIARY SCHEMA TESTS PASSED")
