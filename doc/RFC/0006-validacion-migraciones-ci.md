# RFC 0006: Validación de migraciones en integración continua

- **Estado:** Aceptado
- **Responsables y fecha de decisión:** equipo del proyecto, 10 de diciembre de 2026
- **Relacionado con:** [RFC 0002](0002-migraciones-base-datos.md) y [RFC 0003](0003-integracion-entrega-continua.md)

## Problema

El workflow actual (`.github/workflows/ci.yml`) comprueba solo el frontend: instala dependencias, ejecuta sus pruebas y compila la aplicación. Un cambio en los modelos sin su migración, o una migración que falla en PostgreSQL, puede pasar desapercibido si solo se prueba en SQLite o de forma manual. Las pruebas actuales crean las tablas directamente desde los modelos, por lo que no verifican las migraciones.

## Propuesta

Agregar al pipeline de GitHub Actions del RFC 0003 un trabajo `migraciones` que, en cada pull request hacia `develop` y `main`, valide las migraciones contra un PostgreSQL temporal de la misma versión que usa Docker Compose:

1. `alembic upgrade head`: las migraciones se aplican sobre una base vacía.
2. `alembic check`: no hay cambios en los modelos sin su migración.
3. `alembic downgrade base` y de nuevo `alembic upgrade head`: las migraciones se pueden revertir y volver a aplicar.

Configuración de referencia. Puede agregarse como un trabajo más dentro de `ci.yml`, junto al trabajo `frontend`, o como un workflow separado:

```yaml
name: Validar migraciones

on:
  pull_request:
    branches: [develop, main]

jobs:
  migraciones:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16-alpine
        env:
          POSTGRES_USER: ci
          POSTGRES_PASSWORD: ci
          POSTGRES_DB: restaurante_ci
        ports:
          - 5432:5432
        options: >-
          --health-cmd "pg_isready -U ci -d restaurante_ci"
          --health-interval 5s
          --health-timeout 5s
          --health-retries 10
    defaults:
      run:
        working-directory: Backend
    env:
      DATABASE_URL: postgresql://ci:ci@localhost:5432/restaurante_ci
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Instalar dependencias
        run: pip install -r requirements.txt
      - name: Aplicar migraciones
        run: alembic upgrade head
      - name: Comparar migraciones con modelos
        run: alembic check
      - name: Revertir y volver a aplicar
        run: |
          alembic downgrade base
          alembic upgrade head
```

Las credenciales `ci` pertenecen a una base temporal que existe solo durante la ejecución y no contiene datos; no se reutilizan en otros entornos.

## Alternativas

1. **PostgreSQL temporal en el pipeline (propuesta):** valida con el mismo motor de Docker Compose, a cambio de algunos segundos adicionales por ejecución.
2. **Solo SQLite:** más rápido y sin servicios, pero no detecta diferencias de comportamiento con PostgreSQL ([ADR 0005](../adr/0005-base-datos-por-entorno.md)).
3. **Validación manual antes de cada pull request:** no requiere configuración, pero depende de que cada integrante la ejecute.

## Riesgos y validación

El servicio de PostgreSQL puede tardar en iniciar; la verificación de salud (`pg_isready`) evita ejecutar los pasos antes de tiempo. `alembic check` puede señalar diferencias menores de tipos según el motor; cada aviso se revisará antes de ajustar la migración o el modelo.

Para validar la propuesta: ejecutar el flujo con los cambios actuales y comprobar que termina correctamente; luego, en una rama de prueba, modificar un modelo sin crear su migración y comprobar que `alembic check` hace fallar el pull request. Los mismos comandos se ejecutaron con éxito en PostgreSQL 16 durante la implementación del RFC 0002.

## Decisiones pendientes

Definir si este trabajo se agrega a `ci.yml` o a un archivo separado, si debe ser obligatorio para fusionar en `develop` y `main`, y si conviene ejecutarlo solo cuando cambien los modelos o las migraciones.
