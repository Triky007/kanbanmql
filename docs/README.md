# 📖 KanbanMQL — Documentación del Proyecto

Sistema integral de gestión de instalaciones de maquinaria con tablero Kanban, formación de operarios, exámenes, documentación técnica y mantenimientos programados.

---

## Índice de Documentación

| Documento | Descripción |
|---|---|
| [Arquitectura](./arquitectura.md) | Arquitectura del sistema, tecnologías y diagrama general |
| [Instalación](./instalacion.md) | Guía de instalación y puesta en marcha |
| [Roles y Permisos](./roles-permisos.md) | Definición de roles, permisos y matriz de acceso |
| [API Reference](./api-reference.md) | Documentación completa de todos los endpoints REST |
| [Modelos de Datos](./modelos-datos.md) | Esquema de base de datos y relaciones |
| [Frontend](./frontend.md) | Estructura del frontend, componentes y páginas |
| [Guía de Uso](./guia-uso.md) | Manual de usuario con flujos de trabajo |

---

## Stack Tecnológico

| Capa | Tecnología | Versión |
|---|---|---|
| **Backend** | FastAPI + Uvicorn | 0.115.0 |
| **ORM** | SQLAlchemy | 2.0.35 |
| **Base de Datos** | SQLite | — |
| **Autenticación** | JWT (python-jose) + bcrypt | 3.3.0 / 5.0.0 |
| **Frontend** | React + Vite | 19.x / 8.x |
| **HTTP Client** | Axios | 1.x |
| **Routing** | React Router DOM | 7.x |

---

## Puertos

| Servicio | Puerto | URL |
|---|---|---|
| Backend (FastAPI) | `3301` | http://localhost:3301 |
| Frontend (Vite) | `4301` | http://localhost:4301 |
| Swagger Docs | `3301` | http://localhost:3301/docs |

---

## Inicio Rápido

```bash
# 1. Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 3301 --reload

# 2. Frontend (en otra terminal)
cd frontend
npm install
npm run dev
```

**Credenciales demo:** `admin@kanbanmql.com` / `admin123`

Más detalles en [Instalación](./instalacion.md).
