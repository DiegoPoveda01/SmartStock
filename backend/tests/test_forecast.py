"""Test forecasting functionality with different scenarios."""
import pytest
import pandas as pd
from datetime import date, timedelta
from backend.app.forecasting import ForecastManager
from backend.app.services.forecast_service import ForecastService

@pytest.mark.asyncio
async def test_forecast_endpoint_with_data(client, sample_product, sample_sales):
    """Test forecast endpoint with sufficient sales data."""
    response = await client.get(f"/api/v1/forecast/{sample_product.id}?days=7")
    assert response.status_code == 200
    data = response.json()
    
    assert data["product_id"] == sample_product.id
    assert data["model_name"] in ["prophet", "arima", "naive_mean"]
    assert len(data["points"]) == 7
    assert all(p["yhat"] >= 0 for p in data["points"])

@pytest.mark.asyncio
async def test_forecast_endpoint_no_data(client, sample_product):
    """Test forecast endpoint with no sales data falls back to naive."""
    response = await client.get(f"/api/v1/forecast/{sample_product.id}?days=5")
    assert response.status_code == 200
    data = response.json()
    
    assert data["product_id"] == sample_product.id
    assert data["model_name"] == "naive"
    assert len(data["points"]) == 5
    assert all(p["yhat"] == 0 for p in data["points"])  # Should be 0 with no history

@pytest.mark.asyncio
async def test_forecast_nonexistent_product(client):
    """Test forecast for non-existent product returns 404."""
    response = await client.get("/api/v1/forecast/99999")
    assert response.status_code == 404

def test_forecast_manager_naive_fallback():
    """Test ForecastManager returns naive forecast for insufficient data."""
    manager = ForecastManager()
    
    # Empty dataframe
    empty_df = pd.DataFrame(columns=["date", "y"])
    result = manager.forecast(product_id=1, history_df=empty_df, horizon_days=5)
    
    assert result.model_name == "naive"
    assert len(result.forecast) == 5
    assert all(result.forecast["yhat"] == 0)

def test_forecast_manager_naive_mean_short_history():
    """Test ForecastManager with short history uses naive mean."""
    manager = ForecastManager()
    
    # Short history (< min_points)
    df = pd.DataFrame({
        "date": pd.date_range("2025-09-01", periods=5),
        "y": [10, 12, 11, 13, 12]
    })
    
    result = manager.forecast(product_id=1, history_df=df, horizon_days=3)
    
    assert result.model_name == "naive_mean"
    assert len(result.forecast) == 3
    expected_mean = df["y"].mean()  # 11.6
    assert all(abs(result.forecast["yhat"] - expected_mean) < 0.1)

def test_forecast_manager_sufficient_data():
    """Test ForecastManager with sufficient data attempts proper models."""
    manager = ForecastManager()
    
    # Generate sufficient data (30 points)
    dates = pd.date_range("2025-08-01", periods=30)
    values = [20 + i % 5 for i in range(30)]  # Cyclical pattern
    df = pd.DataFrame({"date": dates, "y": values})
    
    result = manager.forecast(product_id=1, history_df=df, horizon_days=7)
    
    # Should attempt Prophet/ARIMA, may fall back to naive_mean if libraries unavailable
    assert result.model_name in ["prophet", "arima", "naive_mean"]
    assert len(result.forecast) == 7
    assert all(result.forecast["yhat"] >= 0)

def test_forecast_service_integration(db_session, sample_product, sample_sales):
    """Test ForecastService integration with database."""
    service = ForecastService(db_session)
    
    result = service.forecast_product(sample_product.id, horizon_days=5)
    
    assert result.product_id == sample_product.id
    assert len(result.points) == 5
    assert all(p.yhat >= 0 for p in result.points)
    assert result.model_name in ["prophet", "arima", "naive_mean"]

def test_forecast_service_no_sales(db_session, sample_product):
    """Test ForecastService with product that has no sales."""
    service = ForecastService(db_session)
    
    result = service.forecast_product(sample_product.id, horizon_days=3)
    
    assert result.product_id == sample_product.id
    assert len(result.points) == 3
    assert all(p.yhat == 0 for p in result.points)  # No data = zero forecast

@pytest.mark.asyncio
async def test_forecast_validation_days_param(client, sample_product):
    """Test forecast endpoint validates days parameter."""
    # Test minimum days
    response = await client.get(f"/api/v1/forecast/{sample_product.id}?days=0")
    assert response.status_code == 422  # Validation error
    
    # Test maximum days
    response = await client.get(f"/api/v1/forecast/{sample_product.id}?days=200")
    assert response.status_code == 422  # Validation error
    
    # Test valid range
    response = await client.get(f"/api/v1/forecast/{sample_product.id}?days=30")
    assert response.status_code == 200