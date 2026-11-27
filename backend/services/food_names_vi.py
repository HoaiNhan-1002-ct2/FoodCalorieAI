import unicodedata

FOOD_NAMES_VI = {
    "rice": "Cơm trắng",
    "pork cutlet on rice": "Cơm thịt heo chiên",
    "beef curry": "Cà ri bò",
    "sushi": "Sushi",
    "fried rice": "Cơm chiên",
    "toast": "Bánh mì nướng",
    "hamburger": "Hamburger",
    "pizza": "Pizza",
    "sandwiches": "Bánh mì kẹp",
    "udon noodle": "Mì Udon",
    "soba noodle": "Mì Soba",
    "ramen noodle": "Mì Ramen",
    "spaghetti": "Mì Ý",
    "jiaozi": "Sủi cảo",
    "fried chicken": "Gà rán",
    "steak": "Bít tết",
    "egg sunny-side up": "Trứng ốp la",
    "green salad": "Salad rau xanh",
    "beef bowl": "Cơm bò",
    "french fries": "Khoai tây chiên",
    "vietnamese beef noodle soup": "Phở bò",
    "pumpkin soup": "Canh bí đỏ",
    "beef stew": "Bò hầm",
    "vietnamese baguette sandwich": "Bánh mì Việt Nam",
    "sizzling beef steak": "Bò né",
    "steamed bun": "Bánh bao",
    "bitter melon soup": "Canh khổ qua",
    "caramelized fish in clay pot": "Cá kho tộ",
    "chicken rice with oily scallion topping": "Cơm gà mỡ hành",
    "chinese sausage": "Lạp xưởng",
    "steamed pork belly with taro": "Thịt ba chỉ hấp khoai môn",
    "steamed chicken with lime leaves": "Gà hấp lá chanh",
    "stuffed squid with pork": "Mực nhồi thịt",
    "vietnamese savory pancake": "Bánh xèo",
    "banh_beo": "Bánh bèo",
    "banh_bot_loc": "Bánh bột lọc",
    "banh_chung": "Bánh chưng",
    "banh_tet": "Bánh tét",
    "banh_trang_nuong": "Bánh tráng nướng",
    "banh_trung_thu": "Bánh trung thu",
    "bun_bo_hue": "Bún bò Huế",
    "bun_dau_mam_tom": "Bún đậu mắm tôm",
    "com_lam": "Cơm lam",
    "cua_hap": "Cua hấp",
    "goi_cuon": "Gỏi cuốn",
    "nui_xao": "Nui xào",
    "oc_buoi_hap": "Ốc bươu hấp",
    "rau_muong_xao": "Rau muống xào",
    "thit_kho_tau": "Thịt kho tàu",
    "xoi_xeo": "Xôi xéo",
}


def normalize_food_text(value: str) -> str:
    """
    Chuẩn hóa chuỗi để hỗ trợ tìm kiếm
    không phân biệt chữ hoa và dấu tiếng Việt.
    """
    value = value.strip().lower()
    value = value.replace("đ", "d")

    value = unicodedata.normalize("NFD", value)

    value = "".join(
        char
        for char in value
        if unicodedata.category(char) != "Mn"
    )

    return " ".join(value.split())


def get_vietnamese_food_name(food_name: str) -> str:
    """
    Trả về tên tiếng Việt.
    Nếu chưa có ánh xạ thì dùng tên gốc.
    """
    return FOOD_NAMES_VI.get(
        food_name.strip().lower(),
        food_name
    )


def search_food_names(query: str, available_foods: list[str]):
    """
    Tìm món ăn bằng tên tiếng Việt hoặc tiếng Anh.

    Chỉ trả về những món thực sự có trong CSV.
    """
    normalized_query = normalize_food_text(query)

    results = []

    for food_name in available_foods:
        vietnamese_name = get_vietnamese_food_name(food_name)

        english_normalized = normalize_food_text(food_name)
        vietnamese_normalized = normalize_food_text(vietnamese_name)

        if (
            not normalized_query
            or normalized_query in english_normalized
            or normalized_query in vietnamese_normalized
        ):
            results.append({
                "food_name": food_name,
                "vietnamese_name": vietnamese_name,
            })

    return results
