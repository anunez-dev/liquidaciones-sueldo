# Automatización de liquidaciones de sueldo para ocupantes.

> **Estado:** Este proyecto aún se encuentra en desarrollo.

Genera liquidaciones de sueldo chilenas: calcula AFP, salud, seguro de cesantía e impuesto único con los
indicadores Previred del mes, muestra el detalle y descarga la liquidación en PDF.

- **Backend:** Python 3.14, Litestar y SQLite. Los indicadores se obtienen de la API Gael: los de un mes cerrado
  se solicitan una sola vez y los del mes en curso, como máximo una vez al día.
- **Frontend:** HTML, CSS y JavaScript sin dependencias, servido por el mismo backend.

## Uso

Requiere [uv](https://docs.astral.sh/uv/). Desde la raíz del proyecto:

```bash
make setup   # instala las dependencias
make dev     # inicia la aplicación en http://localhost:8000
make test    # ejecuta los tests
```

Los datos se guardan en `backend/liquidaciones.db`, que se crea al iniciar.
