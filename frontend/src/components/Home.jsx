import {
  ArrowRight,
  ScanLine,
  Scale,
  Flame,
  Target,
  BookOpen,
  Camera,
  Sparkles,
  ChartNoAxesCombined,
  CheckCircle2,
} from "lucide-react";

import "./HomeModern.css";

const features = [
  {
    icon: ScanLine,
    title: "Nhận diện món ăn",
    description:
      "Nhận diện 50 lớp món ăn bằng mô hình YOLO26n.",
  },
  {
    icon: Scale,
    title: "Ước lượng khối lượng",
    description:
      "Tự động ước lượng khối lượng món ăn với EfficientNet-B0.",
  },
  {
    icon: Flame,
    title: "Phân tích dinh dưỡng",
    description:
      "Tính toán calories, protein, carbohydrate và chất béo.",
  },
  {
    icon: BookOpen,
    title: "Nhật ký dinh dưỡng",
    description:
      "Ghi lại và theo dõi các bữa ăn hằng ngày.",
  },
  {
    icon: Target,
    title: "Mục tiêu cá nhân",
    description:
      "Thiết lập và theo dõi mục tiêu dinh dưỡng của bạn.",
  },
  {
    icon: ChartNoAxesCombined,
    title: "Lịch sử phân tích",
    description:
      "Lưu trữ và xem lại kết quả phân tích món ăn.",
  },
];

const steps = [
  {
    icon: Camera,
    title: "Chọn hình ảnh",
    description: "Tải ảnh món ăn hoặc chụp bằng camera.",
  },
  {
    icon: ScanLine,
    title: "AI phân tích",
    description: "Nhận diện và tự động ước lượng khối lượng.",
  },
  {
    icon: CheckCircle2,
    title: "Nhận kết quả",
    description: "Xem thông tin dinh dưỡng của từng món ăn.",
  },
];

function Home({ onStart }) {
  return (
    <div className="modern-home">
      <section className="mh-hero">
        <div className="mh-hero-content">
          <div className="mh-badge">
            <Sparkles size={16} />
            AI POWERED NUTRITION
          </div>

          <h1>
            Ăn thông minh,
            <span>sống khỏe mỗi ngày.</span>
          </h1>

          <p>
            Khám phá dinh dưỡng trong từng bữa ăn.
            FoodCalorieAI giúp bạn nhận diện món ăn,
            tự động ước lượng khối lượng và phân tích
            dinh dưỡng chỉ từ một hình ảnh.
          </p>

          <button
            type="button"
            className="mh-primary"
            onClick={onStart}
          >
            <ScanLine size={21} />
            Phân tích ngay
            <ArrowRight size={20} />
          </button>

          <div className="mh-hero-note">
            <CheckCircle2 size={16} />
            Không cần nhập khối lượng thủ công
          </div>
        </div>

        <div className="mh-hero-visual">
          <img
            src="/images/hero-food.jpeg"
            alt="Bữa ăn đa dạng thực phẩm"
            fetchPriority="high"
          />

          <div className="mh-scan-frame">
            <div className="mh-scan-line" />
          </div>


        </div>
      </section>


      <section className="mh-section">
        <div className="mh-heading">
          <span>KHÁM PHÁ TÍNH NĂNG</span>
          <h2>Trợ lý dinh dưỡng thông minh</h2>
          <p>
            Công nghệ AI hỗ trợ bạn hiểu rõ hơn
            về những món ăn mỗi ngày.
          </p>
        </div>

        <div className="mh-feature-grid">
          {features.map((feature, index) => {
            const Icon = feature.icon;

            return (
              <article
                className="mh-feature"
                key={feature.title}
                style={{
                  animationDelay: `${index * 70}ms`,
                }}
              >
                <div className="mh-feature-icon">
                  <Icon size={27} strokeWidth={1.8} />
                </div>
                <h3>{feature.title}</h3>
                <p>{feature.description}</p>
              </article>
            );
          })}
        </div>
      </section>

      <section className="mh-section mh-process">
        <div className="mh-heading">
          <span>CÁCH THỨC HOẠT ĐỘNG</span>
          <h2>Chỉ với 3 bước đơn giản</h2>
        </div>

        <div className="mh-steps">
          {steps.map((step, index) => {
            const Icon = step.icon;

            return (
              <article className="mh-step" key={step.title}>
                <span className="mh-step-number">
                  0{index + 1}
                </span>
                <Icon size={34} strokeWidth={1.7} />
                <h3>{step.title}</h3>
                <p>{step.description}</p>
              </article>
            );
          })}
        </div>
      </section>

      <section className="mh-cta">
        <Sparkles size={36} />
        <h2>Bắt đầu hành trình dinh dưỡng của bạn</h2>
        <p>
          Hiểu rõ bữa ăn hôm nay để xây dựng
          thói quen ăn uống tốt hơn mỗi ngày.
        </p>
        <button
          type="button"
          className="mh-primary"
          onClick={onStart}
        >
          Bắt đầu phân tích
          <ArrowRight size={20} />
        </button>
      </section>
    </div>
  );
}

export default Home;