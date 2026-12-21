# Automatización de liquidaciones de sueldo para ocupantes.

> **Estado:** Este proyecto aún se encuentra en desarrollo.

## Backend Litestar

Desde la raíz del proyecto, instalar las dependencias y ejecuta el servidor:

```bash
cd backend
uv sync
uv run litestar run --reload
```

Los datos se guardan en SQLite (`backend/liquidaciones.db`, se crea al iniciar). Los indicadores de un mes cerrado
se solicitan a la API Gael una sola vez; los del mes en curso, como máximo una vez al día.

Para ejecutar los tests: `uv run pytest`.

## Frontend React

Requiere Node.js y el backend en ejecución. Desde la raíz del proyecto:

```bash
cd frontend
npm install
npm run dev
```

La aplicación queda disponible en http://localhost:5173.
