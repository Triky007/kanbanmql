# 🗃️ Modelos de Datos

## Diagrama de Relaciones

```
┌──────────┐     ┌───────────────┐     ┌──────────┐
│   User   │────<│ProjectTechnician│>────│ Project  │
│          │     └───────────────┘     │          │
│ id       │                           │ id       │
│ email    │──────── client_id ───────>│ name     │
│ full_name│                           │ status   │
│ role     │     ┌───────────────┐     │ location │
│ password │────<│ TaskTechnician│     └────┬─────┘
│ is_active│     └──────┬────────┘          │
└─────┬────┘            │              ┌────▼─────┐
      │           ┌─────▼──────┐       │  Task    │
      │           │  Task      │       │ id       │
      │           │  (Kanban)  │<──────│ title    │
      │           │            │       │ column   │
      │           └────────────┘       │ priority │
      │                                │ position │
      │                                └──────────┘
      │
      │           ┌────────────┐     ┌────────────┐
      │           │  Machine   │────<│ MachinePart│
      │           │ id, name   │     │ id, name   │
      │           │ model      │     │ description│
      │           │ serial_no  │     └────────────┘
      │           └──────┬─────┘
      │                  │
      │           ┌──────▼──────┐     ┌─────────────┐
      │           │ Maintenance │────<│MaintenanceLog│
      │           │ id, title   │     │ id, notes    │
      │           │ frequency   │     │ performed_at │
      │           │ next_due    │     │ performed_by │
      │           └─────────────┘     └──────────────┘
      │
      │           ┌────────────┐     ┌──────────────┐
      │           │  Course    │────<│CourseContent  │
      │           │ id, title  │     │ id, title     │
      │           │ course_type│     │ content_text  │
      │           └──────┬─────┘     │ position      │
      │                  │           └───────────────┘
      │           ┌──────▼──────┐
      │           │   Exam      │
      │           │ id, title   │
      │           │ passing_score│
      │           └──────┬──────┘
      │                  │
      │           ┌──────▼──────┐     ┌─────────────┐
      │           │ ExamQuestion│     │  ExamResult  │
      └──────────>│ question_text│    │ score        │
                  │ options a-d │     │ passed       │
                  │ correct_opt │     │ user_id      │
                  └─────────────┘     └──────────────┘
      
      ┌─────────────────┐
      │ FileAttachment   │  (Polimórfico)
      │ id, filename     │
      │ file_path        │
      │ task_id (FK?)    │
      │ machine_id (FK?) │
      │ course_id (FK?)  │
      │ uploaded_by      │
      └──────────────────┘
```

---

## Detalle de Modelos

### User

Tabla: `users`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK, autoincrement | Identificador único |
| `email` | String(255) | Unique, not null | Correo electrónico |
| `full_name` | String(255) | Not null | Nombre completo |
| `hashed_password` | String(255) | Not null | Hash bcrypt de la contraseña |
| `role` | String(20) | Not null | `admin`, `direccion`, `tecnico`, `cliente`, `operario` |
| `is_active` | Boolean | Default: true | Estado del usuario |
| `created_at` | DateTime | Auto | Fecha de creación |
| `updated_at` | DateTime | Auto | Última actualización |

**Relaciones:**
- `projects_as_client` → Projects (como cliente)
- `projects_as_technician` → Projects (como técnico, M2M)
- `tasks_as_technician` → Tasks (M2M)
- `maintenance_logs` → MaintenanceLogs (como ejecutor)
- `exam_results` → ExamResults

---

### Project

Tabla: `projects`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `name` | String(255) | Not null | Nombre del proyecto |
| `description` | Text | Nullable | Descripción detallada |
| `status` | String(20) | Default: `activo` | `activo`, `completado`, `pausado` |
| `location` | String(255) | Nullable | Ubicación física |
| `machine_type` | String(255) | Nullable | Tipo de maquinaria |
| `client_id` | Integer | FK → users.id | Cliente asignado |
| `created_at` | DateTime | Auto | Fecha de creación |
| `updated_at` | DateTime | Auto | Última actualización |

**Relaciones:**
- `client` → User (N:1)
- `technicians` → Users (M2M vía `project_technicians`)
- `tasks` → Tasks (1:N)

**Campos calculados (en schema):**
- `task_count`: Número total de tareas
- `completed_count`: Tareas en columna `completado`

---

### Task

Tabla: `tasks`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `title` | String(255) | Not null | Título de la tarea |
| `description` | Text | Nullable | Descripción |
| `column` | String(20) | Not null | Columna Kanban |
| `position` | Integer | Default: 0 | Posición dentro de la columna |
| `priority` | String(20) | Default: `media` | Prioridad |
| `project_id` | Integer | FK → projects.id | Proyecto padre |
| `created_at` | DateTime | Auto | Fecha de creación |
| `updated_at` | DateTime | Auto | Última actualización |

**Columnas Kanban válidas:**

| Valor | Significado | Icono |
|---|---|---|
| `pendiente` | Tarea por hacer | ⏳ |
| `preparacion` | En fase de preparación | 📋 |
| `instalacion` | En fase de instalación | 🔧 |
| `pruebas` | En fase de pruebas | 🧪 |
| `completado` | Tarea finalizada | ✅ |

**Prioridades válidas:**

| Valor | Color en UI |
|---|---|
| `urgente` | Rojo |
| `alta` | Naranja |
| `media` | Amarillo |
| `baja` | Verde |

**Relaciones:**
- `project` → Project (N:1)
- `technicians` → Users (M2M vía `task_technicians`)
- `files` → FileAttachments (1:N)

---

### Machine

Tabla: `machines`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `name` | String(255) | Not null | Nombre de la máquina |
| `model` | String(255) | Nullable | Modelo |
| `serial_number` | String(255) | Nullable | Número de serie |
| `manufacturer` | String(255) | Nullable | Fabricante |
| `description` | Text | Nullable | Descripción |
| `created_at` | DateTime | Auto | Fecha de creación |

**Relaciones:**
- `parts` → MachineParts (1:N)
- `maintenances` → Maintenances (1:N)
- `files` → FileAttachments (1:N)

---

### MachinePart

Tabla: `machine_parts`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `name` | String(255) | Not null | Nombre de la parte |
| `description` | Text | Nullable | Descripción |
| `machine_id` | Integer | FK → machines.id | Máquina padre |

**Relaciones:**
- `machine` → Machine (N:1)
- `files` → FileAttachments (1:N)

---

### Course

Tabla: `courses`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `title` | String(255) | Not null | Título del curso |
| `description` | Text | Nullable | Descripción |
| `course_type` | String(20) | Not null | `formacion` o `informativo` |
| `machine_id` | Integer | FK → machines.id | Máquina asociada (opcional) |
| `machine_part_id` | Integer | FK → machine_parts.id | Parte asociada (opcional) |
| `created_at` | DateTime | Auto | Fecha de creación |

**Relaciones:**
- `contents` → CourseContents (1:N)
- `exams` → Exams (1:N)
- `machine` → Machine (N:1, opcional)
- `files` → FileAttachments (1:N)

---

### CourseContent

Tabla: `course_contents`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `title` | String(255) | Not null | Título de la sección |
| `content_text` | Text | Nullable | Contenido textual |
| `position` | Integer | Default: 0 | Orden de la sección |
| `course_id` | Integer | FK → courses.id | Curso padre |

---

### Exam

Tabla: `exams`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `title` | String(255) | Not null | Título del examen |
| `passing_score` | Integer | Default: 70 | Porcentaje mínimo para aprobar |
| `course_id` | Integer | FK → courses.id | Curso asociado |
| `created_at` | DateTime | Auto | Fecha de creación |

**Relaciones:**
- `questions` → ExamQuestions (1:N)
- `results` → ExamResults (1:N)
- `course` → Course (N:1)

---

### ExamQuestion

Tabla: `exam_questions`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `question_text` | Text | Not null | Texto de la pregunta |
| `option_a` | String(500) | Not null | Opción A |
| `option_b` | String(500) | Not null | Opción B |
| `option_c` | String(500) | Not null | Opción C |
| `option_d` | String(500) | Not null | Opción D |
| `correct_option` | String(1) | Not null | Respuesta correcta (`a`, `b`, `c`, `d`) |
| `position` | Integer | Default: 0 | Orden en el examen |
| `exam_id` | Integer | FK → exams.id | Examen padre |

---

### ExamResult

Tabla: `exam_results`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `score` | Float | Not null | Puntuación obtenida (%) |
| `passed` | Boolean | Not null | Si aprobó o no |
| `user_id` | Integer | FK → users.id | Operario que realizó el examen |
| `exam_id` | Integer | FK → exams.id | Examen realizado |
| `completed_at` | DateTime | Auto | Fecha de realización |

---

### Maintenance

Tabla: `maintenances`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `title` | String(255) | Not null | Título del mantenimiento |
| `description` | Text | Nullable | Descripción |
| `frequency` | String(20) | Not null | Frecuencia |
| `next_due` | DateTime | Nullable | Próxima fecha programada |
| `machine_id` | Integer | FK → machines.id | Máquina asociada |
| `created_at` | DateTime | Auto | Fecha de creación |

**Frecuencias válidas:**

| Valor | Significado |
|---|---|
| `unico` | Se realiza una sola vez |
| `diario` | Cada día |
| `semanal` | Cada semana |
| `mensual` | Cada mes |
| `trimestral` | Cada 3 meses |
| `anual` | Cada año |

**Relaciones:**
- `machine` → Machine (N:1)
- `logs` → MaintenanceLogs (1:N)

---

### MaintenanceLog

Tabla: `maintenance_logs`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `notes` | Text | Nullable | Notas del trabajo realizado |
| `performed_at` | DateTime | Auto | Fecha de ejecución |
| `performed_by` | Integer | FK → users.id | Técnico que lo realizó |
| `maintenance_id` | Integer | FK → maintenances.id | Mantenimiento registrado |

---

### FileAttachment

Tabla: `file_attachments`

| Campo | Tipo | Restricciones | Descripción |
|---|---|---|---|
| `id` | Integer | PK | Identificador |
| `filename` | String(255) | Not null | Nombre original del archivo |
| `file_path` | String(500) | Not null | Ruta en disco |
| `file_size` | Integer | Nullable | Tamaño en bytes |
| `content_type` | String(100) | Nullable | MIME type |
| `uploaded_by` | Integer | FK → users.id | Usuario que subió el archivo |
| `task_id` | Integer | FK → tasks.id | Tarea asociada (nullable) |
| `machine_id` | Integer | FK → machines.id | Máquina asociada (nullable) |
| `course_id` | Integer | FK → courses.id | Curso asociado (nullable) |
| `machine_part_id` | Integer | FK → machine_parts.id | Parte asociada (nullable) |
| `uploaded_at` | DateTime | Auto | Fecha de subida |

> **Nota:** Este modelo usa FKs nullables para lograr polimorfismo. Un archivo se vincula a exactamente una entidad (tarea, máquina, curso o parte) según qué FK tiene valor.

---

## Tablas de Asociación (Many-to-Many)

### project_technicians

| Campo | Tipo | FK |
|---|---|---|
| `project_id` | Integer | → projects.id |
| `user_id` | Integer | → users.id |

### task_technicians

| Campo | Tipo | FK |
|---|---|---|
| `task_id` | Integer | → tasks.id |
| `user_id` | Integer | → users.id |
