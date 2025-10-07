# SmartStock - Guía de Despliegue

Esta guía te ayudará a desplegar SmartStock en producción usando servicios cloud modernos.

## 🚀 Opciones de Despliegue

### Opción 1: Despliegue Cloud Completo (Recomendado)

#### Backend en Render
1. **Crear cuenta en [Render.com](https://render.com)**
2. **Conectar tu repositorio de GitHub**
3. **Crear un nuevo Web Service:**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Environment: Python 3
   - Region: Elegir la más cercana a tus usuarios

4. **Configurar variables de entorno:**
   ```
   DATABASE_URL=postgresql://usuario:password@host:puerto/database
   SECRET_KEY=tu-clave-super-secreta-de-produccion
   DEBUG=False
   CORS_ORIGINS=["https://tu-frontend.vercel.app"]
   ```

#### Frontend en Vercel
1. **Instalar Vercel CLI:**
   ```bash
   npm i -g vercel
   ```

2. **Desde el directorio frontend:**
   ```bash
   cd frontend
   vercel login
   vercel --prod
   ```

3. **Configurar variables de entorno en Vercel:**
   ```
   VITE_API_URL=https://tu-backend.onrender.com
   ```

#### Base de Datos en Supabase
1. **Crear cuenta en [Supabase](https://supabase.com)**
2. **Crear nuevo proyecto**
3. **Obtener URL de conexión de la configuración**
4. **Usar la URL en la variable DATABASE_URL del backend**

### Opción 2: Docker Local/VPS

#### Prerrequisitos
- Docker y Docker Compose instalados
- Servidor con al menos 2GB RAM

#### Pasos
1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/tu-usuario/smartstock.git
   cd smartstock
   ```

2. **Configurar variables de entorno:**
   ```bash
   # Editar docker-compose.yml con tus configuraciones
   # Cambiar SECRET_KEY y passwords
   ```

3. **Ejecutar:**
   ```bash
   docker-compose up -d
   ```

4. **Acceder a la aplicación:**
   - Frontend: http://tu-servidor:3000
   - Backend API: http://tu-servidor:8000
   - Documentación: http://tu-servidor:8000/docs

### Opción 3: Manual en VPS

#### Backend
```bash
# En tu servidor
sudo apt update
sudo apt install python3 python3-pip python3-venv postgresql

# Clonar y configurar
git clone https://github.com/tu-usuario/smartstock.git
cd smartstock/backend

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configurar base de datos
sudo -u postgres createdb smartstock
sudo -u postgres createuser smartstock_user

# Variables de entorno
export DATABASE_URL="postgresql://smartstock_user:password@localhost/smartstock"
export SECRET_KEY="tu-clave-secreta"

# Ejecutar
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### Frontend
```bash
# En tu servidor o servicio separado
cd ../frontend
npm install
npm run build

# Servir con nginx o hosting estático
```

## 🔒 Configuración de Seguridad

### Variables de Entorno Críticas

#### Backend (.env)
```env
DATABASE_URL=postgresql://user:password@host:port/database
SECRET_KEY=una-clave-muy-segura-y-larga-minimo-32-caracteres
DEBUG=False
CORS_ORIGINS=["https://tu-frontend-domain.com"]

# Opcional: Para mejorar seguridad
ALLOWED_HOSTS=["tu-backend-domain.com"]
MAX_REQUEST_SIZE=10485760  # 10MB
RATE_LIMIT_PER_MINUTE=100
```

#### Frontend (.env)
```env
VITE_API_URL=https://tu-backend-domain.com
VITE_APP_TITLE=SmartStock
VITE_APP_VERSION=1.0.0
```

### Configuración de Nginx (si usas VPS)

```nginx
# /etc/nginx/sites-available/smartstock
server {
    listen 80;
    server_name tu-dominio.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name tu-dominio.com;

    ssl_certificate /path/to/ssl/cert.pem;
    ssl_certificate_key /path/to/ssl/private.key;

    # Frontend
    location / {
        root /path/to/smartstock/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Backend docs
    location /docs {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
    }
}
```

## 📊 Monitoreo y Logs

### Render
- Los logs están disponibles en el dashboard de Render
- Configurar alertas en caso de errores

### Vercel
- Monitoreo automático de performance
- Analytics incorporado

### Docker
```bash
# Ver logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Monitorear recursos
docker stats
```

## 🔄 Actualizaciones

### Cloud (Render + Vercel)
1. **Push cambios a GitHub**
2. **Deploy automático en ambas plataformas**

### Docker
```bash
# Actualizar código
git pull origin main

# Reconstruir y reiniciar
docker-compose down
docker-compose up --build -d
```

### Manual
```bash
# Backend
cd backend
git pull
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart smartstock-backend

# Frontend
cd ../frontend
git pull
npm install
npm run build
sudo systemctl reload nginx
```

## 🗄️ Backup de Base de Datos

### Supabase
- Backups automáticos incluidos
- Descargar desde el dashboard

### PostgreSQL Manual
```bash
# Backup
pg_dump -h host -U usuario -d smartstock > backup_$(date +%Y%m%d).sql

# Restore
psql -h host -U usuario -d smartstock < backup_file.sql
```

## 🚨 Solución de Problemas

### Error: CORS Policy
```
Causa: Frontend y backend en dominios diferentes
Solución: Agregar el dominio del frontend a CORS_ORIGINS en el backend
```

### Error: Database Connection
```
Causa: URL de base de datos incorrecta
Solución: Verificar DATABASE_URL y credenciales
```

### Error: 502 Bad Gateway
```
Causa: Backend no está ejecutándose
Solución: Verificar logs del backend y reiniciar servicio
```

### Error: Failed to Load Module
```
Causa: Dependencias de Node.js no instaladas
Solución: Ejecutar npm install en el frontend
```

## 📈 Optimización de Performance

### Backend
```python
# En app/core/config.py
SQLALCHEMY_POOL_SIZE = 20
SQLALCHEMY_MAX_OVERFLOW = 0
SQLALCHEMY_POOL_TIMEOUT = 30
SQLALCHEMY_POOL_RECYCLE = 1800
```

### Frontend
```javascript
// En vite.config.js
export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          charts: ['recharts']
        }
      }
    }
  }
})
```

## 📞 Soporte Post-Despliegue

1. **Verificar que todos los endpoints respondan correctamente**
2. **Cargar datos de prueba usando el script de seed**
3. **Probar el flujo completo: productos → ventas → pronósticos**
4. **Configurar monitoreo y alertas**
5. **Documentar credenciales y URLs para el equipo**

## ✅ Checklist de Despliegue

- [ ] Backend desplegado y accesible
- [ ] Frontend desplegado y accesible
- [ ] Base de datos configurada y conectada
- [ ] Variables de entorno configuradas
- [ ] SSL/HTTPS configurado
- [ ] CORS configurado correctamente
- [ ] Datos de prueba cargados
- [ ] Endpoints de API funcionando
- [ ] Pronósticos generando correctamente
- [ ] Dashboard mostrando métricas
- [ ] Navegación entre páginas funcional
- [ ] Responsive design verificado
- [ ] Performance optimizada
- [ ] Monitoreo configurado
- [ ] Backup programado
- [ ] Documentación actualizada

¡Felicitaciones! 🎉 SmartStock está listo para revolucionar la gestión de inventarios con Inteligencia Artificial.