@echo off
REM SmartStock Setup Script for Windows
echo 🚀 Configurando SmartStock...

REM Verificar que estamos en el directorio correcto
if not exist "docker-compose.yml" (
    echo ❌ Error: Ejecuta este script desde el directorio raíz de SmartStock
    pause
    exit /b 1
)

REM Verificar Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker no está instalado. Instala Docker Desktop.
    pause
    exit /b 1
)

echo ✅ Docker verificado

REM Crear archivos .env si no existen
echo 📝 Configurando archivos de entorno...

if not exist "backend\.env" (
    copy "backend\.env.example" "backend\.env" >nul
    echo ✅ Creado backend\.env
)

if not exist "frontend\.env" (
    copy "frontend\.env.example" "frontend\.env" >nul
    echo ✅ Creado frontend\.env
)

REM Opciones de setup
echo.
echo Elige una opción de configuración:
echo 1) Docker (Recomendado - Todo automatizado)
echo 2) Desarrollo local (Backend + Frontend separados)
echo 3) Solo verificar configuración
set /p option="Opción (1-3): "

if "%option%"=="1" (
    echo 🐳 Iniciando con Docker...
    docker-compose up --build -d
    echo.
    echo 🎉 SmartStock está corriendo!
    echo 📱 Frontend: http://localhost:3000
    echo 🔧 Backend: http://localhost:8000
    echo 📚 Docs: http://localhost:8000/docs
    echo.
    echo Para ver logs: docker-compose logs -f
    echo Para parar: docker-compose down
) else if "%option%"=="2" (
    echo 💻 Configuración para desarrollo local...
    echo.
    echo Backend:
    echo   cd backend
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r requirements.txt
    echo   uvicorn app.main:app --reload
    echo.
    echo Frontend (nueva terminal):
    echo   cd frontend
    echo   npm install
    echo   npm run dev
    echo.
    echo 🔧 Base de datos: Configura PostgreSQL local o usa Supabase
) else if "%option%"=="3" (
    echo ✅ Configuración verificada
    echo 📁 Archivos .env creados
    echo 🐳 Docker disponible
    echo 📦 Proyecto listo para usar
) else (
    echo ❌ Opción inválida
    pause
    exit /b 1
)

echo.
echo 📋 Comandos útiles:
echo   - Cargar datos de ejemplo: cd backend && python data/seed_data.py
echo   - Ejecutar tests: cd backend && pytest tests/
echo   - Ver logs Docker: docker-compose logs -f
echo   - Reiniciar Docker: docker-compose restart
echo.
echo 🎯 ¡SmartStock listo para revolucionar tu inventario con IA!
pause