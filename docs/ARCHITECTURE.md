# SmartStock Arquitectura

## Visión General
SmartStock es una plataforma de gestión inteligente de inventarios que pronostica demanda y recomienda reabastecimientos óptimos para reducir quiebres y sobrestock.

## Capas Principales
- **API (FastAPI)**: Endpoints REST versionados bajo `/api/v1`.
- **Servicios**: Lógica de negocio (forecast, reorder, validaciones).
- **Repositorios**: Acceso a datos vía SQLAlchemy (CRUD limpio y desacoplado).
- **Modelos de Dominio (ORM)**: Tablas `products`, `sales`, `inventory_snapshots`.
- **Forecasting**: Módulo desacoplado con pipeline de modelos (Prophet → ARIMA → ML Regression).
- **Frontend (React)**: Dashboard, gestión de productos, visualizaciones.

## Flujo de Datos
1. Ingesta de ventas (CSV o API) → persistencia en PostgreSQL.
2. Servicio de forecast consulta histórico por producto.
3. Selección de modelo basada en disponibilidad y volumen de datos.
4. Generación de pronóstico (horizonte configurable) + métricas de error.
5. Cálculo de recomendación de reabastecimiento (lead time + safety stock + demanda proyectada - stock actual).
6. Respuesta JSON consumida por frontend para dashboards y alertas.

## Diseño del Módulo de Forecast
- Interfaz `BaseForecaster` con métodos `fit`, `predict`, `save`, `load`.
- Implementaciones:
  - `ProphetForecaster` (estacionalidades automática; requiere ≥ 14 puntos).
  - `ArimaForecaster` (statsmodels auto parámetros básicos).
  - `RegressionForecaster` (RandomForest + features de calendario y lags).
- Gestor `ForecastManager` decide modelo, cachea resultados y controla invalidación por cambios en datos.

## Estrategia de Cache
- Directorio configurable (`models_cache`). Un archivo por producto y tipo de modelo.
- Hash simple (última fecha + conteo de filas) para invalidar.

## Recomendación de Reabastecimiento
Fórmula base:
```
qty_sugerida = max(0, demanda_en_lead_time + safety_stock - stock_actual)
```
- Safety stock derivado de desviación estándar del error de forecast (rolling) * factor z (≈1.65 para 95%).
- Si no hay suficientes datos: fallback a media diaria * lead time.

## Extensibilidad
- Añadir nuevos modelos: implementar interfaz y registrar.
- Migración a multi-tenant: agregar `tenant_id` a tablas y ajustar repos.
- Sustituir BD: solo cambiar capa `core/database.py` y motores SQLAlchemy.

## Decisiones Técnicas Clave
| Decisión | Justificación |
|----------|---------------|
| FastAPI | Alto rendimiento + tipado + OpenAPI auto |
| SQLAlchemy 2.x | Estándar, migraciones con Alembic |
| Prophet | Manejo estacionalidades y tendencia |
| Fallback ARIMA/Regresión | Robustez ante fallos o pocos datos |
| React (frontend) | Ecosistema y modularidad |
| Cache modelos | Reducir latencia y costo de recomputo |

## Próximos Pasos
1. Definir esquemas Pydantic y repositorios.
2. Implementar módulo forecasting y endpoints `/predict`.
3. Agregar lógica reorder y endpoints `/reorder`.
4. Integrar frontend.

