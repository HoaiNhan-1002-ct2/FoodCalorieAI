import { Camera, Upload, ImagePlus, ScanLine, LoaderCircle } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import FoodDetection from "./FoodDetection";

function ImageUpload({
  file,
  preview,
  result,
  loading,
  error,
  onFileChange,
  onAnalyze,
  onCapture,
}) {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const fileInputRef = useRef(null);

  const [cameraOpen, setCameraOpen] = useState(false);
  const [cameraError, setCameraError] = useState("");

  // ==========================================
  // DỪNG CAMERA
  // ==========================================

  function stopCamera() {
    if (streamRef.current) {
      streamRef.current
        .getTracks()
        .forEach((track) => track.stop());

      streamRef.current = null;
    }

    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }

    setCameraOpen(false);
  }

  // ==========================================
  // MỞ CAMERA
  // ==========================================

  async function openCamera() {
    setCameraError("");

    if (!navigator.mediaDevices?.getUserMedia) {
      setCameraError(
        "Trình duyệt không hỗ trợ camera hoặc trang chưa sử dụng HTTPS/localhost."
      );
      return;
    }

    try {
      const stream =
        await navigator.mediaDevices.getUserMedia({
          video: {
            facingMode: { ideal: "environment" },
          },
          audio: false,
        });

      streamRef.current = stream;
      setCameraOpen(true);
    } catch (err) {
      setCameraError(
        err?.name === "NotAllowedError"
          ? "Bạn chưa cấp quyền sử dụng camera."
          : "Không thể mở camera. Hãy kiểm tra thiết bị và quyền truy cập."
      );
    }
  }

  // ==========================================
  // GẮN VIDEO STREAM
  // ==========================================

  useEffect(() => {
    if (
      cameraOpen &&
      videoRef.current &&
      streamRef.current
    ) {
      videoRef.current.srcObject = streamRef.current;
      videoRef.current.play().catch(() => {});
    }
  }, [cameraOpen]);

  // ==========================================
  // DỌN CAMERA KHI COMPONENT BỊ HỦY
  // ==========================================

  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current
          .getTracks()
          .forEach((track) => track.stop());
      }
    };
  }, []);

  // ==========================================
  // CHỤP ẢNH TỪ CAMERA
  // ==========================================

  function capturePhoto() {
    const video = videoRef.current;

    if (!video || !video.videoWidth || !video.videoHeight) {
      setCameraError(
        "Camera chưa sẵn sàng. Vui lòng thử lại."
      );
      return;
    }

    const canvas = document.createElement("canvas");

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    const context = canvas.getContext("2d");

    if (!context) {
      setCameraError("Không thể xử lý ảnh từ camera.");
      return;
    }

    context.drawImage(
      video,
      0,
      0,
      canvas.width,
      canvas.height
    );

    canvas.toBlob(
      (blob) => {
        if (!blob) {
          setCameraError("Không thể tạo ảnh chụp.");
          return;
        }

        const capturedFile = new File(
          [blob],
          `food-camera-${Date.now()}.jpg`,
          { type: "image/jpeg" }
        );

        onCapture(capturedFile);
        stopCamera();
      },
      "image/jpeg",
      0.9
    );
  }

  // ==========================================
  // CHỌN ẢNH TỪ FILE
  // ==========================================

  function handleUpload(event) {
    stopCamera();
    setCameraError("");
    onFileChange(event);

    // Cho phép chọn lại cùng một ảnh
    event.target.value = "";
  }

  return (
    <section className="panel upload-panel">
      <div className="panel-heading">
        <span className="analysis-eyebrow">
          AI FOOD ANALYSIS
        </span>

        <h2>Phân tích món ăn</h2>

        <p>
          Tải ảnh hoặc chụp trực tiếp để AI nhận diện
          thực phẩm và ước lượng dinh dưỡng.
        </p>
      </div>

      <div className="analysis-steps">
        <div className="analysis-step">
          <span>01</span>
          <strong>Chọn ảnh</strong>
        </div>

        <div className="analysis-step">
          <span>02</span>
          <strong>AI phân tích</strong>
        </div>

        <div className="analysis-step">
          <span>03</span>
          <strong>Xem dinh dưỡng</strong>
        </div>
      </div>

      <div className="image-source-actions">
        <button
          type="button"
          className="image-source-button"
          onClick={openCamera}
          disabled={loading || cameraOpen}
        >
          <Camera size={20}/>
          Chụp ảnh
        </button>

        <button
          type="button"
          className="image-source-button"
          onClick={() => fileInputRef.current?.click()}
          disabled={loading}
        >
          <Upload size={20}/>
          Tải ảnh lên
        </button>
      </div>

      <input
        ref={fileInputRef}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        onChange={handleUpload}
        style={{ display: "none" }}
      />

      {cameraOpen ? (
        <div className="camera-container">
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className="camera-preview"
          />

          <div className="camera-actions">
            <button
              type="button"
              onClick={capturePhoto}
              className="capture-button"
            >
              Chụp món ăn
            </button>

            <button
              type="button"
              onClick={stopCamera}
              className="cancel-camera-button"
            >
              Hủy
            </button>
          </div>
        </div>
      ) : (
        <div
          className={`upload-zone ${
            !preview ? "upload-zone-empty" : "has-image"
          }`}
        >
          {preview ? (
            <FoodDetection
              preview={preview}
              foods={result?.foods}
              loading={loading}
            />
          ) : (
            <button type="button" className="upload-placeholder am-pick" disabled={loading} onClick={() => fileInputRef.current?.click()}>
              <div className="upload-symbol"><ImagePlus size={36}/></div>

              <strong>Chưa có ảnh món ăn</strong>

              <span>
                Chọn ảnh JPG, PNG hoặc WEBP
              </span>

              <small>Dung lượng tối đa 10 MB</small>
            </button>
          )}
        </div>
      )}

      {file && !cameraOpen && (
        <div className="selected-file">
          <span>Ảnh đã chọn</span>
          <strong title={file.name}>{file.name}</strong>
        </div>
      )}

      {cameraError && (
        <p className="error-message" role="alert">
          {cameraError}
        </p>
      )}

      <button
        type="button"
        className="analyze-button"
        onClick={onAnalyze}
        disabled={!file || loading || cameraOpen}
      >
        {loading ? <LoaderCircle className="am-spin" size={20}/> : <ScanLine size={20}/>}
        {loading ? "AI đang phân tích..." : "Bắt đầu phân tích bằng AI"}
      </button>

      {loading && (
        <div className="analysis-loading" role="status">
          <span className="analysis-spinner" />
          Đang nhận diện thực phẩm và tính toán dinh dưỡng...
        </div>
      )}

      {error && (
        <p className="error-message" role="alert">
          {error}
        </p>
      )}

      <p className="disclaimer">
        Kết quả dinh dưỡng chỉ mang tính ước lượng,
        không thay thế phép cân đo thực tế.
      </p>
    </section>
  );
}

export default ImageUpload;
