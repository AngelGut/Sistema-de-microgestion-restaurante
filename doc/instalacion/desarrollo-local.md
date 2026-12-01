# Desarrollo local

Se necesitan Python, Node.js y npm instalados. Ejecuta los siguientes comandos desde la raíz del proyecto, en PowerShell.

## Backend

```powershell
cd Backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

La API estará disponible en `http://127.0.0.1:8000`; su documentación interactiva está en `http://127.0.0.1:8000/docs`. Al iniciar, el servidor aplica las migraciones pendientes de la base de datos; consulta la [guía de migraciones](migraciones.md). Consulta la configuración del entorno antes de usar datos reales.

## Frontend

En otra terminal, desde la raíz:

```powershell
cd Frontend
npm install
npm start
```

La interfaz se abre normalmente en `http://localhost:3000`. Para ejecutar todos los servicios con PostgreSQL, consulta la [guía de Docker](docker.md).
