# 📘 Guía de Uso

Manual de usuario organizado por flujos de trabajo.

---

## 1. Acceso al Sistema

### Iniciar Sesión

1. Acceder a http://localhost:4301
2. Introducir **email** y **contraseña**
3. Hacer clic en **Iniciar Sesión**
4. El sistema redirige al **Dashboard** según tu rol

> 💡 La sesión dura 30 minutos. Si caduca, el sistema redirige automáticamente al login.

### Cerrar Sesión

1. En la barra lateral, hacer clic en **🚪 Salir**
2. Se borra el token y se redirige al login

---

## 2. Dashboard

Al iniciar sesión, se muestra el panel de control con:

- **Estadísticas rápidas:** Proyectos activos, tareas completadas, cursos, exámenes
- **Barra de progreso global:** Porcentaje de tareas completadas
- **Proyectos recientes:** Acceso rápido a los últimos proyectos

---

## 3. Gestión de Proyectos

### Crear un Proyecto

> Disponible para: Admin, Dirección

1. Ir a **Proyectos** en el sidebar
2. Clic en **+ Nuevo Proyecto**
3. Rellenar los datos:
   - **Nombre** (obligatorio)
   - **Descripción**
   - **Ubicación** (planta, nave, dirección)
   - **Tipo de maquinaria**
   - **Cliente** (seleccionar de la lista)
4. Clic en **Crear Proyecto**

### Ver Proyectos

Cada proyecto muestra:
- Estado (activo/completado/pausado)
- Progreso de tareas (barra)
- Ubicación
- Cliente asignado
- Técnicos asignados (avatares)

### Acceder al Tablero Kanban

1. Clic sobre una tarjeta de proyecto
2. Se abre la vista de detalle con el **tablero Kanban**

---

## 4. Tablero Kanban

El tablero tiene **5 columnas** que representan el flujo de trabajo de una instalación:

| Columna | Significado |
|---|---|
| ⏳ **Pendiente** | Tareas por comenzar |
| 📋 **En Preparación** | Preparando materiales y logística |
| 🔧 **En Instalación** | Instalación física en curso |
| 🧪 **En Pruebas** | Pruebas de funcionamiento |
| ✅ **Completado** | Tarea finalizada |

### Crear una Tarea

> Disponible para: Admin, Dirección, Técnico

1. Clic en **+ Añadir tarea** al final de cualquier columna
2. Rellenar:
   - **Título** (obligatorio)
   - **Descripción**
   - **Prioridad** (baja, media, alta, urgente)
3. Clic en **Crear Tarea**

### Mover Tareas (Drag & Drop)

> Disponible para: Admin, Dirección, Técnico

1. **Arrastrar** una tarjeta de tarea
2. **Soltar** en la columna destino
3. La tarea se mueve automáticamente
4. Si hay un error de red, la tarea vuelve a su posición original

### Prioridades

Las tareas tienen un borde lateral coloreado por prioridad:
- 🔴 **Urgente** — Requiere atención inmediata
- 🟠 **Alta** — Importante
- 🟡 **Media** — Normal
- 🟢 **Baja** — Cuando sea posible

---

## 5. Máquinas

### Registrar una Máquina

> Disponible para: Admin, Dirección

1. Ir a **Máquinas** en el sidebar
2. Clic en **+ Nueva Máquina**
3. Rellenar:
   - **Nombre** (obligatorio)
   - **Modelo**
   - **Nº de serie**
   - **Fabricante**
   - **Descripción**
4. Clic en **Crear**

### Ver Detalle de Máquina

1. Clic sobre una tarjeta de máquina
2. Se muestra un modal con:
   - Datos de la máquina
   - **Partes** registradas
   - Contadores de cursos y mantenimientos asociados

### Añadir Partes

> Disponible para: Admin, Dirección, Técnico

1. Abrir el detalle de una máquina
2. Clic en **+ Añadir Parte**
3. Introducir nombre y descripción
4. Clic en **Añadir Parte**

Las partes de una máquina pueden tener cursos informativos y documentación asociada.

---

## 6. Cursos y Formaciones

### Crear un Curso

> Disponible para: Admin, Dirección, Técnico

1. Ir a **Formaciones** en el sidebar
2. Clic en **+ Nuevo Curso**
3. Rellenar:
   - **Título** (obligatorio)
   - **Descripción**
   - **Tipo**: Formación (obligatorio para operarios) o Informativo
4. Clic en **Crear Curso**

### Añadir Contenido

1. Clic sobre un curso para abrirlo
2. Clic en **+ Añadir Sección**
3. Rellenar título y contenido textual
4. Clic en **Añadir**

Las secciones se muestran numeradas y en orden.

### Tipos de Curso

| Tipo | Icono | Uso |
|---|---|---|
| **Formación** | 🎓 | Cursos obligatorios con examen asociado |
| **Informativo** | ℹ️ | Documentación y guías de referencia |

---

## 7. Exámenes

### Crear un Examen

> Disponible para: Admin, Dirección, Técnico

1. Ir a **Exámenes** en el sidebar
2. Clic en **+ Nuevo Examen**
3. Rellenar:
   - **Título**
   - **Curso asociado** (seleccionar de la lista)
   - **Nota mínima** (% para aprobar, por defecto 70%)
4. Clic en **Crear Examen**

### Añadir Preguntas

1. En la tarjeta del examen, clic en **+ Pregunta**
2. Rellenar:
   - Texto de la pregunta
   - Opciones A, B, C y D
   - Respuesta correcta
3. Clic en **Añadir Pregunta**

### Realizar un Examen (Operarios)

> Solo disponible para: Operario

1. Ir a **Exámenes**
2. Clic en **Realizar Examen** en el examen deseado
3. Se muestra una interfaz interactiva:
   - Barra de progreso superior
   - Preguntas numeradas con opciones tipo radio
   - Seleccionar la respuesta para cada pregunta
4. Clic en **Enviar Examen** (solo se activa al responder todas)
5. Se muestra el **resultado**:
   - Puntuación obtenida (%)
   - Si ha aprobado o no
   - Animación de éxito/error

---

## 8. Mantenimientos

> Disponible para: Admin, Dirección, Técnico

### Programar un Mantenimiento

1. Ir a **Mantenimientos** en el sidebar
2. Seleccionar una **máquina** del panel izquierdo
3. Clic en **+ Nuevo**
4. Rellenar:
   - **Título** (ej: "Cambio de aceite")
   - **Descripción**
   - **Frecuencia**: Único, diario, semanal, mensual, trimestral, anual
   - **Próxima fecha** (fecha del próximo mantenimiento)
5. Clic en **Crear**

### Registrar un Mantenimiento Ejecutado

1. En la tarjeta del mantenimiento, clic en **✅ Registrar**
2. Escribir las **notas** del trabajo realizado
3. Clic en **Registrar**

El registro queda asociado al técnico que lo realizó y con la fecha actual.

### Indicadores de Urgencia

Los mantenimientos cambian de color según la proximidad de la fecha:
- 🟢 **Verde** — Más de 7 días hasta la fecha
- 🟠 **Naranja** — Menos de 7 días
- 🔴 **Rojo** — Fecha vencida

---

## 9. Administración

> Solo disponible para: Admin

### Panel de Administración

1. Ir a **Administración** en el sidebar
2. Se muestran:
   - **Estadísticas por rol** (clicables para filtrar)
   - **Tabla de usuarios** con nombre, email, rol, estado y fecha

### Crear un Usuario

1. Clic en **+ Nuevo Usuario**
2. Rellenar:
   - Nombre completo
   - Email
   - Contraseña
   - Rol (Administrador, Dirección, Técnico, Cliente, Operario)
3. Clic en **Crear Usuario**

### Editar un Usuario

1. En la tabla, clic en el botón **✏️** del usuario
2. Modificar los campos deseados
3. Para cambiar la contraseña, rellenar el campo "Nueva contraseña"
4. Clic en **Guardar Cambios**

### Desactivar/Activar un Usuario

1. En la tabla, clic en el botón **🚫** (desactivar) o **✅** (activar)
2. Los usuarios desactivados no pueden iniciar sesión

---

## 10. Atajos y Consejos

| Tip | Descripción |
|---|---|
| **Colapsar sidebar** | Clic en la flecha `←` para más espacio |
| **Filtrar usuarios por rol** | En Admin, clic en las tarjetas de estadísticas |
| **Acceso rápido a proyectos** | Clic en las tarjetas del Dashboard |
| **Swagger** | http://localhost:3301/docs para probar la API directamente |
| **Credenciales demo** | admin@kanbanmql.com / admin123 |
