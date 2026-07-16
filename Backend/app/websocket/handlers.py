"""
app/websocket/handlers.py

Endpoint WebSocket /ws - mantiene la conexión abierta y limpia
la conexión cuando el cliente se desconecta.
"""

from fastapi import WebSocket, WebSocketDisconnect
from app.websocket.manager import manager


async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # No esperamos mensajes del cliente, solo detectamos desconexión
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
