# SmartStock - AI-Powered Inventory Management System

![SmartStock Logo](https://img.shields.io/badge/SmartStock-AI%20Inventory-blue?style=for-the-badge)

SmartStock es una aplicación web inteligente de gestión de inventario basada en Inteligencia Artificial, diseñada específicamente para pequeñas y medianas empresas (PYMES). Combina técnicas avanzadas de machine learning con una interfaz de usuario intuitiva para optimizar la gestión de inventarios.

## 🚀 Características Principales

### 🧠 Inteligencia Artificial
- **Pronóstico de Demanda**: Utiliza Prophet y ARIMA para predecir demandas futuras
- **Recomendaciones Automáticas**: Sugerencias inteligentes de reabastecimiento
- **Modelos Adaptativos**: Fallback automático entre Prophet → ARIMA → Regresión naíve
- **Safety Stock**: Cálculo automático basado en z-score con configuración personalizable

### 📊 Dashboard y Métricas
- **Métricas en Tiempo Real**: Total de productos, ventas, pronósticos activos
- **Visualizaciones Interactivas**: Gráficos de demanda y pronósticos con Recharts
- **Estado de Inventario**: Indicadores visuales de stock bajo y productos sin stock
- **Historial de Ventas**: Seguimiento detallado de transacciones

### 🔧 Gestión de Productos
- **CRUD Completo**: Crear, leer, actualizar y eliminar productos
- **Información Detallada**: SKU, categorías, costos, lead times, puntos de reorden
- **Vista Individual**: Detalles completos con pronósticos y recomendaciones
- **Búsqueda y Filtrado**: Navegación eficiente del inventario

### 🌐 API REST Completa
- **FastAPI Backend**: API asíncrona de alto rendimiento
- **Documentación Automática**: Swagger UI y ReDoc incluidos
- **Arquitectura Modular**: Repositorios, servicios y controladores separados
- **Validación Robusta**: Schemas Pydantic para todas las operaciones

## Estructura del Proyecto (Backend)
```
backend/
  app/
    api/              # Routers FastAPI (products, sales, health)
    core/             # Config, DB, init_db
    models/           # Modelos ORM SQLAlchemy
    repositories/     # Acceso a datos (CRUD) aislado
    services/         # Lógica de negocio
    schemas/          # Pydantic schemas (request/response)
    forecasting/      # (Por implementar) modelos de demanda
    utils/            # Utilidades generales
    main.py           # Punto de entrada FastAPI
requirements.txt
```

## Flujo de Datos (Resumen)
1. El cliente (frontend o script) crea productos.
2. Se registran ventas diarias por producto.
3. El módulo de forecasting (próxima etapa) genera predicciones y métricas.
4. El servicio de reabastecimiento calcula sugerencias basado en forecast + stock actual + lead time.

## Endpoints Actuales
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/v1/health` | Estado del servicio |
| GET | `/api/v1/products/` | Listar productos |
| POST | `/api/v1/products/` | Crear producto |
| GET | `/api/v1/products/{id}` | Obtener producto |
| PUT | `/api/v1/products/{id}` | Actualizar producto |
| DELETE | `/api/v1/products/{id}` | Eliminar producto |
| POST | `/api/v1/sales/` | Registrar venta |
| POST | `/api/v1/sales/bulk` | Ingesta masiva ventas |
| GET | `/api/v1/sales/by_product/{product_id}` | Ventas por producto |

Endpoints futuros: `/api/v1/predict/{product_id}`, `/api/v1/reorder/{product_id}`, `/api/v1/metrics`.

## Configuración
Variables en `.env` (ver `.env.example`):
```
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/smartstock
FORECAST_HORIZON_DAYS=30
MIN_HISTORY_POINTS=14
```

## Instalación Backend
1. Crear entorno virtual.
2. Instalar dependencias.
3. Copiar `.env.example` a `.env` y ajustar.
4. Ejecutar aplicación.

### Comandos (Windows cmd)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
uvicorn backend.app.main:app --reload
```

API Docs disponibles en: `http://127.0.0.1:8000/docs`

## Arquitectura de Forecast (Planeada)
Interfaz unificada con estrategia de fallback:
1. Prophet (estacionalidad, tendencia)
2. ARIMA (statsmodels)
3. RandomForestRegressor (features calendáricas + lags)

Cache de modelos por producto en `models_cache/` y re-entrenamiento cuando cambian ventas recientes.

## Reabastecimiento (Planeado)
```
qty_sugerida = max(0, demanda_lead_time + safety_stock - stock_actual)
safety_stock ≈ z * std(error_forecast)
```
Fallback: media diaria * lead_time si no hay modelo fiable.

## Próximos Pasos
- Implementar módulo `forecasting/`.
- Añadir endpoints de predicción y recomendación.
- Tests unitarios y de integración.
- Frontend React (dashboard y visualizaciones).
- Migraciones Alembic cuando el schema se estabilice.

## Licencia
Pendiente de definir (MIT sugerida para base open source).

---
SmartStock – Plataforma base para optimización inteligente de inventarios.# SmartStock

Plataforma inteligente de gestión de inventario con pronóstico de demanda y recomendaciones de reabastecimiento.

## Objetivo
Optimizar inventarios de PyMEs reduciendo quiebres y sobrestock mediante modelos de IA y análisis predictivo.

## Arquitectura (Resumen)
- Backend: FastAPI (Python)
- BD: PostgreSQL (compatible Supabase)
- Forecasting: Prophet → ARIMA → RandomForest fallback
- ORM: SQLAlchemy 2.x + (futuro) Alembic
- Frontend: React + Vite (pendiente de creación)
- Tests: pytest

Estructura backend:
```
backend/
  app/
    main.py
    core/        # Configuración y DB
    api/         # Routers FastAPI
    models/      # ORM models
    schemas/     # Pydantic schemas
    repositories/# Acceso a datos
    services/    # Lógica negocio
    forecasting/ # Modelos IA
    utils/       # Helpers
```

## Instalación Backend (local)
1. Crear entorno virtual
2. Instalar dependencias: `pip install -r backend/requirements.txt`
3. Copiar `.env.example` a `.env` y ajustar `DATABASE_URL`.
4. Inicializar BD (crear DB y ejecutar `Base.metadata.create_all`).
5. Ejecutar: `uvicorn app.main:app --reload --app-dir backend/app` (o desde raíz con PYTHONPATH configurado).

## Variables de Entorno
| Nombre | Descripción | Default |
|--------|-------------|---------|
| ENVIRONMENT | Entorno (dev/prod) | dev |
| DEBUG | Modo debug | true |
| DATABASE_URL | Cadena conexión Postgres | local sample |
| FORECAST_HORIZON_DAYS | Días por defecto horizonte | 30 |
| MIN_HISTORY_POINTS | Puntos mínimos para Prophet | 14 |
| MODEL_CACHE_DIR | Carpeta cache modelos | models_cache |

## Flujo de Pronóstico
1. Cargar histórico ventas
2. Selección modelo según volumen y disponibilidad
3. Generar pronóstico horizonte n días
4. Calcular métricas y feed a recomendación de reabastecimiento

## Recomendación de Reabastecimiento
Basada en demanda esperada en `lead_time` + safety stock - stock actual.

## Endpoints (Planeados)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | /api/v1/health | Estado servicio |
| GET | /api/v1/products | Listar productos |
| POST | /api/v1/products | Crear producto |
| PUT | /api/v1/products/{id} | Actualizar producto |
| DELETE | /api/v1/products/{id} | Eliminar producto |
| POST | /api/v1/sales/upload | Carga CSV de ventas |
| GET | /api/v1/predict/{product_id} | Pronóstico demanda |
| GET | /api/v1/reorder/{product_id} | Recomendación reabastecimiento |

## Roadmap Próximo
- Implementar repositorios y schemas
- Forecasting manager + modelos
- Endpoints predict y reorder
- Tests + dataset ejemplo
- Frontend React

## Licencia
Pendiente.
