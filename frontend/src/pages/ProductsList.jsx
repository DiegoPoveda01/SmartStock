import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { productsApi } from '../services/api';

/**
 * Products list component with basic CRUD operations
 */
const ProductsList = () => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      setLoading(true);
      const response = await productsApi.getAll();
      setProducts(response.data.items);
      setError(null);
    } catch (err) {
      setError('Error al cargar productos');
      console.error('Products fetch error:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Cargando productos...</div>;
  }

  if (error) {
    return (
      <div className="error">
        {error}
        <button onClick={fetchProducts} className="btn" style={{ marginLeft: '1rem' }}>
          Reintentar
        </button>
      </div>
    );
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h1>Gestión de Productos</h1>
        <button className="btn" onClick={fetchProducts}>
          Actualizar Lista
        </button>
      </div>

      {products.length === 0 ? (
        <div className="card">
          <p>No hay productos registrados en el sistema.</p>
          <p style={{ color: '#666', fontSize: '0.9rem' }}>
            Puedes cargar datos de ejemplo ejecutando el script de seed del backend.
          </p>
        </div>
      ) : (
        <div className="grid grid-2">
          {products.map((product) => (
            <div key={product.id} className="card">
              <div className="product-name">{product.name}</div>
              <div className="product-sku">SKU: {product.sku}</div>
              
              <div style={{ margin: '1rem 0', padding: '1rem', backgroundColor: '#f9f9f9', borderRadius: '4px' }}>
                <div className="stock-info">
                  <span><strong>Stock:</strong> {product.current_stock}</span>
                  <span><strong>Lead Time:</strong> {product.lead_time_days} días</span>
                </div>
                <div className="stock-info" style={{ marginTop: '0.5rem' }}>
                  <span><strong>Categoría:</strong> {product.category || 'Sin categoría'}</span>
                  <span><strong>Costo:</strong> ${product.unit_cost?.toFixed(2) || 'N/A'}</span>
                </div>
              </div>

              <div style={{ display: 'flex', gap: '1rem' }}>
                <Link to={`/products/${product.id}`} className="btn">
                  Ver Detalle
                </Link>
                <Link to={`/products/${product.id}`} className="btn btn-secondary">
                  Forecast & Reorder
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}

      <div style={{ marginTop: '2rem', textAlign: 'center' }}>
        <p style={{ color: '#666', fontSize: '0.9rem' }}>
          Total de productos: {products.length}
        </p>
      </div>
    </div>
  );
};

export default ProductsList;