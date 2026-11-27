
const FOOD_NAMES_VI = {
  rice: "Cơm trắng",
  "pork cutlet on rice": "Cơm thịt heo chiên xù",
  "beef curry": "Cà ri bò",
  sushi: "Sushi",
  "fried rice": "Cơm chiên",
  toast: "Bánh mì nướng",
  hamburger: "Hamburger",
  pizza: "Pizza",
  sandwiches: "Bánh mì sandwich",
  "udon noodle": "Mì Udon",
  "soba noodle": "Mì Soba",
  "ramen noodle": "Mì Ramen",
  spaghetti: "Mì Ý",
  jiaozi: "Sủi cảo",
  "fried chicken": "Gà chiên",
  steak: "Bít tết",
  "egg sunny-side up": "Trứng ốp la",
  "green salad": "Salad rau xanh",
  "beef bowl": "Cơm tô thịt bò",
  "french fries": "Khoai tây chiên",
  "beef stew": "Bò hầm",
  "bitter melon soup": "Canh khổ qua",
  "caramelized fish in clay pot": "Cá kho tộ",
  "chicken rice with oily scallion topping":
    "Cơm gà mỡ hành",
  "chinese sausage": "Lạp xưởng",
  "pumpkin soup": "Canh bí đỏ",
  "sizzling beef steak": "Bò né",
  "steamed bun": "Bánh bao hấp",
  "steamed pork belly with taro":
    "Thịt ba chỉ hấp khoai môn",
  "steamed chicken with lime leaves":
    "Gà hấp lá chanh",
  "stuffed squid with pork": "Mực nhồi thịt",
  "vietnamese baguette sandwich": "Bánh mì Việt Nam",
  "vietnamese beef noodle soup": "Phở bò",
  "vietnamese savory pancake": "Bánh xèo",
};

export function getVietnameseFoodName(name) {
  if (!name) return "Không xác định";

  return FOOD_NAMES_VI[name.toLowerCase().trim()] || name;
}
