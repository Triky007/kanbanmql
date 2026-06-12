# 📡 API Reference

Todos los endpoints están bajo el prefijo `/api`. La documentación interactiva Swagger está disponible en http://localhost:3301/docs.

---

## Autenticación

Todos los endpoints (excepto login y health) requieren el header:

```
Authorization: Bearer <jwt_token>
```

---

## Auth

### `POST /api/auth/login`

Iniciar sesión y obtener token JWT.

**Body:**
```json
{
  "email": "admin@kanbanmql.com",
  "password": "admin123"
}
```

**Respuesta 200:**
```json
{
  "access_token": "eyJhbG...",
  "token_type": "bearer",
  "role": "admin",
  "user_id": 1,
  "full_name": "Administrador Sistema"
}
```

**Errores:** `401` credenciales inválidas, `403` usuario inactivo.

---

### `GET /api/auth/me`

Obtener datos del usuario autenticado.

**Respuesta 200:**
```json
{
  "id": 1,
  "email": "admin@kanbanmql.com",
  "full_name": "Administrador Sistema",
  "role": "admin",
  "is_active": true,
  "created_at": "2026-01-01T00:00:00"
}
```

---

## Usuarios

> Requiere rol: **admin**

### `GET /api/users`

Listar todos los usuarios.

**Query params:**
- `role` (opcional): Filtrar por rol (`admin`, `direccion`, `tecnico`, `cliente`, `operario`)

**Respuesta:** Array de usuarios.

---

### `POST /api/users`

Crear nuevo usuario.

**Body:**
```json
{
  "email": "nuevo@empresa.com",
  "full_name": "Nombre Completo",
  "password": "contraseña123",
  "role": "tecnico"
}
```

---

### `PUT /api/users/{id}`

Actualizar usuario existente.

**Body:** Campos a actualizar (email, full_name, password, role, is_active).

---

### `DELETE /api/users/{id}`

Desactivar usuario (soft delete — pone `is_active = false`).

---

## Proyectos

### `GET /api/projects`

Listar proyectos accesibles según el rol:
- **admin/direccion:** Todos los proyectos
- **tecnico:** Solo proyectos asignados
- **cliente:** Solo sus proyectos
- **operario:** Proyectos visibles

**Respuesta:**
```json
[
  {
    "id": 1,
    "name": "Instalación Línea A",
    "description": "...",
    "status": "activo",
    "location": "Nave 3, Madrid",
    "machine_type": "CNC",
    "client": { "id": 5, "full_name": "Cliente Demo" },
    "technicians": [
      { "id": 3, "full_name": "Técnico Demo" }
    ],
    "task_count": 8,
    "completed_count": 3,
    "created_at": "2026-01-01T00:00:00"
  }
]
```

---

### `POST /api/projects`

> Requiere: admin, direccion

Crear nuevo proyecto.

**Body:**
```json
{
  "name": "Nuevo Proyecto",
  "description": "Descripción del proyecto",
  "location": "Ubicación",
  "machine_type": "Tipo de maquinaria",
  "client_id": 5
}
```

---

### `GET /api/projects/{id}`

Obtener detalle de un proyecto.

---

### `PUT /api/projects/{id}`

> Requiere: admin, direccion

Actualizar proyecto.

---

### `DELETE /api/projects/{id}`

> Requiere: admin

Eliminar proyecto.

---

### `POST /api/projects/{id}/technicians`

> Requiere: admin, direccion

Asignar técnico al proyecto.

**Body:**
```json
{ "technician_id": 3 }
```

---

## Tareas

### `GET /api/projects/{project_id}/tasks`

Listar tareas de un proyecto, ordenadas por columna y posición.

**Respuesta:**
```json
[
  {
    "id": 1,
    "title": "Preparar cimentación",
    "description": "...",
    "column": "pendiente",
    "position": 0,
    "priority": "alta",
    "technicians": [],
    "comment_count": 0,
    "created_at": "2026-01-01T00:00:00"
  }
]
```

---

### `POST /api/projects/{project_id}/tasks`

> Requiere: admin, direccion, tecnico

Crear tarea en un proyecto.

**Body:**
```json
{
  "title": "Instalar motor principal",
  "description": "Descripción detallada",
  "column": "pendiente",
  "priority": "alta"
}
```

**Columnas válidas:** `pendiente`, `preparacion`, `instalacion`, `pruebas`, `completado`

**Prioridades válidas:** `baja`, `media`, `alta`, `urgente`

---

### `PUT /api/tasks/{id}/move`

> Requiere: admin, direccion, tecnico

Mover tarea a otra columna del Kanban.

**Body:**
```json
{
  "column": "instalacion",
  "position": 2
}
```

---

### `PUT /api/tasks/{id}`

> Requiere: admin, direccion, tecnico

Actualizar datos de una tarea.

---

### `DELETE /api/tasks/{id}`

> Requiere: admin, direccion

Eliminar tarea.

---

### `POST /api/tasks/{id}/technicians`

> Requiere: admin, direccion

Asignar técnico a una tarea.

**Body:**
```json
{ "technician_id": 3 }
```

---

## Máquinas

### `GET /api/machines`

Listar todas las máquinas.

**Respuesta:**
```json
[
  {
    "id": 1,
    "name": "Centro de Mecanizado CNC-500",
    "model": "CNC-500X",
    "serial_number": "SN-2024-001",
    "manufacturer": "MQL Industrial",
    "description": "...",
    "parts": [
      { "id": 1, "name": "Husillo", "description": "...", "course_count": 0, "file_count": 0 }
    ],
    "course_count": 2,
    "maintenance_count": 3
  }
]
```

---

### `POST /api/machines`

> Requiere: admin, direccion

Crear nueva máquina.

**Body:**
```json
{
  "name": "Torno CNC",
  "model": "TC-200",
  "serial_number": "SN-2024-002",
  "manufacturer": "Fabricante",
  "description": "Torno de control numérico"
}
```

---

### `GET /api/machines/{id}`

Obtener detalle de una máquina con partes.

---

### `POST /api/machines/{id}/parts`

> Requiere: admin, direccion, tecnico

Añadir parte a una máquina.

**Body:**
```json
{
  "name": "Motor eléctrico",
  "description": "Motor principal de 5kW"
}
```

---

## Cursos / Formaciones

### `GET /api/courses`

Listar todos los cursos.

---

### `POST /api/courses`

> Requiere: admin, direccion, tecnico

Crear nuevo curso.

**Body:**
```json
{
  "title": "Seguridad en máquinas CNC",
  "description": "Curso de seguridad para operarios",
  "course_type": "formacion"
}
```

**Tipos:** `formacion`, `informativo`

---

### `GET /api/courses/{id}`

Obtener detalle del curso con contenido y secciones.

---

### `POST /api/courses/{id}/content`

> Requiere: admin, direccion, tecnico

Añadir sección de contenido al curso.

**Body:**
```json
{
  "title": "Introducción a la seguridad",
  "content_text": "Contenido en texto de la sección...",
  "position": 0
}
```

---

## Exámenes

### `GET /api/exams`

Listar todos los exámenes disponibles.

---

### `POST /api/exams`

> Requiere: admin, direccion, tecnico

Crear nuevo examen.

**Body:**
```json
{
  "title": "Examen de Seguridad CNC",
  "course_id": 1,
  "passing_score": 70
}
```

---

### `GET /api/exams/{id}`

Obtener examen con todas sus preguntas (sin respuestas correctas para operarios).

---

### `POST /api/exams/{id}/questions`

> Requiere: admin, direccion, tecnico

Añadir pregunta al examen.

**Body:**
```json
{
  "question_text": "¿Cuál es el EPI obligatorio?",
  "option_a": "Gafas de protección",
  "option_b": "Corbata",
  "option_c": "Reloj",
  "option_d": "Pulsera",
  "correct_option": "a",
  "position": 0
}
```

---

### `POST /api/exams/{id}/submit`

> Requiere: operario

Enviar respuestas del examen para evaluación.

**Body:**
```json
{
  "answers": {
    "1": "a",
    "2": "c",
    "3": "b"
  }
}
```

**Respuesta:**
```json
{
  "score": 85,
  "passed": true,
  "total_questions": 10,
  "correct_answers": 8
}
```

---

## Mantenimientos

> Requiere: admin, direccion, tecnico

### `GET /api/machines/{machine_id}/maintenance`

Listar mantenimientos programados para una máquina.

---

### `POST /api/machines/{machine_id}/maintenance`

Crear nuevo mantenimiento programado.

**Body:**
```json
{
  "title": "Cambio de aceite",
  "description": "Cambio de aceite del husillo principal",
  "frequency": "mensual",
  "next_due": "2026-02-01"
}
```

**Frecuencias:** `unico`, `diario`, `semanal`, `mensual`, `trimestral`, `anual`

---

### `POST /api/maintenance/{id}/log`

Registrar ejecución de un mantenimiento.

**Body:**
```json
{
  "notes": "Aceite cambiado. Sin anomalías."
}
```

---

## Archivos / Uploads

### `POST /api/uploads`

> Requiere: admin, direccion, tecnico

Subir un archivo adjunto.

**Content-Type:** `multipart/form-data`

**Form fields:**
- `file`: El archivo a subir
- `task_id` (opcional): ID de la tarea asociada
- `machine_id` (opcional): ID de la máquina asociada
- `course_id` (opcional): ID del curso asociado

**Respuesta:**
```json
{
  "id": 1,
  "filename": "plano_instalacion.pdf",
  "file_path": "/uploads/abc123_plano_instalacion.pdf",
  "file_size": 245000,
  "content_type": "application/pdf",
  "uploaded_at": "2026-01-01T00:00:00"
}
```

---

## Health Check

### `GET /api/health`

Sin autenticación. Verifica que el backend está activo.

**Respuesta:**
```json
{
  "status": "ok",
  "app": "KanbanMQL"
}
```

---

## Códigos de Error

| Código | Significado |
|---|---|
| `200` | OK |
| `201` | Creado |
| `400` | Petición inválida (datos faltantes o incorrectos) |
| `401` | No autenticado (token JWT inválido o expirado) |
| `403` | Sin permisos (rol insuficiente) |
| `404` | Recurso no encontrado |
| `422` | Error de validación (Pydantic) |
| `500` | Error interno del servidor |
