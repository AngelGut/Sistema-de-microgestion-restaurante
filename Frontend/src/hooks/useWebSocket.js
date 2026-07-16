import { useEffect, useRef } from 'react';
import websocketService from '../services/websocket';

/**
 * Se conecta al WebSocket mientras el componente está montado y llama a
 * onMessage({ tipo, data }) por cada evento recibido (pedido_creado, etc).
 */
export function useWebSocket(onMessage) {
  const callbackRef = useRef(onMessage);
  callbackRef.current = onMessage;

  useEffect(() => {
    websocketService.connect();
    const unsubscribe = websocketService.subscribe((mensaje) => {
      callbackRef.current?.(mensaje);
    });

    return () => {
      unsubscribe();
      websocketService.disconnect();
    };
  }, []);
}
