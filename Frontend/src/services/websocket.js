const WS_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8000/ws';
const RECONNECT_DELAY_MS = 3000;

class WebSocketService {
  constructor() {
    this.socket = null;
    this.listeners = new Set();
    this.shouldReconnect = false;
  }

  connect() {
    if (this.socket && this.socket.readyState <= WebSocket.OPEN) return;

    this.shouldReconnect = true;
    this.socket = new WebSocket(WS_URL);

    this.socket.onmessage = (event) => {
      try {
        const mensaje = JSON.parse(event.data);
        this.listeners.forEach((listener) => listener(mensaje));
      } catch (err) {
        console.error('WebSocket: mensaje inválido', err);
      }
    };

    this.socket.onclose = () => {
      if (this.shouldReconnect) {
        setTimeout(() => this.connect(), RECONNECT_DELAY_MS);
      }
    };

    this.socket.onerror = () => {
      this.socket?.close();
    };
  }

  disconnect() {
    this.shouldReconnect = false;
    this.socket?.close();
    this.socket = null;
  }

  subscribe(listener) {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }
}

const websocketService = new WebSocketService();

export default websocketService;
