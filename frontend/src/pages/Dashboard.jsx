import React, { useState, useEffect } from 'react';
import { metricsApi } from '../services/api';

/**
 * Dashboard component showing system-wide metrics and statistics
 */
const Dashboard = () => {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchMetrics();
  }, []);

  const fetchMetrics = async () => {
    try {
      setLoading(true);
      const response = await metricsApi.getAll();
      setMetrics(response.data);
      setError(null);
    } catch (err) {
      setError('Error al cargar métricas del sistema');
      console.error('Metrics fetch error:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Cargando métricas...</div>;
  }

  if (error) {
    return (
      <div className="error">
        {error}
        <button onClick={fetchMetrics} className="btn" style={{ marginLeft: '1rem' }}>
          Reintentar
        </button>
      </div>
    );
  }

  const { system } = metrics;

  return (
    <div>
      <h1>Dashboard - SmartStock</h1>
      
      {/* System Metrics Overview */}
      <div className="grid grid-2">
        <div className="card">
          <h2>Resumen del Sistema</h2>
          <div className="grid grid-2">
            <div className="metric">
              <div className="metric-value">{system.total_products}</div>
              <div className="metric-label">Total Productos</div>
            </div>
            <div className="metric">
              <div className="metric-value">{system.total_sales_30d}</div>
              <div className="metric-label">Ventas (30 días)</div>
            </div>
            <div className="metric">
              <div className="metric-value">{system.unique_products_sold_30d}</div>
              <div className="metric-label">Productos Vendidos</div>
            </div>
            <div className="metric">
              <div className="metric-value">{system.cached_models_count}</div>
              <div className="metric-label">Modelos Cacheados</div>
            </div>
          </div>
          {system.last_sale_date && (
            <p style={{ marginTop: '1rem', color: '#666', fontSize: '0.9rem' }}>
              Última venta: {new Date(system.last_sale_date).toLocaleDateString()}
            </p>
          )}
        </div>

        <div className="card">
          <h2>Estado del Sistema</h2>
          <div style={{ padding: '1rem 0' }}>
            <div style={{ marginBottom: '1rem' }}>
              <strong>Modelos de Pronóstico:</strong>
              <span style={{ marginLeft: '0.5rem', color: system.cached_models_count > 0 ? '#4caf50' : '#ff9800' }}>
                {system.cached_models_count > 0 ? 'Activos' : 'Sin modelos cacheados'}
              </span>
            </div>
            <div style={{ marginBottom: '1rem' }}>
              <strong>Actividad Reciente:</strong>
              <span style={{ marginLeft: '0.5rem', color: system.total_sales_30d > 0 ? '#4caf50' : '#ff9800' }}>
                {system.total_sales_30d > 0 ? 'Ventas activas' : 'Sin ventas recientes'}
              </span>
            </div>
            <div>
              <strong>Generado:</strong>
              <span style={{ marginLeft: '0.5rem', color: '#666' }}>
                {new Date(metrics.generated_at).toLocaleString()}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Top Products by Sales */}
      <div className="card">
        <h2>Productos por Actividad (30 días)</h2>
        {system.product_metrics.length === 0 ? (
          <p>No hay productos registrados</p>
        ) : (
          <div className="grid grid-3">
            {system.product_metrics
              .sort((a, b) => b.total_sales_30d - a.total_sales_30d)
              .slice(0, 6)
              .map((product) => (
                <div key={product.product_id} className="product-item">
                  <div className="product-name">{product.product_name}</div>
                  <div className="stock-info">
                    <span>Ventas: {product.total_sales_30d}</span>
                    <span style={{ color: product.has_cached_model ? '#4caf50' : '#999' }}>
                      {product.has_cached_model ? `📊 ${product.model_type}` : '📊 Sin modelo'}
                    </span>
                  </div>
                  {product.last_sale_date && (
                    <div style={{ fontSize: '0.8rem', color: '#666', marginTop: '0.5rem' }}>
                      Última venta: {new Date(product.last_sale_date).toLocaleDateString()}
                    </div>
                  )}
                </div>
              ))}
          </div>
        )}
      </div>

      <div style={{ marginTop: '2rem', textAlign: 'center' }}>
        <button onClick={fetchMetrics} className="btn">
          Actualizar Métricas
        </button>
      </div>
    </div>
  );
};

export default Dashboard;