#!/bin/bash

# SmartStock Setup Script
echo "🚀 Configurando SmartStock..."

# Verificar que estamos en el directorio correcto
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Error: Ejecuta este script desde el directorio raíz de SmartStock"
    exit 1
fi

# Función para verificar si un comando existe
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Verificar dependencias
echo "🔍 Verificando dependencias..."

if ! command_exists docker; then
    echo "❌ Docker no está instalado. Instala Docker Desktop."
    exit 1
fi

if ! command_exists docker-compose; then
    echo "❌ Docker Compose no está instalado."
    exit 1
fi

if ! command_exists python3; then
    echo "⚠️  Python 3 no está instalado (necesario para desarrollo local)."
fi

if ! command_exists node; then
    echo "⚠️  Node.js no está instalado (necesario para desarrollo local)."
fi

echo "✅ Dependencias verificadas"

# Crear archivos .env si no existen
echo "📝 Configurando archivos de entorno..."

if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo "✅ Creado backend/.env"
fi

if [ ! -f "frontend/.env" ]; then
    cp frontend/.env.example frontend/.env
    echo "✅ Creado frontend/.env"
fi

# Opción de setup
echo ""
echo "Elige una opción de configuración:"
echo "1) Docker (Recomendado - Todo automatizado)"
echo "2) Desarrollo local (Backend + Frontend separados)"
echo "3) Solo verificar configuración"
read -p "Opción (1-3): " option

case $option in
    1)
        echo "🐳 Iniciando con Docker..."
        docker-compose up --build -d
        echo ""
        echo "🎉 SmartStock está corriendo!"
        echo "📱 Frontend: http://localhost:3000"
        echo "🔧 Backend: http://localhost:8000"
        echo "📚 Docs: http://localhost:8000/docs"
        echo ""
        echo "Para ver logs: docker-compose logs -f"
        echo "Para parar: docker-compose down"
        ;;
    2)
        echo "💻 Configuración para desarrollo local..."
        echo ""
        echo "Backend:"
        echo "  cd backend"
        echo "  python -m venv venv"
        echo "  source venv/bin/activate"
        echo "  pip install -r requirements.txt"
        echo "  uvicorn app.main:app --reload"
        echo ""
        echo "Frontend (nueva terminal):"
        echo "  cd frontend"
        echo "  npm install"
        echo "  npm run dev"
        echo ""
        echo "🔧 Base de datos: Configura PostgreSQL local o usa Supabase"
        ;;
    3)
        echo "✅ Configuración verificada"
        echo "📁 Archivos .env creados"
        echo "🐳 Docker disponible"
        echo "📦 Proyecto listo para usar"
        ;;
    *)
        echo "❌ Opción inválida"
        exit 1
        ;;
esac

echo ""
echo "📋 Comandos útiles:"
echo "  - Cargar datos de ejemplo: cd backend && python data/seed_data.py"
echo "  - Ejecutar tests: cd backend && pytest tests/"
echo "  - Ver logs Docker: docker-compose logs -f"
echo "  - Reiniciar Docker: docker-compose restart"
echo ""
echo "🎯 ¡SmartStock listo para revolucionar tu inventario con IA!"