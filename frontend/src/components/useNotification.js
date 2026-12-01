import { createContext, useContext } from "react";

export const NotificationContext = createContext(null);

export function useNotification() {
  const context = useContext(NotificationContext);

  if (!context) {
    throw new Error(
      "useNotification phải được sử dụng bên trong NotificationProvider."
    );
  }

  return context;
}
