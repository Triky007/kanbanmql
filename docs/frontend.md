# 🖥️ Frontend

## Tecnologías

| Tecnología | Uso |
|---|---|
| **React 19** | Biblioteca de UI |
| **Vite 8** | Build tool y dev server |
| **React Router DOM 7** | Routing SPA |
| **Axios** | HTTP client con interceptores |
| **Vanilla CSS** | Design system sin frameworks |

---

## Estructura de Archivos

```
frontend/src/
├── api/
│   └── client.js           ← Axios configurado con JWT
├── context/
│   └── AuthContext.jsx      ← Contexto de autenticación global
├── components/
│   ├── Layout.jsx           ← Sidebar + contenido principal
│   ├── Layout.css
│   ├── ProtectedRoute.jsx   ← Guard de rutas
│   ├── KanbanBoard.jsx      ← Tablero Kanban con drag & drop
│   └── KanbanBoard.css
├── pages/
│   ├── LoginPage.jsx        ← Página de login
│   ├── LoginPage.css
│   ├── DashboardPage.jsx    ← Panel de control
│   ├── DashboardPage.css
│   ├── ProjectsPage.jsx     ← Lista de proyectos
│   ├── ProjectPage.jsx      ← Detalle + Kanban
│   ├── ProjectPage.css
│   ├── MachinesPage.jsx     ← Máquinas y partes
│   ├── CoursesPage.jsx      ← Cursos y formaciones
│   ├── ExamsPage.jsx        ← Exámenes y evaluación
│   ├── MaintenancePage.jsx  ← Mantenimientos programados
│   └── AdminPage.jsx        ← Gestión de usuarios
├── App.jsx                  ← Router principal
├── main.jsx                 ← Punto de entrada
├── index.css                ← Design system global
└── App.css                  ← (vacío, estilos en index.css)
```

---

## Design System

El design system está definido en `index.css` con variables CSS. Tema oscuro industrial con glassmorphism.

### Variables Principales

```css
/* Colores base */
--bg-primary: hsl(220, 20%, 8%);     /* Fondo principal */
--bg-secondary: hsl(220, 15%, 12%);  /* Tarjetas, sidebar */
--bg-tertiary: hsl(220, 12%, 16%);   /* Elementos internos */

/* Acento */
--accent-primary: hsl(200, 85%, 50%);    /* Azul industrial */
--accent-secondary: hsl(170, 70%, 45%);  /* Verde-azulado */
--accent-gradient: linear-gradient(135deg, ...);  /* Gradiente */

/* Tipografía */
--font-family: 'Inter', sans-serif;
```

### Colores por Rol

| Rol | Variable | Color |
|---|---|---|
| Admin | `--role-admin` | Púrpura |
| Dirección | `--role-direccion` | Azul |
| Técnico | `--role-tecnico` | Verde |
| Cliente | `--role-cliente` | Naranja |
| Operario | `--role-operario` | Rosa |

### Colores por Prioridad

| Prioridad | Variable | Color |
|---|---|---|
| Urgente | `--priority-urgente` | Rojo |
| Alta | `--priority-alta` | Naranja |
| Media | `--priority-media` | Amarillo |
| Baja | `--priority-baja` | Verde |

### Colores por Columna Kanban

| Columna | Variable | Color |
|---|---|---|
| Pendiente | `--col-pendiente` | Gris |
| Preparación | `--col-preparacion` | Naranja |
| Instalación | `--col-instalacion` | Azul |
| Pruebas | `--col-pruebas` | Púrpura |
| Completado | `--col-completado` | Verde |

### Componentes CSS Disponibles

| Componente | Clases |
|---|---|
| **Botones** | `.btn`, `.btn-primary`, `.btn-danger`, `.btn-sm`, `.btn-lg` |
| **Inputs** | `.input`, `.textarea`, `.select`, `.form-group`, `.form-label` |
| **Tarjetas** | `.card`, `.card-glass` |
| **Badges** | `.badge`, `.badge-role-*`, `.badge-priority-*`, `.badge-status-*` |
| **Modal** | `.modal-overlay`, `.modal-content`, `.modal-header`, `.modal-close` |
| **Tabla** | `.table-container`, `table`, `th`, `td` |
| **Progreso** | `.progress-bar`, `.progress-fill` |
| **Toast** | `.toast`, `.toast-success`, `.toast-error` |
| **Skeleton** | `.skeleton` (loading placeholder) |
| **Empty** | `.empty-state`, `.empty-state-icon`, `.empty-state-text` |

### Animaciones

| Clase | Efecto |
|---|---|
| `.animate-fade-in` | Fade in |
| `.animate-slide-up` | Slide desde abajo |
| `.animate-scale-in` | Escala desde 0.95 |

---

## Rutas

| Ruta | Componente | Roles | Descripción |
|---|---|---|---|
| `/login` | LoginPage | Público | Inicio de sesión |
| `/` | DashboardPage | Todos | Panel de control |
| `/projects` | ProjectsPage | Todos | Lista de proyectos |
| `/projects/:id` | ProjectPage | Todos | Detalle + Kanban |
| `/machines` | MachinesPage | Todos | Gestión de máquinas |
| `/courses` | CoursesPage | Todos | Cursos y formaciones |
| `/exams` | ExamsPage | Todos | Exámenes |
| `/maintenance` | MaintenancePage | Admin, Dir., Téc. | Mantenimientos |
| `/admin` | AdminPage | Admin | Gestión de usuarios |

---

## Autenticación en Frontend

### AuthContext

El contexto de autenticación (`AuthContext.jsx`) proporciona:

```javascript
const { user, token, isAuthenticated, login, logout, hasRole } = useAuth();
```

| Propiedad/Método | Tipo | Descripción |
|---|---|---|
| `user` | Object | Datos del usuario actual |
| `token` | String | JWT token |
| `isAuthenticated` | Boolean | Si hay sesión activa |
| `loading` | Boolean | Cargando estado inicial |
| `login(email, password)` | Function | Iniciar sesión |
| `logout()` | Function | Cerrar sesión |
| `hasRole(roles[])` | Function | Verificar si el usuario tiene alguno de los roles |

### Interceptores Axios

El cliente API (`client.js`) tiene dos interceptores:

1. **Request:** Añade automáticamente `Authorization: Bearer <token>` a cada petición
2. **Response:** Si recibe `401`, limpia localStorage y redirige a `/login`

### ProtectedRoute

Guard de rutas que verifica:
1. Si el usuario está autenticado → si no, redirige a `/login`
2. Si el usuario tiene el rol requerido → si no, muestra pantalla "Sin permisos"

```jsx
<ProtectedRoute roles={['admin']}>
  <AdminPage />
</ProtectedRoute>
```

---

## Componentes Principales

### KanbanBoard

Tablero Kanban con 5 columnas y drag & drop nativo HTML5.

**Props:**
| Prop | Tipo | Descripción |
|---|---|---|
| `tasks` | Array | Lista de tareas |
| `onMoveTask` | Function | Callback al mover una tarea |
| `onCreateTask` | Function | Callback al crear una tarea |
| `canEdit` | Boolean | Si el usuario puede editar |
| `projectId` | Number | ID del proyecto |

**Funcionamiento del Drag & Drop:**
1. `onDragStart` → Guarda referencia a la tarea arrastrada
2. `onDragOver` → Resalta la columna destino
3. `onDrop` → Llama a `onMoveTask(taskId, newColumn, newPosition)`
4. Actualización optimista → Actualiza UI inmediatamente, rollback si falla

### Layout

Layout principal con sidebar colapsable:
- Sidebar fijo con navegación filtrada por rol
- Avatar de usuario con badge de rol
- Botón de colapsar/expandir
- Responsive: En móvil se muestra solo iconos

---

## Páginas

### LoginPage
- Formulario con email y contraseña
- Fondo con gradiente animado y grid
- Tarjeta glassmorphism centrada
- Spinner de carga durante login
- Credenciales demo visibles

### DashboardPage
- Estadísticas en tarjetas (proyectos, tareas, cursos, exámenes)
- Barra de progreso general
- Grid de proyectos recientes con enlaces
- Saludo personalizado con fecha

### ProjectsPage
- Grid de tarjetas de proyecto
- Modal de creación con selector de cliente
- Avatares de técnicos asignados
- Barras de progreso por proyecto

### ProjectPage
- Cabecera con metadata del proyecto
- Tablero Kanban completo
- Modal de creación de tareas

### MachinesPage
- Grid de tarjetas de máquinas
- Modal de detalle con partes
- Modal de crear máquina/parte

### CoursesPage
- Grid de cursos con tipo (formación/informativo)
- Modal de detalle con secciones de contenido
- Modales de creación

### ExamsPage
- Lista de exámenes disponibles
- Interfaz de examen tipo test interactiva
- Pantalla de resultado con animación
- Modales de creación de examen/preguntas

### MaintenancePage
- Selector de máquina (panel izquierdo)
- Lista de mantenimientos con color según urgencia
- Historial de ejecuciones
- Modales de creación y registro

### AdminPage
- Estadísticas por rol (filtrables)
- Tabla de usuarios con acciones
- Modales de crear/editar usuario
- Activar/desactivar usuarios
