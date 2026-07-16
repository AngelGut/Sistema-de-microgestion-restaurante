import React, { createContext, useState } from 'react';
import { Icon } from './Icon';

export const ToastContext = createContext();

const ESTILOS = {
  success: { bg: 'bg-[#2e7d32]', icon: 'check_circle' },
  error: { bg: 'bg-error', icon: 'error' },
  info: { bg: 'bg-tertiary', icon: 'info' },
};

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([]);

  const addToast = (message, type = 'info') => {
    const id = Date.now();
    setToasts((prev) => [...prev, { id, message, type }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 3000);
  };

  return (
    <ToastContext.Provider value={{ addToast }}>
      {children}
      <div className="fixed bottom-5 right-5 z-[9999] flex flex-col gap-2 max-w-sm">
        {toasts.map((toast) => {
          const estilo = ESTILOS[toast.type] || ESTILOS.info;
          return (
            <div
              key={toast.id}
              className={`${estilo.bg} text-white px-4 py-3 rounded-lg shadow-lg min-w-[250px] flex items-center gap-2 font-inter text-body-md`}
            >
              <Icon name={estilo.icon} filled />
              {toast.message}
            </div>
          );
        })}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const ctx = React.useContext(ToastContext);
  if (!ctx) throw new Error('useToast debe estar dentro de ToastProvider');
  return ctx;
}
