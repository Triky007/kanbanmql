# 🏗️ Arquitectura del Sistema

## Visión General

KanbanMQL sigue una arquitectura **cliente-servidor** con separación clara entre frontend y backend, comunicándose exclusivamente mediante una API REST con autenticación JWT.

```
┌─────────────────────────┐         ┌──────────────────────────────┐
│  Frontend (React+Vite)  │  REST   │     Backend (FastAPI)        │
│  Puerto :4301           │◄───────►│     Puerto :3301             │
│                         │  JWT    │                              │
│  ┌───────────────────┐  │         │  ┌─────────┐  ┌──────────┐  │
│  │  React Router     │  │         │  │ Routers │→ │ Services │  │
│  │  Auth Context     │  │         │  │ Schemas │  │ RBAC     │  │
│  │  Axios + JWT      │  │         │  │         │  │ Auth     │  │
│  │  Pages/Components │  │         │  └────┬────┘  └──────────┘  │
│  └───────────────────┘  │         │       │                      │
└─────────────────────────┘         │  ┌────▼────┐                 │
                                    │  │SQLAlchemy│                 │
                                    │  │  ORM    │                 │
                                    │  └────┬────┘                 │
                                    │       │                      │
                                    │  ┌────▼────┐  ┌──────────┐  │
                                    │  │ SQLite  │  │ /uploads │  │
                                    │  │  .db    │  │ (disco)  │  │
                                    │  └─────────┘  └──────────┘  │
                                    └──────────────────────────────┘
```

---

## Estructura del Proyecto

```
kanbanmql/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              ← Punto de entrada FastAPI
│   │   ├── config.py            ← Configuración (Pydantic BaseSettings)
│   │   ├── database.py          ← Engine SQLAlchemy + sesión
│   │   ├── seed.py              ← Datos iniciales
│   │   ├── models/              ← Modelos SQLAlchemy (8 archivos)
│   │   │   ├── user.py
│   │   │   ├── project.py
│   │   │   ├── task.py
│   │   │   ├── machine.py
│   │   │   ├── course.py
│   │   │   ├── exam.py
│   │   │   ├── maintenance.py
│   │   │   └── file.py
│   │   ├── schemas/             ← Schemas Pydantic (8 archivos)
│   │   │   ├── auth.py
│   │   │   ├── user.py
│   │   │   ├── project.py
│   │   │   ├── task.py
│   │   │   ├── machine.py
│   │   │   ├── course.py
│   │   │   ├── exam.py
│   │   │   ├── maintenance.py
│   │   │   └── file.py
│   │   ├── routers/             ← Endpoints API (9 archivos)
│   │   │   ├── auth.py
│   │   │   ├── users.py
│   │   │   ├── projects.py
│   │   │   ├── tasks.py
│   │   │   ├── machines.py
│   │   │   ├── courses.py
│   │   │   ├── exams.py
│   │   │   ├── maintenance.py
│   │   │   └── uploads.py
│   │   └── services/            ← Lógica de negocio
│   │       ├── auth_service.py  ← JWT + bcrypt
│   │       └── rbac.py          ← Control de acceso por rol
│   ├── uploads/                 ← Archivos subidos
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── client.js        ← Axios + interceptores JWT
│   │   ├── context/
│   │   │   └── AuthContext.jsx  ← Estado de autenticación
│   │   ├── components/
│   │   │   ├── Layout.jsx       ← Sidebar + header
│   │   │   ├── ProtectedRoute.jsx
│   │   │   ├── KanbanBoard.jsx  ← Tablero drag & drop
│   │   │   ├── KanbanBoard.css
│   │   │   └── Layout.css
│   │   ├── pages/
│   │   │   ├── LoginPage.jsx
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── ProjectsPage.jsx
│   │   │   ├── ProjectPage.jsx
│   │   │   ├── MachinesPage.jsx
│   │   │   ├── CoursesPage.jsx
│   │   │   ├── ExamsPage.jsx
│   │   │   ├── MaintenancePage.jsx
│   │   │   └── AdminPage.jsx
│   │   ├── App.jsx              ← Router principal
│   │   ├── main.jsx             ← Punto de entrada
│   │   └── index.css            ← Design system
│   ├── vite.config.js
│   └── package.json
└── docs/                        ← Esta documentación
```

---

## Decisiones de Diseño

### Backend

| Decisión | Razón |
|---|---|
| **FastAPI** | Framework moderno con validación automática (Pydantic), documentación Swagger integrada y alto rendimiento async |
| **SQLAlchemy ORM** | ORM maduro con soporte completo de relaciones, migraciones y queries complejas |
| **SQLite** | Simplicidad para desarrollo. Sin necesidad de instalar servidor DB externo |
| **bcrypt directo** | `passlib` tiene problemas de compatibilidad con Python 3.14 + bcrypt 5.x. Se usa bcrypt directamente |
| **JWT sin refresh token** | Simplificación inicial. Token de 30 min. Se puede añadir refresh token en el futuro |

### Frontend

| Decisión | Razón |
|---|---|
| **React + Vite** | Desarrollo rápido con HMR instantáneo. Ecosistema React maduro |
| **Vanilla CSS** | Control total del design system. Sin dependencia de frameworks CSS |
| **HTML5 Drag & Drop** | API nativa sin dependencias extra para el tablero Kanban |
| **Axios** | Interceptores para JWT automáticos. Manejo de errores centralizado |
| **Context API** | Suficiente para el estado de autenticación. Sin necesidad de Redux/Zustand |

---

## Flujo de Autenticación

```
1. Usuario envía email/password → POST /api/auth/login
2. Backend valida credenciales con bcrypt
3. Backend genera JWT con payload: { sub: email, role: "admin", exp: ... }
4. Frontend almacena token en localStorage
5. Cada request incluye header: Authorization: Bearer <token>
6. Backend decodifica JWT y extrae usuario actual (get_current_user)
7. Middleware RBAC verifica que el rol tiene permisos para el endpoint
```

---

## Flujo de Datos (Ejemplo: Mover Tarea)

```
1. Usuario arrastra tarea en KanbanBoard (drag & drop)
2. Frontend hace actualización optimista (UI inmediata)
3. PUT /api/tasks/{id}/move con { column, position }
4. Backend valida permisos (admin/direccion/tecnico)
5. Actualiza la tarea en SQLite
6. Responde con la tarea actualizada
7. Si hay error → Frontend revierte al estado anterior (rollback)
```

---

## Proxy de Desarrollo

Vite está configurado para hacer proxy de las peticiones `/api` y `/uploads` al backend:

```javascript
// vite.config.js
server: {
  port: 4301,
  proxy: {
    '/api': { target: 'http://localhost:3301' },
    '/uploads': { target: 'http://localhost:3301' },
  },
}
```

Esto permite que el frontend use rutas relativas (`/api/...`) sin problemas de CORS en desarrollo.
