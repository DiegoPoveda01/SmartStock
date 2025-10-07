import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { productsApi, forecastApi, reorderApi, salesApi } from '../services/api';

/**
 * Product detail component with forecast and reorder recommendations
 */
const ProductDetail = () => {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [reorder, setReorder] = useState(null);
  const [sales, setSales] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [forecastDays, setForecastDays] = useState(30);

  useEffect(() => {
    if (id) {
      fetchProductData();
    }
  }, [id]);

  const fetchProductData = async () => {
    try {
      setLoading(true);
      setError(null);

      // Fetch product details
      const productResponse = await productsApi.getById(id);
      setProduct(productResponse.data);

      // Fetch sales history
      try {
        const salesResponse = await salesApi.getByProduct(id);
        setSales(salesResponse.data);
      } catch (salesErr) {
        console.warn('No sales data available:', salesErr);
        setSales([]);
      }

      // Fetch forecast
      try {
        const forecastResponse = await forecastApi.getForProduct(id, forecastDays);
        setForecast(forecastResponse.data);
      } catch (forecastErr) {
        console.warn('Forecast error:', forecastErr);
        setForecast(null);
      }

      // Fetch reorder recommendation
      try {
        const reorderResponse = await reorderApi.getRecommendation(id);
        setReorder(reorderResponse.data);
      } catch (reorderErr) {
        console.warn('Reorder error:', reorderErr);
        setReorder(null);
      }

    } catch (err) {
      setError('Error al cargar datos del producto');
      console.error('Product detail fetch error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleForecastDaysChange = async (days) => {
    setForecastDays(days);
    try {
      const forecastResponse = await forecastApi.getForProduct(id, days);
      setForecast(forecastResponse.data);
    } catch (err) {
      console.error('Forecast update error:', err);
    }
  };

  // Prepare chart data combining sales history and forecast
  const getChartData = () => {
    const salesData = sales.map(sale => ({
      date: sale.sale_date,
      actual: sale.quantity,
      type: 'historical'
    }));

    const forecastData = forecast ? forecast.points.map(point => ({
      date: point.date,
      forecast: point.yhat,
      type: 'forecast'
    })) : [];

    return [...salesData, ...forecastData].sort((a, b) => new Date(a.date) - new Date(b.date));
  };

  if (loading) {
    return <div className="loading">Cargando datos del producto...</div>;
  }

  if (error) {
    return (
      <div className="error">
        {error}
        <Link to="/products" className="btn" style={{ marginLeft: '1rem' }}>
          Volver a Productos
        </Link>
      </div>
    );
  }

  const chartData = getChartData();

  return (
    <div>
      {/* Navigation */}
      <div style={{ marginBottom: '1rem' }}>
        <Link to="/products" className="btn btn-secondary">← Volver a Productos</Link>
      </div>

      {/* Product Information */}
      <div className="card">
        <h1>{product.name}</h1>
        <div className="grid grid-2">
          <div>
            <p><strong>SKU:</strong> {product.sku}</p>
            <p><strong>Categoría:</strong> {product.category || 'Sin categoría'}</p>
            <p><strong>Stock Actual:</strong> {product.current_stock} unidades</p>
          </div>
          <div>
            <p><strong>Lead Time:</strong> {product.lead_time_days} días</p>
            <p><strong>Costo Unitario:</strong> ${product.unit_cost?.toFixed(2) || 'N/A'}</p>
            <p><strong>Punto de Reorden:</strong> {product.reorder_point || 'No definido'}</p>
          </div>
        </div>
      </div>

      {/* Reorder Recommendation */}
      {reorder && (
        <div className="card">
          <h2>Recomendación de Reabastecimiento</h2>
          <div className="grid grid-2">
            <div>
              <div className="metric">
                <div className="metric-value" style={{ 
                  color: reorder.recommended_qty > 0 ? '#ff9800' : '#4caf50' 
                }}>
                  {reorder.recommended_qty}
                </div>
                <div className="metric-label">Cantidad Recomendada</div>
              </div>
              <p style={{ marginTop: '1rem', fontSize: '0.9rem' }}>
                <strong>Modelo usado:</strong> {reorder.model_name}
              </p>
            </div>
            <div>
              <p><strong>Demanda esperada (lead time):</strong> {reorder.expected_demand_lead_time.toFixed(1)}</p>
              <p><strong>Safety Stock:</strong> {reorder.safety_stock.toFixed(1)}</p>
              <p><strong>Razonamiento:</strong> {reorder.rationale}</p>
            </div>
          </div>
        </div>
      )}

      {/* Forecast Controls */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h2>Pronóstico de Demanda</h2>
          <div>
            <label style={{ marginRight: '1rem' }}>Días a pronosticar:</label>
            <select 
              value={forecastDays} 
              onChange={(e) => handleForecastDaysChange(Number(e.target.value))}
              style={{ padding: '0.5rem', borderRadius: '4px', border: '1px solid #ddd' }}
            >
              <option value={7}>7 días</option>
              <option value={14}>14 días</option>
              <option value={30}>30 días</option>
              <option value={60}>60 días</option>
            </select>
          </div>
        </div>

        {/* Sales and Forecast Chart */}
        {chartData.length > 0 ? (
          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="date" 
                  tickFormatter={(value) => new Date(value).toLocaleDateString()}
                />
                <YAxis />
                <Tooltip 
                  labelFormatter={(value) => new Date(value).toLocaleDateString()}
                  formatter={(value, name) => [
                    value?.toFixed(1),
                    name === 'actual' ? 'Ventas Reales' : 'Pronóstico'
                  ]}
                />
                <Line 
                  type="monotone" 
                  dataKey="actual" 
                  stroke="#1976d2" 
                  strokeWidth={2}
                  dot={{ r: 3 }}
                  name="Ventas Reales"
                />
                <Line 
                  type="monotone" 
                  dataKey="forecast" 
                  stroke="#ff9800" 
                  strokeWidth={2} 
                  strokeDasharray="5 5"
                  dot={{ r: 3 }}
                  name="Pronóstico"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p>No hay datos suficientes para mostrar gráfico</p>
        )}

        {forecast && (
          <div style={{ marginTop: '1rem', fontSize: '0.9rem', color: '#666' }}>
            <p><strong>Modelo de pronóstico:</strong> {forecast.model_name}</p>
            {forecast.metadata && (
              <p><strong>Información adicional:</strong> {JSON.stringify(forecast.metadata)}</p>
            )}
          </div>
        )}
      </div>

      {/* Sales History */}
      <div className="card">
        <h2>Historial de Ventas</h2>
        {sales.length === 0 ? (
          <p>No hay ventas registradas para este producto</p>
        ) : (
          <div style={{ maxHeight: '300px', overflowY: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid #ddd' }}>
                  <th style={{ padding: '0.5rem', textAlign: 'left' }}>Fecha</th>
                  <th style={{ padding: '0.5rem', textAlign: 'right' }}>Cantidad</th>
                  <th style={{ padding: '0.5rem', textAlign: 'right' }}>Ingresos</th>
                </tr>
              </thead>
              <tbody>
                {sales.slice(0, 20).map((sale, index) => (
                  <tr key={index} style={{ borderBottom: '1px solid #eee' }}>
                    <td style={{ padding: '0.5rem' }}>
                      {new Date(sale.sale_date).toLocaleDateString()}
                    </td>
                    <td style={{ padding: '0.5rem', textAlign: 'right' }}>
                      {sale.quantity}
                    </td>
                    <td style={{ padding: '0.5rem', textAlign: 'right' }}>
                      ${sale.revenue?.toFixed(2) || 'N/A'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {sales.length > 20 && (
              <p style={{ textAlign: 'center', marginTop: '1rem', color: '#666' }}>
                Mostrando las primeras 20 ventas de {sales.length} total
              </p>
            )}
          </div>
        )}
      </div>

      {/* Refresh Button */}
      <div style={{ textAlign: 'center', marginTop: '2rem' }}>
        <button onClick={fetchProductData} className="btn">
          Actualizar Datos
        </button>
      </div>
    </div>
  );
};

export default ProductDetail;