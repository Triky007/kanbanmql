# Despliegue con Docker

## Requisitos Previos

- [Docker](https://docs.docker.com/get-docker/) 20.10+
- [Docker Compose](https://docs.docker.com/compose/install/) V2

## Inicio Rápido

```bash
# Clonar el repositorio
git clone https://github.com/Triky007/kanbanmql.git
cd kanbanmql

# Construir y levantar los contenedores
docker compose up -d --build

# Ver logs
docker compose logs -f
```

La aplicación estará disponible en:
- **Frontend**: http://localhost:4301
- **Backend API**: http://localhost:3301
- **Swagger docs**: http://localhost:3301/docs

## Arquitectura Docker

```
┌─────────────────────────────────────────────┐
│                  Docker                     │
│                                             │
│  ┌─────────────┐     ┌─────────────────┐    │
│  │  Frontend    │     │   Backend       │    │
│  │  (nginx)     │────▸│   (uvicorn)     │    │
│  │  :4301       │/api │   :3301         │    │
│  └─────────────┘     └────────┬────────┘    │
│                               │             │
│                     ┌─────────▼────────┐    │
│                     │  SQLite + Files   │    │
│                     │  (Docker Volumes) │    │
│                     └──────────────────┘    │
└─────────────────────────────────────────────┘
```

## Servicios

| Servicio   | Puerto | Imagen base       | Descripción                    |
|------------|--------|-------------------|--------------------------------|
| `frontend` | 4301   | `nginx:alpine`    | SPA React + proxy inverso      |
| `backend`  | 3301   | `python:3.12-slim`| API FastAPI + seed automático   |

## Volúmenes

| Volumen            | Ruta en contenedor | Contenido               |
|--------------------|--------------------|--------------------------|
| `backend-data`     | `/app/data`        | Base de datos SQLite     |
| `backend-uploads`  | `/app/uploads`     | Archivos subidos         |

## Variables de Entorno

Configura en un archivo `.env` en la raíz del proyecto o directamente en `docker-compose.yml`:

| Variable                     | Default                                          | Descripción              |
|------------------------------|--------------------------------------------------|--------------------------|
| `SECRET_KEY`                 | `kanbanmql-docker-secret-change-in-production`   | Clave secreta JWT        |
| `DATABASE_URL`               | `sqlite:///./data/kanbanmql.db`                  | URL de la base de datos  |
| `ACCESS_TOKEN_EXPIRE_MINUTES`| `480`                                            | Duración del token (min) |
| `UPLOAD_DIR`                 | `uploads`                                        | Directorio de archivos   |

## Comandos Útiles

```bash
# Levantar en background
docker compose up -d

# Ver logs en tiempo real
docker compose logs -f

# Parar los contenedores
docker compose down

# Parar y eliminar volúmenes (reset completo)
docker compose down -v

# Reconstruir tras cambios en el código
docker compose up -d --build

# Ver estado de los contenedores
docker compose ps

# Entrar al contenedor backend
docker compose exec backend bash

# Entrar al contenedor frontend
docker compose exec frontend sh
```

## Credenciales Demo

La base de datos se inicializa automáticamente con usuarios de prueba:

| Rol       | Email                       | Contraseña     |
|-----------|-----------------------------|----------------|
| Admin     | admin@kanbanmql.com         | admin123       |
| Dirección | direccion@kanbanmql.com     | direccion123   |
| Técnico   | tecnico@kanbanmql.com       | tecnico123     |
| Técnico 2 | tecnico2@kanbanmql.com      | tecnico123     |
| Cliente   | cliente@kanbanmql.com       | cliente123     |
| Operario  | operario@kanbanmql.com      | operario123    |
| Operario 2| operario2@kanbanmql.com     | operario123    |

## Producción

Para un despliegue en producción, asegúrate de:

1. **Cambiar `SECRET_KEY`** por un valor aleatorio seguro:
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

2. **Crear un `.env`** en la raíz:
   ```env
   SECRET_KEY=tu-clave-secreta-aleatoria-aqui
   ```

3. **Usar HTTPS** configurando un proxy inverso (Traefik, Caddy, o nginx externo).

4. **Backups**: Los datos están en volúmenes Docker. Para hacer backup:
   ```bash
   docker compose exec backend cp /app/data/kanbanmql.db /app/data/backup.db
   docker cp kanbanmql-backend:/app/data/backup.db ./backup.db
   ```
