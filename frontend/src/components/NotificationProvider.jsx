
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
} from "react";

const NotificationContext = createContext(null);

export function NotificationProvider({ children }) {
  const [toast, setToast] = useState(null);
  const [confirmDialog, setConfirmDialog] = useState(null);

  const toastTimerRef = useRef(null);
  const confirmResolverRef = useRef(null);

  const notify = useCallback((message, type = "success") => {
    clearTimeout(toastTimerRef.current);

    setToast({
      id: Date.now(),
      message,
      type,
    });

    toastTimerRef.current = setTimeout(() => {
      setToast(null);
    }, 3500);
  }, []);

  const closeToast = useCallback(() => {
    clearTimeout(toastTimerRef.current);
    setToast(null);
  }, []);

  const confirm = useCallback((options) => {
    // Không mở nhiều hộp thoại xác nhận cùng lúc.
    if (confirmResolverRef.current) {
      return Promise.resolve(false);
    }

    return new Promise((resolve) => {
      confirmResolverRef.current = resolve;

      setConfirmDialog({
        title: options.title || "Xác nhận thao tác",
        message: options.message || "Bạn có chắc chắn?",
        confirmText: options.confirmText || "Xác nhận",
        cancelText: options.cancelText || "Hủy",
        danger: options.danger ?? false,
      });
    });
  }, []);

  const closeConfirm = useCallback((confirmed) => {
    const resolver = confirmResolverRef.current;
    confirmResolverRef.current = null;

    setConfirmDialog(null);
    resolver?.(confirmed);
  }, []);

  useEffect(() => {
    return () => {
      clearTimeout(toastTimerRef.current);

      // Giải quyết Promise còn chờ khi Provider bị hủy.
      confirmResolverRef.current?.(false);
      confirmResolverRef.current = null;
    };
  }, []);

  useEffect(() => {
    if (!confirmDialog) return;

    function handleEscape(event) {
      if (event.key === "Escape") {
        closeConfirm(false);
      }
    }

    window.addEventListener("keydown", handleEscape);

    return () => {
      window.removeEventListener("keydown", handleEscape);
    };
  }, [confirmDialog, closeConfirm]);

  return (
    <NotificationContext.Provider value={{ notify, confirm }}>
      {children}

      {toast && (
        <div
          className={`custom-toast toast-${toast.type}`}
          role={toast.type === "error" ? "alert" : "status"}
        >
          <span className="toast-icon" aria-hidden="true">
            {toast.type === "success"
              ? "✓"
              : toast.type === "error"
                ? "!"
                : "i"}
          </span>

          <span className="toast-message">{toast.message}</span>

          <button
            type="button"
            className="toast-close"
            onClick={closeToast}
            aria-label="Đóng thông báo"
          >
            ×
          </button>
        </div>
      )}

      {confirmDialog && (
        <div className="custom-modal-backdrop">
          <div
            className="custom-modal"
            role="alertdialog"
            aria-modal="true"
            aria-labelledby="custom-modal-title"
            aria-describedby="custom-modal-message"
          >
            <div className="custom-modal-icon" aria-hidden="true">
              ?
            </div>

            <h2 id="custom-modal-title">
              {confirmDialog.title}
            </h2>

            <p id="custom-modal-message">
              {confirmDialog.message}
            </p>

            <div className="custom-modal-actions">
              <button
                type="button"
                className="modal-cancel-button"
                onClick={() => closeConfirm(false)}
                autoFocus
              >
                {confirmDialog.cancelText}
              </button>

              <button
                type="button"
                className={
                  confirmDialog.danger
                    ? "modal-confirm-button danger"
                    : "modal-confirm-button"
                }
                onClick={() => closeConfirm(true)}
              >
                {confirmDialog.confirmText}
              </button>
            </div>
          </div>
        </div>
      )}
    </NotificationContext.Provider>
  );
}

export function useNotification() {
  const context = useContext(NotificationContext);

  if (!context) {
    throw new Error(
      "useNotification phải được sử dụng bên trong NotificationProvider."
    );
  }

  return context;
}
