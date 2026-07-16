"""
app/websocket/manager.py

Gestiona las conexiones WebSocket activas y difunde eventos a todos
los clientes conectados (tablets de mesero, pantalla de cocina, dashboard).
"""

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, evento: str, data: dict):
        """Envía un evento JSON {tipo, data} a todos los clientes conectados."""
        mensaje = {"tipo": evento, "data": data}
        muertas = []

        for connection in self.active_connections:
            try:
                await connection.send_json(mensaje)
            except Exception:
                muertas.append(connection)

        for connection in muertas:
            self.disconnect(connection)


manager = ConnectionManager()
