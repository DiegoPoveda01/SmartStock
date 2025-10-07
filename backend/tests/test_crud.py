"""Test CRUD operations for products and sales."""
import pytest
from datetime import date

@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Test the health check endpoint."""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

@pytest.mark.asyncio
async def test_create_product(client):
    """Test creating a new product."""
    product_data = {
        "sku": "CRUD-001",
        "name": "CRUD Test Product",
        "category": "Test",
        "current_stock": 50,
        "lead_time_days": 5,
        "unit_cost": 10.0
    }
    
    response = await client.post("/api/v1/products/", json=product_data)
    assert response.status_code == 201
    data = response.json()
    assert data["sku"] == "CRUD-001"
    assert data["name"] == "CRUD Test Product"
    assert data["current_stock"] == 50

@pytest.mark.asyncio
async def test_create_duplicate_sku(client):
    """Test creating product with duplicate SKU fails."""
    product_data = {
        "sku": "DUP-001",
        "name": "First Product",
        "current_stock": 10
    }
    
    # Create first product
    response = await client.post("/api/v1/products/", json=product_data)
    assert response.status_code == 201
    
    # Try to create duplicate
    response = await client.post("/api/v1/products/", json=product_data)
    assert response.status_code == 400
    assert "SKU already exists" in response.json()["detail"]

@pytest.mark.asyncio
async def test_list_products(client, sample_product):
    """Test listing products."""
    response = await client.get("/api/v1/products/")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 1
    assert any(p["sku"] == "TEST-001" for p in data["items"])

@pytest.mark.asyncio
async def test_get_product(client, sample_product):
    """Test getting specific product."""
    response = await client.get(f"/api/v1/products/{sample_product.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_product.id
    assert data["sku"] == "TEST-001"

@pytest.mark.asyncio
async def test_get_nonexistent_product(client):
    """Test getting non-existent product returns 404."""
    response = await client.get("/api/v1/products/99999")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_update_product(client, sample_product):
    """Test updating product."""
    update_data = {
        "name": "Updated Test Product",
        "current_stock": 200
    }
    
    response = await client.put(f"/api/v1/products/{sample_product.id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Test Product"
    assert data["current_stock"] == 200

@pytest.mark.asyncio
async def test_delete_product(client, sample_product):
    """Test deleting product."""
    response = await client.delete(f"/api/v1/products/{sample_product.id}")
    assert response.status_code == 204
    
    # Verify product is gone
    response = await client.get(f"/api/v1/products/{sample_product.id}")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_create_sale(client, sample_product):
    """Test creating a sale."""
    sale_data = {
        "product_id": sample_product.id,
        "sale_date": "2025-10-01",
        "quantity": 5,
        "revenue": 25.0
    }
    
    response = await client.post("/api/v1/sales/", json=sale_data)
    assert response.status_code == 201
    data = response.json()
    assert data["product_id"] == sample_product.id
    assert data["quantity"] == 5

@pytest.mark.asyncio
async def test_bulk_sales(client, sample_product):
    """Test bulk sales creation."""
    bulk_data = {
        "sales": [
            {
                "product_id": sample_product.id,
                "sale_date": "2025-10-02",
                "quantity": 3
            },
            {
                "product_id": sample_product.id,
                "sale_date": "2025-10-03",
                "quantity": 7
            }
        ]
    }
    
    response = await client.post("/api/v1/sales/bulk", json=bulk_data)
    assert response.status_code == 201
    data = response.json()
    assert data["inserted"] == 2

@pytest.mark.asyncio
async def test_get_sales_by_product(client, sample_product, sample_sales):
    """Test getting sales for a product."""
    response = await client.get(f"/api/v1/sales/by_product/{sample_product.id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 30  # From sample_sales fixture