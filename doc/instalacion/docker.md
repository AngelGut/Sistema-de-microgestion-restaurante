# Entrega Docker — Sistema de microgestión de restaurante

La aplicación se ejecuta con cuatro contenedores coordinados por Docker Compose:

- `restaurante-frontend`: React compilado y servido por Nginx.
- `restaurante-backend`: API FastAPI, WebSocket y archivos multimedia.
- `restaurante-postgres`: base de datos PostgreSQL con volumen persistente.
- `restaurante-ollama`: servidor Ollama para el asistente de IA con volumen persistente (`ollama_data`), publicado solo en local (`127.0.0.1:11434:11434`) para que también pueda usarse si se ejecuta el backend (`uvicorn`) directamente en el host.

El navegador solo se conecta al frontend en el puerto configurado. Nginx reenvía
`/api`, `/media` y `/ws` al servicio interno `backend`.

## Preparación

1. Instala y abre Docker Desktop.
2. Copia `.env.example` como `.env`.
3. Define una clave larga en `SECRET_KEY` y reemplaza `DOCKERHUB_USERNAME` por tu usuario real de Docker Hub.

Ejemplo de valores necesarios en `.env`:

```env
DOCKERHUB_USERNAME=tu_usuario_docker
IMAGE_TAG=1.0.0
SECRET_KEY=una-clave-larga-aleatoria-de-al-menos-32-caracteres
```

## Construir las imágenes

Desde la raíz del proyecto:

```powershell
docker compose build
```

Esto ejecuta los Dockerfiles existentes y crea estas imágenes:

```text
tu_usuario_docker/restaurante-backend:1.0.0
tu_usuario_docker/restaurante-frontend:1.0.0
```

También puedes demostrar la construcción directa solicitada en la tarea:

```powershell
docker build -t tu_usuario_docker/restaurante-backend:1.0.0 ./Backend
docker build -t tu_usuario_docker/restaurante-frontend:1.0.0 ./Frontend
```

## Ejecutar y probar

```powershell
docker compose up -d
docker compose ps
```

Abre `http://localhost:3000` y confirma que aparece el inicio de sesión.

Comprueba además que la API responde:

```powershell
Invoke-WebRequest http://localhost:3000/api/health
```

La respuesta esperada contiene `status` con el valor `ok`.

Al iniciar, el backend aplica las migraciones pendientes en PostgreSQL. Para consultar la versión del esquema:

```powershell
docker compose exec backend alembic current
```

La respuesta esperada termina en `(head)`. Antes de actualizar una instalación con datos reales, crea un respaldo como se indica en la [guía de migraciones](migraciones.md#respaldo-y-recuperación).

Para ver los registros:

```powershell
docker compose logs -f
```

Para detener el grupo de servicios sin borrar sus datos:

```powershell
docker compose down
```

## Asistente IA (Ollama)

El backend utiliza `ollama` como proveedor por defecto (`IA_PROVIDER=ollama`, apuntando a `http://ollama:11434` dentro de Docker o a `http://localhost:11434` si corres `uvicorn` en el host). El sistema arranca con normalidad aunque el modelo aún no esté descargado, pero para usar el asistente debes descargar el modelo configurado (`llama3.2:3b` por defecto) una sola vez (se conserva en el volumen `ollama_data`):

```powershell
docker compose exec ollama ollama pull llama3.2:3b
```

### Prueba de un contenedor individual

Para demostrar literalmente la ejecución de una imagen con `docker run`,
detén antes el grupo de servicios si está usando el puerto 8000 y ejecuta:

```powershell
docker run --rm -p 8000:8000 --name restaurante-api tu_usuario_docker/restaurante-backend:1.0.0
```

Visita `http://localhost:8000/health` o `http://localhost:8000/docs`.
En esta demostración individual el backend usa SQLite dentro del contenedor;
la ejecución completa con Compose usa PostgreSQL persistente.

## Publicar en Docker Hub

Primero inicia sesión con la cuenta de Docker Hub:

```powershell
docker login
```

Luego sube las dos imágenes etiquetadas:

```powershell
docker push tu_usuario_docker/restaurante-backend:1.0.0
docker push tu_usuario_docker/restaurante-frontend:1.0.0
```

No se publica PostgreSQL: se usa la imagen oficial `postgres:16-alpine`.
