import React, { createContext, useContext, useMemo, useState } from 'react';

export const AppContext = createContext();

/**
 * Estado global de la app que no es de autenticación ni de toasts:
 * el carrito de pedidos que el mesero arma en MenuScreen y confirma
 * en CarritoView, y la cuenta sobre la que se está trabajando.
 */
export function AppProvider({ children }) {
  const [cuentaActual, setCuentaActual] = useState(null);
  const [carrito, setCarrito] = useState([]);

  const agregarAlCarrito = (item) => {
    setCarrito((prev) => [...prev, { ...item, id: Date.now() }]);
  };

  const quitarDelCarrito = (itemId) => {
    setCarrito((prev) => prev.filter((item) => item.id !== itemId));
  };

  const vaciarCarrito = () => setCarrito([]);

  const value = useMemo(
    () => ({
      cuentaActual,
      setCuentaActual,
      carrito,
      agregarAlCarrito,
      quitarDelCarrito,
      vaciarCarrito,
    }),
    [cuentaActual, carrito]
  );

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp debe estar dentro de AppProvider');
  return ctx;
}
