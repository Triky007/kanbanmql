# 🏭 KanbanMQL

Sistema integral de gestión de instalaciones de maquinaria con tablero Kanban, formación de operarios, exámenes tipo test, documentación técnica y mantenimientos programados.

![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue)

---

## ✨ Características

- **Tablero Kanban** con 5 columnas y drag & drop para seguimiento de instalaciones
- **5 roles diferenciados**: Administrador, Dirección, Técnico, Cliente y Operario
- **Gestión de máquinas** con partes, documentación y cursos asociados
- **Formación de operarios** con cursos y contenido por secciones
- **Exámenes tipo test** con evaluación automática
- **Mantenimientos programados** con registro de ejecuciones
- **Autenticación JWT** con control de acceso por rol (RBAC)
- **Subida de archivos** vinculados a tareas, máquinas o cursos
- **Interfaz premium** dark theme con glassmorphism y micro-animaciones

---

## 🚀 Inicio Rápido

### Requisitos

- Python 3.10+
- Node.js 18+

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
cp .env.example .env       # Ajustar SECRET_KEY para producción
pip install -r requirements.txt
uvicorn app.main:app --port 3301 --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Abrir http://localhost:4301

### Credenciales Demo

| Rol | Email | Contraseña |
|---|---|---|
| Admin | `admin@kanbanmql.com` | `admin123` |
| Dirección | `direccion@kanbanmql.com` | `direccion123` |
| Técnico | `tecnico@kanbanmql.com` | `tecnico123` |
| Cliente | `cliente@kanbanmql.com` | `cliente123` |
| Operario | `operario@kanbanmql.com` | `operario123` |

---

## 📁 Estructura

```
kanbanmql/
├── backend/           ← API FastAPI + SQLAlchemy + SQLite
│   ├── app/
│   │   ├── models/    ← Modelos de datos (8)
│   │   ├── schemas/   ← Schemas Pydantic (8)
│   │   ├── routers/   ← Endpoints REST (9)
│   │   └── services/  ← Auth + RBAC
│   └── requirements.txt
├── frontend/          ← React + Vite
│   └── src/
│       ├── api/       ← Cliente Axios con JWT
│       ├── context/   ← AuthContext
│       ├── components/← Layout, KanbanBoard, ProtectedRoute
│       └── pages/     ← 9 páginas
└── docs/              ← Documentación completa
```

---

## 📖 Documentación

La documentación completa está en [`/docs`](./docs/):

- [Arquitectura](./docs/arquitectura.md) — Diagrama del sistema, decisiones técnicas
- [Instalación](./docs/instalacion.md) — Guía paso a paso
- [Roles y Permisos](./docs/roles-permisos.md) — Matrices de acceso
- [API Reference](./docs/api-reference.md) — Todos los endpoints REST
- [Modelos de Datos](./docs/modelos-datos.md) — Esquema de base de datos
- [Frontend](./docs/frontend.md) — Design system, componentes, rutas
- [Guía de Uso](./docs/guia-uso.md) — Manual de usuario

---

## 🔧 Puertos

| Servicio | Puerto |
|---|---|
| Backend (FastAPI) | `3301` |
| Frontend (Vite) | `4301` |
| Swagger Docs | `3301/docs` |

---

## 📝 Licencia

MIT
