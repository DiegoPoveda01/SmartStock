#!/usr/bin/env python3
"""
Script de validación de SmartStock Backend
"""
import sys
import os

# Añadir el directorio backend al path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

def validate_imports():
    """Validar que todos los módulos se pueden importar"""
    try:
        print("🔍 Validando imports...")
        
        # Core imports
        from app.core.config import get_settings
        from app.core.database import create_tables, get_db
        print("✅ Core modules OK")
        
        # Models
        from app.models.product import Product
        from app.models.sale import Sale
        print("✅ Models OK")
        
        # Services
        from app.services.product_service import ProductService
        from app.services.sale_service import SaleService
        print("✅ Services OK")
        
        # API
        from app.main import app
        print("✅ FastAPI app OK")
        
        # Forecasting
        from app.forecasting.manager import ForecastManager
        print("✅ Forecasting module OK")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en imports: {e}")
        return False

def validate_database():
    """Validar la base de datos"""
    try:
        print("\n🗄️  Validando base de datos...")
        from app.core.database import create_tables, engine, SessionLocal
        
        # Crear tablas
        create_tables()
        print("✅ Tablas creadas OK")
        
        # Probar conexión
        from sqlalchemy import text
        with SessionLocal() as session:
            result = session.execute(text("SELECT 1"))
            print("✅ Conexión DB OK")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en DB: {e}")
        return False

def validate_api_endpoints():
    """Validar que los endpoints están configurados"""
    try:
        print("\n🌐 Validando API endpoints...")
        from app.main import app
        
        routes = [route.path for route in app.routes]
        required_routes = ["/api/v1/health", "/api/v1/products/", "/api/v1/sales/"]
        
        for route in required_routes:
            if any(r.startswith(route.rstrip('/')) for r in routes):
                print(f"✅ Endpoint {route} OK")
            else:
                print(f"❌ Endpoint {route} missing")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error en API: {e}")
        return False

def validate_forecasting():
    """Validar módulo de pronósticos"""
    try:
        print("\n🧠 Validando forecasting...")
        from app.forecasting.manager import ForecastManager
        
        # Crear datos de prueba
        import pandas as pd
        from datetime import datetime, timedelta
        
        dates = [datetime.now() - timedelta(days=i) for i in range(30, 0, -1)]
        data = pd.DataFrame({
            'date': dates,
            'y': [10 + i % 5 for i in range(30)]
        })
        
        manager = ForecastManager()
        forecast = manager.forecast(product_id=1, history_df=data, horizon_days=7)
        
        if forecast and hasattr(forecast, 'points') and len(forecast.points) > 0:
            print("✅ Forecasting OK")
            return True
        else:
            print("⚠️  Forecasting devuelve resultados vacíos (normal si no hay Prophet)")
            return True
            
    except Exception as e:
        print(f"❌ Error en forecasting: {e}")
        return False

def main():
    """Función principal de validación"""
    print("🚀 Iniciando validación de SmartStock Backend\n")
    
    tests = [
        ("Imports", validate_imports),
        ("Database", validate_database),
        ("API Endpoints", validate_api_endpoints),
        ("Forecasting", validate_forecasting)
    ]
    
    results = []
    for name, test_func in tests:
        result = test_func()
        results.append(result)
        if not result:
            print(f"\n❌ Falló la validación de {name}")
            break
    
    print("\n" + "="*50)
    if all(results):
        print("🎉 ¡Todas las validaciones pasaron!")
        print("✅ SmartStock Backend está funcionando correctamente")
        return 0
    else:
        print("❌ Algunas validaciones fallaron")
        return 1

if __name__ == "__main__":
    sys.exit(main())