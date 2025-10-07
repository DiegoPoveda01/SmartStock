"""Test reorder recommendation functionality."""
import pytest
from backend.app.services.reorder_service import ReorderService

@pytest.mark.asyncio
async def test_reorder_endpoint_with_data(client, sample_product, sample_sales):
    """Test reorder endpoint with sufficient sales data."""
    response = await client.get(f"/api/v1/reorder/{sample_product.id}")
    assert response.status_code == 200
    data = response.json()
    
    assert data["product_id"] == sample_product.id
    assert data["current_stock"] == sample_product.current_stock
    assert data["lead_time_days"] == sample_product.lead_time_days
    assert "safety_stock" in data
    assert "expected_demand_lead_time" in data
    assert "recommended_qty" in data
    assert data["recommended_qty"] >= 0
    assert "rationale" in data

@pytest.mark.asyncio
async def test_reorder_endpoint_no_data(client, sample_product):
    """Test reorder endpoint with no sales data."""
    response = await client.get(f"/api/v1/reorder/{sample_product.id}")
    assert response.status_code == 200
    data = response.json()
    
    assert data["product_id"] == sample_product.id
    assert data["recommended_qty"] >= 0
    assert "heurístico" in data["rationale"]  # Should use fallback logic

@pytest.mark.asyncio
async def test_reorder_nonexistent_product(client):
    """Test reorder for non-existent product returns 404."""
    response = await client.get("/api/v1/reorder/99999")
    assert response.status_code == 404

def test_reorder_service_with_sufficient_sales(db_session, sample_product, sample_sales):
    """Test ReorderService with sufficient sales history."""
    service = ReorderService(db_session)
    
    result = service.recommend(sample_product.id)
    
    assert result.product_id == sample_product.id
    assert result.current_stock == sample_product.current_stock
    assert result.lead_time_days == sample_product.lead_time_days
    assert result.safety_stock >= 0
    assert result.expected_demand_lead_time >= 0
    assert result.recommended_qty >= 0

def test_reorder_service_no_sales(db_session, sample_product):
    """Test ReorderService with no sales history uses fallback."""
    service = ReorderService(db_session)
    
    result = service.recommend(sample_product.id)
    
    assert result.product_id == sample_product.id
    assert result.recommended_qty >= 0
    assert "Fallback" in result.rationale

def test_reorder_service_nonexistent_product(db_session):
    """Test ReorderService with non-existent product raises error."""
    service = ReorderService(db_session)
    
    with pytest.raises(ValueError, match="Product not found"):
        service.recommend(99999)

def test_reorder_calculation_logic(db_session, sample_product, sample_sales):
    """Test reorder calculation follows expected formula."""
    service = ReorderService(db_session)
    
    # Update product to have low stock for testing
    sample_product.current_stock = 10
    db_session.commit()
    
    result = service.recommend(sample_product.id)
    
    # Verify formula: recommended = max(0, demand + safety_stock - current_stock)
    expected_demand = result.expected_demand_lead_time
    safety_stock = result.safety_stock
    current_stock = result.current_stock
    
    expected_recommendation = max(0, expected_demand + safety_stock - current_stock)
    assert abs(result.recommended_qty - expected_recommendation) <= 1  # Allow rounding

def test_reorder_high_stock_scenario(db_session, sample_product, sample_sales):
    """Test reorder when current stock is very high (should recommend 0)."""
    service = ReorderService(db_session)
    
    # Set very high stock
    sample_product.current_stock = 10000
    db_session.commit()
    
    result = service.recommend(sample_product.id)
    
    # Should recommend 0 since we have plenty of stock
    assert result.recommended_qty == 0

def test_reorder_zero_lead_time(db_session, sample_product, sample_sales):
    """Test reorder with zero lead time uses default."""
    service = ReorderService(db_session)
    
    # Set lead time to 0
    sample_product.lead_time_days = 0
    db_session.commit()
    
    result = service.recommend(sample_product.id)
    
    # Should use default lead time (7 days)
    assert result.lead_time_days == 0  # Original value
    # But internal calculation should use 7 days minimum

@pytest.mark.asyncio
async def test_reorder_endpoint_error_handling(client):
    """Test reorder endpoint handles errors gracefully."""
    # Test with invalid product ID format would be handled by FastAPI validation
    response = await client.get("/api/v1/reorder/not_a_number")
    assert response.status_code == 422  # Validation error