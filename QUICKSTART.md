# SmartStock - Quick Start Guide

## 🚀 Inicio Rápido

### Opción 1: Docker (Recomendado)
```bash
git clone https://github.com/DiegoPoveda01/SmartStock.git
cd SmartStock
docker-compose up --build
```

### Opción 2: Desarrollo Local
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload

# Frontend (nueva terminal)
cd frontend
npm install
cp .env.example .env
npm run dev
```

## 📱 Acceso
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **Documentación**: http://localhost:8000/docs

## 🧪 Testing
```bash
cd backend
pytest tests/ -v
```

## 📊 Datos de Ejemplo
```bash
cd backend
python data/seed_data.py
```

## 🔧 Configuración

### Variables Backend (.env)
```env
DATABASE_URL=postgresql://user:pass@localhost:5432/smartstock
SECRET_KEY=your-secret-key
DEBUG=True
```

### Variables Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
```

## 📚 Más Información
- **README completo**: [README.md](README.md)
- **Guía de despliegue**: [DEPLOYMENT.md](DEPLOYMENT.md)
- **Arquitectura**: [backend/app/](backend/app/)

¡Listo para gestionar inventarios con IA! 🎯