"""
main.py

Punto de entrada de la API. Levanta con:
  uvicorn main:app --reload

Registra CORS, todos los routers bajo /api, el WebSocket en /ws,
e inicializa la base de datos (tablas + datos semilla) al arrancar.
"""

import sys
from contextlib import asynccontextmanager

# En Windows la consola por defecto (cp1252) no puede imprimir los emojis
# que usan los services (✅, 🌱, etc). Forzamos UTF-8 para evitar crashes.
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from dotenv import load_dotenv

load_dotenv()

import os

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config.database import init_db, SessionLocal
from app.config.settings import settings
from app.websocket.handlers import websocket_endpoint

from app.routers import (
    auth,
    mesa,
    producto,
    categoria,
    ingrediente,
    adicional,
    pedido,
    cuenta,
    usuario,
    dashboard,
    caja,
    asistente,
)

# Inventario (insumo.router, crear_inventario_inicial): módulo add-on que se
# vende aparte, NO incluido en esta entrega. El código queda intacto listo
# para reactivarse: reimportar `insumo` de app.routers, volver a incluir su
# router más abajo, y descomentar la línea de seed en el lifespan.
from app.services.mesa_service import crear_mesas_iniciales
from app.services.usuario_service import seed_usuarios
from app.services.producto_service import crear_menu_inicial
from app.services.seed_service import crear_actividad_demo

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(os.path.join(STATIC_DIR, "productos"), exist_ok=True)

# Build de producción del frontend (Frontend/build, generado con `npm run
# build`). Si no existe, la app sigue funcionando solo como API — útil en
# desarrollo, donde el frontend corre aparte con `npm start`.
FRONTEND_BUILD_DIR = os.path.join(
    os.path.dirname(__file__), "..", "Frontend", "build"
)
FRONTEND_BUILD_DIR = os.path.abspath(FRONTEND_BUILD_DIR)
SIRVE_FRONTEND = os.path.isdir(FRONTEND_BUILD_DIR)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: crea tablas y datos semilla si no existen
    init_db()
    db = SessionLocal()
    try:
        crear_mesas_iniciales(db)
        seed_usuarios(db)
        crear_menu_inicial(db)
        # crear_inventario_inicial(db)  # Inventario: módulo add-on, no incluido en esta entrega
        crear_actividad_demo(db)
    finally:
        db.close()

    yield


app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/media", StaticFiles(directory=STATIC_DIR), name="media")

if SIRVE_FRONTEND:
    app.mount(
        "/static",
        StaticFiles(directory=os.path.join(FRONTEND_BUILD_DIR, "static")),
        name="frontend-static",
    )

app.include_router(auth.router, prefix="/api")
app.include_router(mesa.router, prefix="/api")
app.include_router(producto.router, prefix="/api")
app.include_router(categoria.router, prefix="/api")
app.include_router(ingrediente.router, prefix="/api")
app.include_router(adicional.router, prefix="/api")
# app.include_router(insumo.router, prefix="/api")  # Inventario: módulo add-on, no incluido en esta entrega
app.include_router(pedido.router, prefix="/api")
app.include_router(cuenta.router, prefix="/api")
app.include_router(usuario.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(caja.router, prefix="/api")
app.include_router(asistente.router, prefix="/api")


@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket_endpoint(websocket)


@app.get("/health")
def health_check():
    return {"status": "ok"}


# Sirve el frontend compilado (SPA de React). Debe quedar registrado AL
# FINAL: si el path pedido coincide con un archivo real del build (ej.
# favicon.ico, manifest.json) lo sirve tal cual; si no, cae a index.html
# para que React Router resuelva la ruta del lado del cliente
# (/tablet, /dashboard/menu, etc). Todo lo de arriba (/api, /ws, /media,
# /static, /health) ya se resolvió antes de llegar acá.
if SIRVE_FRONTEND:

    @app.get("/{full_path:path}")
    async def servir_frontend(full_path: str):
        archivo = os.path.join(FRONTEND_BUILD_DIR, full_path)
        if full_path and os.path.isfile(archivo):
            return FileResponse(archivo)
        return FileResponse(os.path.join(FRONTEND_BUILD_DIR, "index.html"))
