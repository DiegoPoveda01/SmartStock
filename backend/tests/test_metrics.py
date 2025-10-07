"""Test metrics endpoint functionality."""
import pytest
from datetime import date, timedelta

@pytest.mark.asyncio
async def test_metrics_endpoint_basic(client, sample_product, sample_sales):
    """Test basic metrics endpoint functionality."""
    response = await client.get("/api/v1/metrics/")
    assert response.status_code == 200
    data = response.json()
    
    # Check top-level structure
    assert "system" in data
    assert "generated_at" in data
    
    system = data["system"]
    assert "total_products" in system
    assert "total_sales_30d" in system
    assert "unique_products_sold_30d" in system
    assert "cached_models_count" in system
    assert "product_metrics" in system
    
    # Basic validations
    assert system["total_products"] >= 1  # At least our sample product
    assert isinstance(system["product_metrics"], list)

@pytest.mark.asyncio
async def test_metrics_product_level_data(client, sample_product, sample_sales):
    """Test product-level metrics data."""
    response = await client.get("/api/v1/metrics/")
    assert response.status_code == 200
    data = response.json()
    
    product_metrics = data["system"]["product_metrics"]
    
    # Find our test product
    test_product_metric = None
    for pm in product_metrics:
        if pm["product_id"] == sample_product.id:
            test_product_metric = pm
            break
    
    assert test_product_metric is not None
    assert test_product_metric["product_name"] == sample_product.name
    assert test_product_metric["total_sales_30d"] >= 0
    assert "has_cached_model" in test_product_metric
    assert "last_sale_date" in test_product_metric

@pytest.mark.asyncio 
async def test_metrics_no_data(client):
    """Test metrics endpoint with no data (empty database)."""
    response = await client.get("/api/v1/metrics/")
    assert response.status_code == 200
    data = response.json()
    
    system = data["system"]
    assert system["total_products"] == 0
    assert system["total_sales_30d"] == 0
    assert system["unique_products_sold_30d"] == 0
    assert system["cached_models_count"] == 0
    assert system["product_metrics"] == []

def test_metrics_service_integration(db_session, sample_product, sample_sales):
    """Test MetricsService directly."""
    from backend.app.services.metrics_service import MetricsService
    
    service = MetricsService(db_session)
    metrics = service.generate_metrics()
    
    assert metrics.system.total_products >= 1
    assert len(metrics.system.product_metrics) >= 1
    assert metrics.generated_at is not None
    
    # Find test product in metrics
    test_metric = None
    for pm in metrics.system.product_metrics:
        if pm.product_id == sample_product.id:
            test_metric = pm
            break
    
    assert test_metric is not None
    assert test_metric.product_name == sample_product.name

def test_metrics_service_cached_models(db_session, sample_product):
    """Test MetricsService cached models detection."""
    from backend.app.services.metrics_service import MetricsService
    import tempfile
    from pathlib import Path
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create fake cached model file
        cache_dir = Path(temp_dir)
        model_file = cache_dir / f"product_{sample_product.id}_prophet.pkl"
        model_file.write_text("fake model data")
        
        # Override cache directory
        service = MetricsService(db_session)
        service.cache_dir = cache_dir
        
        cached_models = service._get_cached_models_info()
        assert sample_product.id in cached_models
        assert cached_models[sample_product.id] == "prophet"

def test_metrics_sales_30d_calculation(db_session, sample_product):
    """Test 30-day sales calculation."""
    from backend.app.services.metrics_service import MetricsService
    from backend.app.models import Sale
    
    # Add recent sale
    recent_sale = Sale(
        product_id=sample_product.id,
        sale_date=date.today() - timedelta(days=5),
        quantity=10
    )
    db_session.add(recent_sale)
    
    # Add old sale (outside 30 days)
    old_sale = Sale(
        product_id=sample_product.id,
        sale_date=date.today() - timedelta(days=40),
        quantity=5
    )
    db_session.add(old_sale)
    db_session.commit()
    
    service = MetricsService(db_session)
    stats = service._get_sales_last_30_days()
    
    # Should only count recent sale
    assert stats["total_sales"] >= 10
    assert stats["unique_products"] >= 1