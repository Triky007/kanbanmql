# 🚀 Guía de Instalación

## Requisitos Previos

| Requisito | Versión mínima |
|---|---|
| Python | 3.10+ |
| Node.js | 18+ |
| npm | 9+ |
| Git | 2.x |

---

## 1. Clonar el Repositorio

```bash
git clone <url-del-repositorio>
cd kanbanmql
```

---

## 2. Backend (FastAPI)

### 2.1. Crear entorno virtual

```bash
cd backend
python3 -m venv venv
source venv/bin/activate   # Linux/Mac
# venv\Scripts\activate    # Windows
```

### 2.2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2.3. Configurar variables de entorno

El archivo `.env` ya viene preconfigurado para desarrollo:

```env
SECRET_KEY=kanbanmql-super-secret-key-change-in-production-2024
DATABASE_URL=sqlite:///./kanbanmql.db
ACCESS_TOKEN_EXPIRE_MINUTES=30
UPLOAD_DIR=uploads
```

> ⚠️ **Producción:** Cambiar `SECRET_KEY` por un valor seguro generado con:
> ```bash
> python3 -c "import secrets; print(secrets.token_hex(32))"
> ```

### 2.4. Arrancar el servidor

```bash
uvicorn app.main:app --host 0.0.0.0 --port 3301 --reload
```

Al primer arranque:
- Se crean automáticamente todas las tablas en `kanbanmql.db`
- Se generan usuarios demo (ver sección Credenciales)
- Se imprime en consola las credenciales de los usuarios creados

### 2.5. Verificar

- API Health: http://localhost:3301/api/health
- Swagger UI: http://localhost:3301/docs
- ReDoc: http://localhost:3301/redoc

---

## 3. Frontend (React + Vite)

### 3.1. Instalar dependencias

```bash
cd frontend
npm install
```

### 3.2. Arrancar servidor de desarrollo

```bash
npm run dev
```

La aplicación estará disponible en: http://localhost:4301

> El frontend tiene un proxy configurado en `vite.config.js` que redirige las peticiones `/api` al backend en el puerto 3301.

---

## 4. Credenciales Demo

Al iniciar el backend por primera vez, se crean los siguientes usuarios:

| Rol | Email | Contraseña |
|---|---|---|
| **Administrador** | `admin@kanbanmql.com` | `admin123` |
| **Dirección** | `direccion@kanbanmql.com` | `direccion123` |
| **Técnico** | `tecnico@kanbanmql.com` | `tecnico123` |
| **Técnico 2** | `tecnico2@kanbanmql.com` | `tecnico123` |
| **Cliente** | `cliente@kanbanmql.com` | `cliente123` |
| **Operario** | `operario@kanbanmql.com` | `operario123` |
| **Operario 2** | `operario2@kanbanmql.com` | `operario123` |

---

## 5. Dependencias del Backend

```
fastapi==0.115.0          # Framework web
uvicorn[standard]==0.30.0 # Servidor ASGI
sqlalchemy==2.0.35        # ORM
python-jose[cryptography]==3.3.0  # JWT
bcrypt==5.0.0             # Hash de contraseñas
python-dotenv==1.0.1      # Variables de entorno
python-multipart==0.0.9   # Upload de archivos
pydantic-settings==2.5.0  # Configuración tipada
aiofiles==24.1.0          # Archivos asíncronos
```

## 6. Dependencias del Frontend

```
react                     # UI library
react-dom                 # DOM rendering
react-router-dom          # Routing SPA
axios                     # HTTP client
```

---

## Solución de Problemas

### Error: "Address already in use"
```bash
# Buscar proceso en el puerto
lsof -i :3301
# o
lsof -i :4301

# Matar el proceso
kill -9 <PID>
```

### Error: "Module not found" en backend
```bash
# Asegurarse de que el entorno virtual está activado
source venv/bin/activate
pip install -r requirements.txt
```

### Error CORS en el frontend
Verificar que el backend tiene configurado CORS para `http://localhost:4301` en `app/main.py`.

### Base de datos corrupta
```bash
# Eliminar y recrear
cd backend
rm kanbanmql.db
# Reiniciar el backend — se recreará automáticamente
```
