# 🔐 Roles y Permisos

## Descripción de Roles

El sistema define **5 roles** con diferentes niveles de acceso:

### 🛡️ Administrador (`admin`)
Gestión completa del sistema, usuarios y permisos.

- Acceso total a todos los módulos
- Crear, editar y desactivar usuarios
- Asignar roles a usuarios
- Crear y gestionar proyectos, máquinas, cursos, exámenes y mantenimientos
- Ver todos los datos del sistema

### 📊 Dirección (`direccion`)
Supervisión del negocio con visión global de todos los proyectos.

- Ver todos los proyectos y su estado
- Crear y editar proyectos
- Asignar técnicos a proyectos
- Supervisar avance de tareas
- Gestionar máquinas, cursos y mantenimientos
- Ver resultados de exámenes

### 🔧 Técnico (`tecnico`)
Ejecución de tareas, instalaciones e intervenciones.

- Ver proyectos asignados
- Mover tareas en el tablero Kanban
- Crear y editar tareas
- Registrar mantenimientos realizados
- Crear cursos y exámenes
- Documentar intervenciones

### 👤 Cliente (`cliente`)
Acceso de solo lectura a sus propios proyectos.

- Ver únicamente sus proyectos asignados
- Ver el estado de las tareas
- Ver documentación del proyecto
- **No puede** modificar tareas ni proyectos
- **No puede** acceder a mantenimientos ni administración

### 👷 Operario (`operario`)
Participante en formaciones y exámenes.

- Acceder a cursos y formaciones
- Realizar exámenes tipo test
- Ver sus resultados
- Ver máquinas y su documentación
- **No puede** crear ni editar contenido
- **No puede** acceder a mantenimientos ni administración

---

## Matriz de Permisos

### Proyectos

| Acción | Admin | Dirección | Técnico | Cliente | Operario |
|---|:---:|:---:|:---:|:---:|:---:|
| Ver todos los proyectos | ✅ | ✅ | ❌ | ❌ | ❌ |
| Ver proyectos asignados | ✅ | ✅ | ✅ | ✅ | ✅ |
| Crear proyecto | ✅ | ✅ | ❌ | ❌ | ❌ |
| Editar proyecto | ✅ | ✅ | ❌ | ❌ | ❌ |
| Eliminar proyecto | ✅ | ❌ | ❌ | ❌ | ❌ |
| Asignar técnicos | ✅ | ✅ | ❌ | ❌ | ❌ |

### Tareas (Kanban)

| Acción | Admin | Dirección | Técnico | Cliente | Operario |
|---|:---:|:---:|:---:|:---:|:---:|
| Ver tareas del proyecto | ✅ | ✅ | ✅ | ✅ | ✅ |
| Crear tarea | ✅ | ✅ | ✅ | ❌ | ❌ |
| Editar tarea | ✅ | ✅ | ✅ | ❌ | ❌ |
| Mover tarea (drag & drop) | ✅ | ✅ | ✅ | ❌ | ❌ |
| Eliminar tarea | ✅ | ✅ | ❌ | ❌ | ❌ |

### Máquinas

| Acción | Admin | Dirección | Técnico | Cliente | Operario |
|---|:---:|:---:|:---:|:---:|:---:|
| Ver máquinas | ✅ | ✅ | ✅ | ✅ | ✅ |
| Crear máquina | ✅ | ✅ | ❌ | ❌ | ❌ |
| Editar máquina | ✅ | ✅ | ❌ | ❌ | ❌ |
| Añadir partes | ✅ | ✅ | ✅ | ❌ | ❌ |

### Cursos / Formaciones

| Acción | Admin | Dirección | Técnico | Cliente | Operario |
|---|:---:|:---:|:---:|:---:|:---:|
| Ver cursos | ✅ | ✅ | ✅ | ✅ | ✅ |
| Crear curso | ✅ | ✅ | ✅ | ❌ | ❌ |
| Añadir contenido | ✅ | ✅ | ✅ | ❌ | ❌ |
| Eliminar curso | ✅ | ❌ | ❌ | ❌ | ❌ |

### Exámenes

| Acción | Admin | Dirección | Técnico | Cliente | Operario |
|---|:---:|:---:|:---:|:---:|:---:|
| Ver exámenes | ✅ | ✅ | ✅ | ❌ | ✅ |
| Crear examen | ✅ | ✅ | ✅ | ❌ | ❌ |
| Añadir preguntas | ✅ | ✅ | ✅ | ❌ | ❌ |
| Realizar examen | ❌ | ❌ | ❌ | ❌ | ✅ |
| Ver resultados | ✅ | ✅ | ✅ | ❌ | ✅* |

> *Los operarios solo ven sus propios resultados.

### Mantenimientos

| Acción | Admin | Dirección | Técnico | Cliente | Operario |
|---|:---:|:---:|:---:|:---:|:---:|
| Ver mantenimientos | ✅ | ✅ | ✅ | ❌ | ❌ |
| Crear mantenimiento | ✅ | ✅ | ✅ | ❌ | ❌ |
| Registrar ejecución | ✅ | ✅ | ✅ | ❌ | ❌ |

### Administración

| Acción | Admin | Dirección | Técnico | Cliente | Operario |
|---|:---:|:---:|:---:|:---:|:---:|
| Gestión de usuarios | ✅ | ❌ | ❌ | ❌ | ❌ |
| Crear/editar usuarios | ✅ | ❌ | ❌ | ❌ | ❌ |
| Activar/desactivar usuarios | ✅ | ❌ | ❌ | ❌ | ❌ |
| Cambiar roles | ✅ | ❌ | ❌ | ❌ | ❌ |

---

## Jerarquía de Roles

El sistema RBAC (`rbac.py`) define una jerarquía donde los roles superiores heredan permisos:

```
admin
  └── direccion
        └── tecnico
              ├── cliente (rama independiente)
              └── operario (rama independiente)
```

Las funciones de control de acceso en el backend son:

| Función | Roles permitidos |
|---|---|
| `require_admin()` | admin |
| `require_direccion()` | admin, direccion |
| `require_tecnico()` | admin, direccion, tecnico |
| `require_any_role()` | Cualquier usuario autenticado |

---

## Navegación por Rol

El sidebar del frontend se adapta al rol del usuario:

| Página | Admin | Dirección | Técnico | Cliente | Operario |
|---|:---:|:---:|:---:|:---:|:---:|
| Dashboard | ✅ | ✅ | ✅ | ✅ | ✅ |
| Proyectos | ✅ | ✅ | ✅ | ✅ | ✅ |
| Máquinas | ✅ | ✅ | ✅ | ✅ | ✅ |
| Formaciones | ✅ | ✅ | ✅ | ✅ | ✅ |
| Exámenes | ✅ | ✅ | ✅ | ✅ | ✅ |
| Mantenimientos | ✅ | ✅ | ✅ | ❌ | ❌ |
| Administración | ✅ | ❌ | ❌ | ❌ | ❌ |
