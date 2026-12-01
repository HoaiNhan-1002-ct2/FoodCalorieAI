# FoodCalorieAI

**Website nhận diện món ăn, ước lượng khối lượng và phân tích thành phần dinh dưỡng bằng trí tuệ nhân tạo.**

![Python](https://img.shields.io/badge/Python-3.12.6-blue)
![React](https://img.shields.io/badge/React-19-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)
![YOLO](https://img.shields.io/badge/YOLO26n-50_classes-purple)
![PyTorch](https://img.shields.io/badge/PyTorch-CPU-EE4C2C)
![Tests](https://img.shields.io/badge/Tests-121%2F121-success)

## Mục lục

- [1. Giới thiệu](#1-giới-thiệu)
- [2. Mục tiêu đề tài](#2-mục-tiêu-đề-tài)
- [3. Chức năng hệ thống](#3-chức-năng-hệ-thống)
- [4. Công nghệ sử dụng](#4-công-nghệ-sử-dụng)
- [5. Kiến trúc hệ thống](#5-kiến-trúc-hệ-thống)
- [6. Quy trình xử lý AI](#6-quy-trình-xử-lý-ai)
- [7. Bộ dữ liệu](#7-bộ-dữ-liệu)
- [8. Đánh giá mô hình nhận diện](#8-đánh-giá-mô-hình-nhận-diện)
- [9. Đánh giá mô hình khối lượng](#9-đánh-giá-mô-hình-khối-lượng)
- [10. Phương pháp phân bổ khối lượng](#10-phương-pháp-phân-bổ-khối-lượng)
- [11. Dữ liệu dinh dưỡng](#11-dữ-liệu-dinh-dưỡng)
- [12. Cấu trúc dự án](#12-cấu-trúc-dự-án)
- [13. Yêu cầu môi trường](#13-yêu-cầu-môi-trường)
- [14. Cấu hình môi trường](#14-cấu-hình-môi-trường)
- [15. Hướng dẫn cài đặt](#15-hướng-dẫn-cài-đặt)
- [16. Khởi tạo cơ sở dữ liệu](#16-khởi-tạo-cơ-sở-dữ-liệu)
- [17. Khởi chạy hệ thống](#17-khởi-chạy-hệ-thống)
- [18. Kiểm thử và tối ưu](#18-kiểm-thử-và-tối-ưu)
- [19. Demo và triển khai](#19-demo-và-triển-khai)
- [20. Hạn chế và hướng phát triển](#20-hạn-chế-và-hướng-phát-triển)
- [21. Thông tin đồ án](#21-thông-tin-đồ-án)

---

## 1. Giới thiệu

FoodCalorieAI là một hệ thống website ứng dụng trí tuệ nhân tạo
trong nhận diện món ăn và phân tích thành phần dinh dưỡng từ hình ảnh.

Hệ thống cho phép người dùng tải ảnh hoặc chụp ảnh món ăn bằng camera.
Mô hình YOLO thực hiện phát hiện các món ăn xuất hiện trong ảnh,
trong khi mô hình hồi quy EfficientNet-B0 được sử dụng để ước lượng
khối lượng thực phẩm.

Kết quả nhận diện và khối lượng ước lượng được kết hợp với cơ sở
dữ liệu dinh dưỡng để tính toán năng lượng, protein, carbohydrate
và chất béo.

Ngoài chức năng phân tích hình ảnh, hệ thống còn hỗ trợ quản lý
lịch sử phân tích, nhật ký dinh dưỡng, mục tiêu dinh dưỡng cá nhân
và quản trị người dùng.

## 2. Mục tiêu đề tài

- Xây dựng website hỗ trợ nhận diện món ăn bằng trí tuệ nhân tạo.
- Nhận diện nhiều món ăn trong cùng một hình ảnh.
- Mở rộng dữ liệu nhận diện lên 50 lớp, bao gồm các món ăn Việt Nam.
- Nghiên cứu và so sánh các mô hình học sâu.
- Ước lượng tự động khối lượng thực phẩm từ hình ảnh.
- Tính toán năng lượng và các thành phần dinh dưỡng.
- Hỗ trợ theo dõi chế độ ăn uống thông qua nhật ký và mục tiêu.
- Xây dựng hệ thống quản trị và thống kê hoạt động.
- Đánh giá khả năng vận hành của hệ thống trên môi trường CPU.

## 3. Chức năng hệ thống

### 3.1. Người dùng

- Đăng ký, đăng nhập và đăng xuất.
- Quản lý thông tin cá nhân.
- Thay đổi tên hiển thị, mật khẩu và ảnh đại diện.
- Tải ảnh món ăn từ thiết bị.
- Chụp ảnh trực tiếp bằng camera.
- Nhận diện một hoặc nhiều món ăn trong ảnh.
- Hiển thị độ tin cậy và kết quả nhận diện.
- Ước lượng khối lượng thực phẩm.
- Tính toán năng lượng, protein, carbohydrate và chất béo.
- Xem tổng thành phần dinh dưỡng của bữa ăn.
- Quản lý lịch sử phân tích.
- Xuất kết quả phân tích.
- Quản lý nhật ký dinh dưỡng theo ngày và bữa ăn.
- Điều chỉnh khối lượng thực phẩm khi nhập nhật ký.
- Thiết lập mục tiêu dinh dưỡng cá nhân.
- Theo dõi tiến độ thực hiện mục tiêu.
- Xem thống kê hoạt động cá nhân.

### 3.2. Quản trị viên

- Đăng nhập với quyền quản trị.
- Xem danh sách và thông tin người dùng.
- Tìm kiếm và lọc người dùng.
- Khóa và mở khóa tài khoản.
- Theo dõi số lượng người dùng và lượt phân tích.
- Thống kê hoạt động theo thời gian.
- Thống kê các món ăn được nhận diện.
- Theo dõi nhật ký và mục tiêu dinh dưỡng ở mức quản trị.
- Hiển thị dữ liệu tổng hợp bằng biểu đồ.

## 4. Công nghệ sử dụng

| Thành phần | Công nghệ |
|---|---|
| Frontend | ReactJS, Vite, CSS |
| Biểu đồ | Recharts |
| Giao diện và biểu tượng | Motion, Lucide React |
| Backend | Python, FastAPI |
| API Server | Uvicorn |
| Database | MySQL |
| ORM | SQLAlchemy |
| Database Driver | PyMySQL |
| Xác thực | JWT |
| Băm mật khẩu | Argon2 |
| Object Detection | YOLO11n, YOLO26n |
| Weight Regression | EfficientNet-B0, ResNet18 |
| Deep Learning | PyTorch, Torchvision, Ultralytics |
| Xử lý ảnh | OpenCV, Pillow, NumPy |
| Huấn luyện | Kaggle Notebook |
| Kiểm thử | Pytest, FastAPI TestClient |
| Quản lý mã nguồn | Git, GitHub, Git LFS |

## 5. Kiến trúc hệ thống

FoodCalorieAI được xây dựng theo kiến trúc client-server.
Frontend giao tiếp với Backend thông qua REST API.

Các mô hình AI được tích hợp trực tiếp vào Backend FastAPI.

```mermaid
flowchart TD
    U[Người dùng] --> FE[ReactJS Frontend]
    A[Quản trị viên] --> FE
    FE <-->|REST API và JWT| BE[FastAPI Backend]
    BE <-->|SQLAlchemy| DB[(MySQL)]
    BE --> AI[AI Services]
    AI --> YOLO[YOLO26n Detection]
    AI --> EFF[EfficientNet-B0 Regression]
    AI --> P[Portion Estimation]
    P --> N[Nutrition Service]
    N --> CSV[(Nutrition CSV)]
    N --> BE
    BE --> FE
```

### Frontend

Tiếp nhận thao tác người dùng, quản lý giao diện, gửi yêu cầu
đến Backend và hiển thị kết quả phân tích.

### Backend

Xử lý xác thực, phân quyền, nghiệp vụ, truy vấn cơ sở dữ liệu
và điều phối quá trình xử lý AI.

### AI Services

Thực hiện phát hiện món ăn, ước lượng khối lượng, phân bổ khẩu phần
và tính toán thành phần dinh dưỡng.

### Database

Lưu thông tin tài khoản, lịch sử phân tích, nhật ký dinh dưỡng
và mục tiêu dinh dưỡng.

## 6. Quy trình xử lý AI

```mermaid
flowchart TD
    A[Ảnh đầu vào] --> B[Kiểm tra và tiền xử lý ảnh]
    B --> C[YOLO26n phát hiện món ăn]
    C --> D{Có món ăn?}
    D -->|Không| E[Trả kết quả không phát hiện]
    D -->|Có| F[EfficientNet-B0 ước lượng tổng khối lượng]
    F --> G{Số món ăn}
    G -->|Một món| H[Gán toàn bộ khối lượng]
    G -->|Nhiều món| I[Ước lượng từng vùng ảnh]
    I --> J[Chuẩn hóa và phân bổ khối lượng]
    H --> K[Tra cứu dữ liệu dinh dưỡng]
    J --> K
    K --> L[Tính kcal, protein, carbs, fat]
    L --> M[Trả kết quả phân tích]
    M --> N[Lưu lịch sử nếu đã xác thực]
```

Hệ thống sử dụng hai bài toán học sâu chính:

- Object Detection: phát hiện vị trí và lớp món ăn.
- Regression: dự đoán giá trị khối lượng thực phẩm theo gram.

Hai mô hình được kết hợp với phương pháp tính toán dinh dưỡng
dựa trên khối lượng và dữ liệu thành phần thực phẩm.

## 7. Bộ dữ liệu

### 7.1. Dữ liệu nhận diện món ăn

Bộ dữ liệu nhận diện được xây dựng và mở rộng từ các nguồn
dữ liệu món ăn quốc tế và món ăn Việt Nam.

| Tập dữ liệu | Số ảnh |
|---|---:|
| Train | 7.544 |
| Validation | 1.312 |
| Test | 1.043 |
| Tổng cộng | 9.899 |
| Số lớp món ăn | 50 |

Dữ liệu được chuẩn hóa theo định dạng YOLO.

### 7.2. Danh sách 50 lớp

| ID | Tên lớp | ID | Tên lớp |
|---:|---|---:|---|
| 0 | rice | 25 | pumpkin soup |
| 1 | pork cutlet on rice | 26 | sizzling beef steak |
| 2 | beef curry | 27 | steamed bun |
| 3 | sushi | 28 | steamed pork belly with taro |
| 4 | fried rice | 29 | steamed chicken with lime leaves |
| 5 | toast | 30 | stuffed squid with pork |
| 6 | hamburger | 31 | vietnamese baguette sandwich |
| 7 | pizza | 32 | vietnamese beef noodle soup |
| 8 | sandwiches | 33 | vietnamese savory pancake |
| 9 | udon noodle | 34 | banh_beo |
| 10 | soba noodle | 35 | banh_bot_loc |
| 11 | ramen noodle | 36 | banh_chung |
| 12 | spaghetti | 37 | banh_tet |
| 13 | jiaozi | 38 | banh_trang_nuong |
| 14 | fried chicken | 39 | banh_trung_thu |
| 15 | steak | 40 | bun_bo_hue |
| 16 | egg sunny-side up | 41 | bun_dau_mam_tom |
| 17 | green salad | 42 | com_lam |
| 18 | beef bowl | 43 | cua_hap |
| 19 | french fries | 44 | goi_cuon |
| 20 | beef stew | 45 | nui_xao |
| 21 | bitter melon soup | 46 | oc_buoi_hap |
| 22 | caramelized fish in clay pot | 47 | rau_muong_xao |
| 23 | chicken rice with oily scallion topping | 48 | thit_kho_tau |
| 24 | chinese sausage | 49 | xoi_xeo |

### 7.3. Dữ liệu ước lượng khối lượng

Mô hình hồi quy được nghiên cứu trên dữ liệu Nutrition5k,
sử dụng ảnh RGB góc nhìn từ trên xuống và nhãn tổng khối lượng.

| Tập dữ liệu | Số mẫu |
|---|---:|
| Train | 3.992 |
| Validation | 498 |
| Test | 500 |
| Tổng cộng | 4.990 |

Ảnh đầu vào được chuẩn hóa về kích thước 224 x 224 pixel.

### 7.4. Nguồn dữ liệu tham khảo

- UECFOOD256.
- Các bộ dữ liệu món ăn Việt Nam được sử dụng trong nghiên cứu.
- Nutrition5k.
- USDA FoodData Central.

Việc sử dụng và phân phối lại dữ liệu gốc cần tuân thủ điều kiện
giấy phép của từng nguồn.

Toàn bộ dữ liệu huấn luyện không bắt buộc phải có khi chạy website
vì hệ thống sử dụng các trọng số đã huấn luyện.

## 8. Đánh giá mô hình nhận diện

Hai mô hình YOLO11n và YOLO26n được huấn luyện trên cùng bộ dữ liệu
50 lớp món ăn và đánh giá trên tập test gồm 1.043 ảnh.

### 8.1. Cấu hình huấn luyện

| Tham số | Giá trị |
|---|---|
| Số lớp | 50 |
| Epochs | 50 |
| Image size | 640 |
| Batch size | 16 |
| Patience | 15 |
| Optimizer | Auto |
| Môi trường | Kaggle GPU |

### 8.2. Kết quả trên tập test

| Chỉ số | YOLO11n | YOLO26n |
|---|---:|---:|
| Precision | 84,75% | 84,81% |
| Recall | 83,62% | 81,47% |
| mAP@50 | 88,29% | 86,96% |
| mAP@50-95 | 67,94% | 67,05% |
| Parameters | 2.616.790 | 2.557.700 |
| Kích thước checkpoint | 5,26 MiB | 5,23 MiB |
| Thời gian dự đoán CPU trung bình | 46,90 ms | 47,49 ms |

Thời gian dự đoán được đo trong điều kiện benchmark CPU,
không bao gồm toàn bộ thời gian xử lý của website.

### 8.3. Lựa chọn mô hình triển khai

YOLO11n đạt Recall và mAP cao hơn trên tập test.

YOLO26n có Precision nhỉnh hơn, số tham số ít hơn và thể hiện
khả năng phát hiện nhiều món ăn trong một số ảnh thử nghiệm thực tế.

Hệ thống lựa chọn YOLO26n để triển khai dựa trên sự cân bằng
giữa chất lượng nhận diện, kích thước mô hình và kết quả thử nghiệm
theo mục tiêu của đề tài.

Kết quả này không khẳng định YOLO26n tốt hơn YOLO11n trong mọi trường hợp.

Chi tiết:

[Model Selection](reports/model_comparison/MODEL_SELECTION.md)

## 9. Đánh giá mô hình khối lượng

Hai mô hình EfficientNet-B0 và ResNet18 được nghiên cứu theo
bài toán hồi quy khối lượng thực phẩm.

Lớp đầu ra được điều chỉnh để dự đoán một giá trị khối lượng.

### 9.1. Kết quả đánh giá

| Chỉ số | EfficientNet-B0 | ResNet18 |
|---|---:|---:|
| MAE | 25,31 g | 25,08 g |
| RMSE | 36,64 g | 37,59 g |
| R² | 0,9364 | 0,9331 |
| MAPE | 20,51% | 23,01% |
| Parameters | 4.171.645 | 11.242.305 |
| Kích thước checkpoint | 48,22 MiB | 128,79 MiB |
| Thời gian CPU trung bình | 28,44 ms | 28,66 ms |

Kết quả được đánh giá trên cùng tập test gồm 500 mẫu.
Thời gian CPU được đo bằng benchmark riêng của mô hình.

### 9.2. Lựa chọn mô hình triển khai

ResNet18 có MAE thấp hơn một lượng nhỏ.

EfficientNet-B0 có RMSE và MAPE thấp hơn, R² cao hơn,
đồng thời sử dụng ít tham số và có checkpoint nhỏ hơn.

Do đó, EfficientNet-B0 được lựa chọn làm mô hình ước lượng
khối lượng chính của FoodCalorieAI.

## 10. Phương pháp phân bổ khối lượng

Khi ảnh chỉ có một món ăn, toàn bộ khối lượng dự đoán được
gán cho món ăn đó.

Khi ảnh có nhiều món ăn, hệ thống thực hiện:

1. Ước lượng tổng khối lượng M từ ảnh đầu vào.
2. Cắt các vùng ảnh tương ứng với bounding box.
3. Ước lượng khối lượng tương đối r_i của từng vùng ảnh.
4. Chuẩn hóa các giá trị theo tổng khối lượng.

Công thức phân bổ:

$$
m_i = M \times \frac{r_i}{\sum_{j=1}^{n}r_j}
$$

Trong đó:

- M: tổng khối lượng thực phẩm được dự đoán.
- r_i: khối lượng tương đối của vùng ảnh thứ i.
- m_i: khối lượng sau khi phân bổ cho món thứ i.
- n: số món ăn được phát hiện.

Các giá trị được làm tròn theo phương pháp phân bổ phần dư
để bảo toàn tổng khối lượng đến độ chính xác 0,01 gram.

Khi không phát hiện món ăn, hệ thống không thực hiện
ước lượng khối lượng.

Phương pháp phân bổ là một giải pháp ước lượng.
Chưa có bộ nhãn khối lượng riêng của từng món trong ảnh nhiều món
để đánh giá độc lập độ chính xác của bước phân bổ.

## 11. Dữ liệu dinh dưỡng

Dữ liệu dinh dưỡng được lưu trong:

```text
data/nutrition.csv
```

File chứa dữ liệu của 50 lớp món ăn, bao gồm:

- Tên món ăn.
- Năng lượng trên 100 gram.
- Protein trên 100 gram.
- Carbohydrate trên 100 gram.
- Chất béo trên 100 gram.
- Thông tin nguồn dữ liệu.

Dữ liệu được xây dựng từ USDA FoodData Central và phương pháp
tổng hợp thành phần nguyên liệu, công thức món ăn phù hợp.

### Công thức tính

$$
Calories_i = \frac{m_i}{100} \times Calories_{100g}
$$

$$
Protein_i = \frac{m_i}{100} \times Protein_{100g}
$$

$$
Carbs_i = \frac{m_i}{100} \times Carbs_{100g}
$$

$$
Fat_i = \frac{m_i}{100} \times Fat_{100g}
$$

Tổng thành phần dinh dưỡng được tính bằng tổng giá trị
của các món ăn đã được phân tích.

Hệ thống sử dụng CSV cục bộ khi vận hành.
Không bắt buộc gọi USDA API trong mỗi lần phân tích.

Kết quả kiểm tra đồng bộ:

- Số lớp YOLO26n: 50.
- Số món trong CSV: 50.
- Số lớp có dữ liệu dinh dưỡng: 50.
- Số lớp thiếu dữ liệu: 0.

## 12. Cấu trúc dự án

```text
FoodCalorieAI/
├── backend/
│   ├── core/
│   ├── models/
│   ├── routers/
│   ├── schemas/
│   ├── scripts/
│   ├── services/
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── utils/
│   │   └── App.jsx
│   ├── .env.example
│   ├── package.json
│   └── package-lock.json
├── database/
│   └── schema.sql
├── data/
│   ├── nutrition.csv
│   ├── ingredient_nutrition.csv
│   ├── vietnamese_food_recipes.csv
│   └── recipe_final_weights_review.csv
├── models/
│   ├── foodcalorie_yolo11n_50classes_best.pt
│   ├── foodcalorie_yolo26n_50classes_best.pt
│   ├── efficientnet_b0_weight_v2_best.pth
│   └── resnet18_weight_best.pth
├── scripts/
├── tests/
├── reports/
│   ├── model_comparison/
│   └── system_testing/
├── .env.example
├── .gitattributes
├── .gitignore
├── requirements-backend.txt
├── requirements.txt
└── README.md
```

Các thư mục dữ liệu huấn luyện, kết quả chạy trung gian,
môi trường ảo, ảnh tải lên và dữ liệu kiểm thử cục bộ
không nhất thiết được phân phối cùng mã nguồn.

### Các mô hình

| File | Vai trò |
|---|---|
| foodcalorie_yolo26n_50classes_best.pt | Nhận diện chính |
| efficientnet_b0_weight_v2_best.pth | Ước lượng khối lượng chính |
| foodcalorie_yolo11n_50classes_best.pt | Mô hình so sánh |
| resnet18_weight_best.pth | Mô hình so sánh |

Các file trọng số được quản lý bằng Git LFS.

## 13. Yêu cầu môi trường

Môi trường đã được kiểm chứng:

| Thành phần | Phiên bản |
|---|---|
| Hệ điều hành | Windows 11 |
| Python | 3.12.6 |
| Node.js | 20.19.6 |
| npm | 10.8.2 |
| MySQL | 8.0.34 |
| PyTorch | 2.14.1+cpu |
| Torchvision | 0.29.1+cpu |
| Ultralytics | 8.4.171 |
| FastAPI | 0.143.0 |
| Vite | 8.3.4 |
| CPU thử nghiệm | Intel Core i5-1135G7 |

Cần cài đặt thêm Git và Git LFS.

GPU không bắt buộc khi sử dụng website với các mô hình
đã huấn luyện.

Hướng dẫn bên dưới sử dụng PowerShell trên Windows.
Cần kết nối Internet để tải mã nguồn, trọng số và thư viện.

## 14. Cấu hình môi trường

Tại thư mục gốc của dự án:

```powershell
Copy-Item .env.example .env
```

Chỉnh sửa file `.env` bằng thông tin MySQL thực tế:

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_NAME=foodcalorieai
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password

JWT_SECRET_KEY=replace_with_your_secure_random_secret
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

USDA_API_KEY=

ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Tạo JWT secret ngẫu nhiên bằng Python:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Sao chép giá trị được tạo vào JWT_SECRET_KEY.

Không sử dụng secret mẫu trong môi trường thực tế.

Cấu hình Frontend:

```powershell
Copy-Item frontend/.env.example frontend/.env
```

Nội dung `frontend/.env`:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
```

Không thêm hậu tố `/api` vào VITE_API_URL.

Không đưa mật khẩu, JWT secret, USDA API key hoặc file `.env`
thực tế lên GitHub.

## 15. Hướng dẫn cài đặt

### 15.1. Tải mã nguồn

```powershell
git lfs install
git clone https://github.com/HoaiNhan-1002-ct2/FoodCalorieAI.git
cd FoodCalorieAI
git lfs pull
git lfs ls-files
```

Repository cần được cấp quyền truy cập nếu đang ở chế độ private.

Sử dụng nhánh chứa phiên bản mã nguồn hoàn chỉnh được cung cấp.

Kiểm tra bốn file mô hình đã được tải đầy đủ,
không phải file Git LFS pointer.

### 15.2. Tạo môi trường Python

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

### 15.3. Cài đặt PyTorch CPU

```powershell
python -m pip install torch==2.14.1+cpu torchvision==0.29.1+cpu --index-url https://download.pytorch.org/whl/cpu
```

### 15.4. Cài đặt thư viện dự án

```powershell
python -m pip install -r requirements.txt
python -m pip check
```

Nếu chỉ cần các thư viện phục vụ vận hành:

```powershell
python -m pip install -r requirements-backend.txt
```

### 15.5. Kiểm tra PyTorch

```powershell
python -c "import torch; import torchvision; print(torch.__version__); print(torchvision.__version__); print(torch.cuda.is_available())"
```

Phiên bản CPU đã kiểm chứng:

```text
2.14.1+cpu
0.29.1+cpu
False
```

### 15.6. Cài đặt Frontend

```powershell
cd frontend
npm ci
cd ..
```

Sử dụng `npm ci` để cài đặt theo package-lock.json.

## 16. Khởi tạo cơ sở dữ liệu

Khởi động MySQL Server.

Sử dụng MySQL Workbench hoặc MySQL Command Line Client
để tạo một database mới:

```sql
CREATE DATABASE foodcalorieai
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE foodcalorieai;
```

Mở và thực thi toàn bộ file:

```text
database/schema.sql
```

Đảm bảo schema đang được chọn là `foodcalorieai`.

File schema chỉ tạo cấu trúc bảng, không chứa dữ liệu tài khoản
hay lịch sử phân tích của người dùng.

Không thực thi lại schema trên database đang chứa các bảng
của hệ thống nếu chưa kiểm tra và sao lưu.

### Danh sách bảng

| Bảng | Chức năng |
|---|---|
| users | Quản lý tài khoản |
| analysis_history | Lịch sử phân tích |
| analysis_foods | Chi tiết món ăn đã phân tích |
| analysis_sequence_counters | Số thứ tự phân tích theo người dùng |
| nutrition_data | Cấu trúc lưu dữ liệu dinh dưỡng |
| nutrition_diary_entries | Nhật ký theo bữa ăn |
| nutrition_diary_foods | Chi tiết thực phẩm trong nhật ký |
| nutrition_goals | Mục tiêu dinh dưỡng |

Hệ thống hiện sử dụng `data/nutrition.csv` làm nguồn dữ liệu
dinh dưỡng phục vụ phân tích AI.

Cấu trúc MySQL đã được kiểm chứng:

- 8 bảng.
- 64 cột.
- 6 khóa ngoại.
- Bộ mã ký tự utf8mb4.
- Không chứa bản ghi người dùng khi khởi tạo mới.

Cập nhật thông tin kết nối trong file `.env` sau khi tạo database.

## 17. Khởi chạy hệ thống

### 17.1. Khởi chạy Backend

Mở terminal tại thư mục gốc:

```powershell
.\.venv\Scripts\Activate.ps1

python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Địa chỉ Backend:

http://127.0.0.1:8000

Swagger UI:

http://127.0.0.1:8000/docs

OpenAPI:

http://127.0.0.1:8000/openapi.json

### 17.2. Khởi chạy Frontend

Mở terminal thứ hai:

```powershell
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Truy cập:

http://127.0.0.1:5173

### 17.3. Tạo tài khoản quản trị

Tại thư mục gốc, kích hoạt môi trường Python:

```powershell
.\.venv\Scripts\Activate.ps1
python -m scripts.create_admin
```

Nhập họ tên, email và mật khẩu theo hướng dẫn.

Không sử dụng tài khoản quản trị mặc định hoặc chia sẻ
mật khẩu quản trị trong mã nguồn.

### 17.4. Kiểm tra đồng bộ dữ liệu

```powershell
python -m scripts.check_nutrition_coverage
```

Kết quả mong đợi: 50/50 lớp có dữ liệu dinh dưỡng.

### 17.5. Một số nhóm API

| API | Chức năng |
|---|---|
| /api/auth | Xác thực và quản lý tài khoản |
| /api/predict | Nhận diện món ăn |
| /api/predict-nutrition | Phân tích AI và dinh dưỡng |
| /api/diary | Nhật ký dinh dưỡng |
| /api/goals | Mục tiêu dinh dưỡng |
| /api/admin | Chức năng quản trị |
| /docs | Tài liệu Swagger |

Chi tiết HTTP method, tham số và cấu trúc phản hồi
được cung cấp trong Swagger UI.

Hệ thống có 29 đường dẫn API được khai báo trong OpenAPI.

## 18. Kiểm thử và tối ưu

### 18.1. Kết quả kiểm thử hệ thống

| Nhóm kiểm thử | Số bài kiểm thử | Thành công |
|---|---:|---:|
| API và cấu trúc database | 81 | 81 |
| AI Pipeline | 40 | 40 |
| Tổng kiểm thử tự động | 121 | 121 |
| Kiểm thử thủ công | 12 | 12 |

Tỷ lệ thành công của bộ kiểm thử tự động: 100%.

Tỷ lệ này phản ánh kết quả của các trường hợp kiểm thử đã xây dựng,
không đồng nghĩa với độ chính xác nhận diện món ăn đạt 100%.

### 18.2. Kiểm thử AI Pipeline

| Nội dung | Kết quả |
|---|---:|
| Số ảnh kiểm thử | 30 |
| Ảnh vượt qua kiểm tra chức năng | 30 |
| Ảnh không phát hiện món ăn | 4 |
| Ảnh phát hiện một món | 11 |
| Ảnh phát hiện nhiều món | 15 |
| Ảnh có lớp món ăn lặp lại | 9 |

Nhóm ảnh có lớp lặp lại có thể thuộc nhóm ảnh nhiều món.

Các trường hợp không phát hiện món ăn được đánh giá về khả năng
xử lý phản hồi, không được xem là nhận diện đúng mặc định.

### 18.3. Thời gian xử lý AI

| Chỉ số | Thời gian |
|---|---:|
| Mean | 201,55 ms |
| Median | 110,09 ms |
| P95 | 846,25 ms |
| Min | 63,17 ms |
| Max | 951,62 ms |

Các số liệu được lấy từ trường thời gian phản hồi của bộ kiểm thử
AI Pipeline trên môi trường CPU.

Không bao gồm toàn bộ độ trễ từ trình duyệt và mạng Internet.

### 18.4. Tối ưu Frontend

| Thành phần | Trước tối ưu | Sau tối ưu |
|---|---:|---:|
| JavaScript chính | 955,16 kB | 270,15 kB |
| JavaScript chính gzip | 282,45 kB | 84,86 kB |
| CSS chính | 121,03 kB | 68,06 kB |
| CSS chính gzip | 20,89 kB | 12,67 kB |
| Số JavaScript chunks | 1 | 12 |

Hệ thống sử dụng kỹ thuật phân chia mã nguồn và tải theo nhu cầu.

Dung lượng JavaScript chính giảm không đồng nghĩa với tổng dung lượng
của toàn bộ các JavaScript chunks giảm tương ứng.

### 18.5. Kiểm chứng cài đặt mới

Hệ thống đã được kiểm chứng bằng môi trường Python độc lập
và bản sao Frontend không sử dụng node_modules hiện tại.

Kết quả:

- Cài đặt PyTorch CPU thành công.
- Cài đặt requirements thành công.
- Không phát hiện xung đột thư viện.
- Khởi tạo database mới thành công.
- Backend khai báo đầy đủ 29 đường dẫn API.
- Kiểm tra CORS thành công với biến môi trường.
- Tải mô hình YOLO26n và EfficientNet-B0 thành công.
- Đồng bộ 50 lớp món ăn và dữ liệu dinh dưỡng.
- Phân tích ảnh trống và ảnh món ăn thành công.
- Từ chối file ảnh không hợp lệ.
- Cài đặt Frontend bằng npm ci thành công.
- Production build thành công.

Kiểm thử sử dụng mã nguồn và trọng số tại dự án hiện tại.
Chưa thay thế việc kiểm tra một bản clone GitHub hoàn toàn mới
và chưa kiểm thử toàn bộ chức năng tài khoản trên database mới.

### 18.6. Chạy kiểm thử tự động

Các bài kiểm thử API cần sử dụng database kiểm thử riêng
có tên `foodcalorieai_test`, đã được khởi tạo bằng schema.sql.

Không chạy các bài kiểm thử ghi dữ liệu trên database chính.

```powershell
$PreviousDbName = $env:DB_NAME

try {
    $env:DB_NAME = "foodcalorieai_test"

    python -m pytest tests/test_system_api.py tests/test_nutrition_diary_schema.py -v --tb=short
}
finally {
    $env:DB_NAME = $PreviousDbName
}
```

Bộ kiểm thử AI Pipeline và các script benchmark nghiên cứu
có thể yêu cầu ảnh hoặc dữ liệu đánh giá cục bộ.

Các dữ liệu này không bắt buộc để vận hành website
và có thể không được lưu trong repository.

### 18.7. Báo cáo chi tiết

- [So sánh và lựa chọn mô hình](reports/model_comparison/MODEL_SELECTION.md)
- [Báo cáo kiểm thử hệ thống](reports/system_testing/SYSTEM_TEST_REPORT.md)
- [Kết quả kiểm thử JSON](reports/system_testing/system_test_summary.json)
- [Kết quả kiểm thử CSV](reports/system_testing/test_cases_summary.csv)
- [Kết quả tối ưu Frontend](reports/system_testing/frontend_optimization.csv)

## 19. Demo và triển khai

### 19.1. Production build

```powershell
cd frontend
npm run build
npm run preview -- --host 127.0.0.1 --port 5173 --strictPort
```

Backend cần được khởi chạy song song.

### 19.2. Kịch bản demo

1. Truy cập trang chủ FoodCalorieAI.
2. Đăng ký hoặc đăng nhập tài khoản.
3. Tải ảnh món ăn hoặc sử dụng camera.
4. Thực hiện phân tích hình ảnh.
5. Xem kết quả nhận diện, khối lượng và dinh dưỡng.
6. Kiểm tra lịch sử phân tích.
7. Thêm thực phẩm vào nhật ký dinh dưỡng.
8. Thiết lập và theo dõi mục tiêu dinh dưỡng.
9. Xem thống kê tài khoản.
10. Đăng nhập tài khoản Admin và kiểm tra chức năng quản trị.

### 19.3. Triển khai

Hệ thống hỗ trợ cấu hình địa chỉ Backend và danh sách CORS
thông qua biến môi trường.

Khi triển khai trên máy chủ cần đảm bảo:

- Có đủ tài nguyên RAM và CPU để tải các mô hình AI.
- Có MySQL và cơ chế lưu trữ dữ liệu lâu dài.
- Cấu hình HTTPS.
- Cấu hình CORS đúng địa chỉ Frontend.
- Bảo vệ các biến môi trường và thông tin xác thực.
- Bảo vệ dữ liệu tải lên và thực hiện sao lưu định kỳ.

Camera trên trình duyệt yêu cầu secure context,
thông thường là HTTPS hoặc localhost.

Phiên bản hiện tại được kiểm chứng trên môi trường cục bộ.
Không bắt buộc sử dụng tên miền hoặc máy chủ trả phí để demo.

## 20. Hạn chế và hướng phát triển

### 20.1. Hạn chế

- Hệ thống chỉ nhận diện các lớp món ăn thuộc phạm vi 50 lớp.
- Kết quả phụ thuộc vào chất lượng ảnh, góc chụp và ánh sáng.
- Các món bị che khuất hoặc có hình thức tương tự có thể bị
  nhận diện sai hoặc bỏ sót.
- Khối lượng được ước lượng từ ảnh RGB, không phải kết quả cân đo.
- Phân bổ khối lượng nhiều món chưa có nhãn thực tế riêng
  cho từng món để đánh giá toàn diện.
- Dữ liệu dinh dưỡng có thể thay đổi theo nguyên liệu,
  cách chế biến và khẩu phần thực tế.
- Mô hình hồi quy được đánh giá trên Nutrition5k,
  chưa đảm bảo mức sai số tương đương trên mọi món ăn Việt Nam.
- Tài nguyên CPU và bộ nhớ ảnh hưởng đến thời gian xử lý.
- Chưa thực hiện đánh giá tải lớn trong môi trường production.
- Chưa kiểm chứng triển khai trên máy chủ công cộng.

### 20.2. Hướng phát triển

- Tiếp tục mở rộng bộ dữ liệu món ăn Việt Nam.
- Bổ sung dữ liệu thực phẩm có khối lượng cân đo thực tế.
- Nghiên cứu phương pháp ước lượng thể tích và độ sâu.
- Cải thiện phương pháp phân bổ khối lượng nhiều món.
- Cá nhân hóa dữ liệu dinh dưỡng theo nguyên liệu chế biến.
- Nâng cao hiệu năng mô hình trên thiết bị tài nguyên thấp.
- Hoàn thiện triển khai, giám sát và sao lưu hệ thống.

### 20.3. Lưu ý sử dụng

FoodCalorieAI là sản phẩm nghiên cứu và hỗ trợ tham khảo
thông tin dinh dưỡng.

Kết quả không thay thế việc cân đo thực phẩm, tư vấn của
chuyên gia dinh dưỡng hoặc chẩn đoán y tế.

## 21. Thông tin đồ án

| Nội dung | Thông tin |
|---|---|
| Tên sản phẩm | FoodCalorieAI |
| Loại đề tài | Đồ án tốt nghiệp |
| Sinh viên thực hiện | Phạm Nguyễn Hoài Nhân |
| Khoa | Công nghệ thông tin |
| Trường | Trường Đại học Kiến trúc Đà Nẵng |
| Giảng viên hướng dẫn | Nguyễn Năng Hùng Vân |
| Năm thực hiện | 2026 |

### Tài liệu và nguồn tham khảo

- Ultralytics: https://docs.ultralytics.com/
- PyTorch: https://pytorch.org/
- Torchvision: https://docs.pytorch.org/vision/
- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/
- MySQL: https://dev.mysql.com/doc/
- USDA FoodData Central: https://fdc.nal.usda.gov/
- Nutrition5k: https://github.com/google-research-datasets/Nutrition5k
- UECFOOD256: http://foodcam.mobi/dataset256.html

---

FoodCalorieAI - Ứng dụng trí tuệ nhân tạo trong nhận diện
món ăn và phân tích thành phần dinh dưỡng.
