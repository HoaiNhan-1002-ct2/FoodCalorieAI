function Home({ onStart }) {
  return (
    <div className="home-page">
      <section className="home-hero">
        <div className="home-hero-overlay" />

        <div className="home-hero-content">
          <span className="home-badge">
            AI POWERED NUTRITION
          </span>

          <h1>
            Hiểu rõ dinh dưỡng
            <br />
            <span>trong từng bữa ăn</span>
          </h1>

          <p>
            FoodCalorieAI ứng dụng trí tuệ nhân tạo
            để nhận diện món ăn, ước lượng khối lượng
            và tính toán calories, protein, carbs
            cùng chất béo từ hình ảnh.
          </p>

          <button
            type="button"
            className="home-start-button"
            onClick={onStart}
          >
            Bắt đầu phân tích
            <span aria-hidden="true">→</span>
          </button>
        </div>
      </section>

      <section className="home-features">
        <div className="home-section-heading">
          <span>KHÁM PHÁ FOODCALORIEAI</span>
          <h2>Những tính năng nổi bật</h2>
          <p>
            Công cụ hỗ trợ tìm hiểu thành phần
            dinh dưỡng của bữa ăn một cách thuận tiện.
          </p>
        </div>

        <div className="home-feature-grid">
          <article className="home-feature-card">
            <div className="home-feature-icon">📸</div>
            <h3>Nhận diện món ăn</h3>
            <p>
              Sử dụng YOLO11n để phát hiện và
              phân loại món ăn trong hình ảnh.
            </p>
          </article>

          <article className="home-feature-card">
            <div className="home-feature-icon">⚖️</div>
            <h3>Ước lượng khối lượng</h3>
            <p>
              Ứng dụng EfficientNet-B0 để dự đoán
              tổng khối lượng thực phẩm từ ảnh.
            </p>
          </article>

          <article className="home-feature-card">
            <div className="home-feature-icon">🥗</div>
            <h3>Phân tích dinh dưỡng</h3>
            <p>
              Tính toán calories, protein,
              carbohydrate và chất béo dựa trên
              dữ liệu dinh dưỡng tham khảo.
            </p>
          </article>

          <article className="home-feature-card">
            <div className="home-feature-icon">📊</div>
            <h3>Lịch sử phân tích</h3>
            <p>
              Lưu trữ và xem lại kết quả phân tích
              các bữa ăn trước đó.
            </p>
          </article>
        </div>
      </section>

      <section className="home-bottom-cta">
        <h2>Sẵn sàng khám phá bữa ăn của bạn?</h2>
        <p>
          Tải lên hình ảnh món ăn và bắt đầu
          phân tích bằng trí tuệ nhân tạo.
        </p>

        <button
          type="button"
          className="home-start-button"
          onClick={onStart}
        >
          Phân tích ngay →
        </button>
      </section>
    </div>
  );
}

export default Home;
