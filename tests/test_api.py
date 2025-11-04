"""
Tests for FastAPI backend.
"""
import pytest
from fastapi.testclient import TestClient
from backend.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "endpoints" in data


def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"


def test_documents_endpoint(client):
    """Test documents listing endpoint."""
    response = client.get("/documents")
    assert response.status_code == 200
    data = response.json()
    assert "documents" in data
    assert "count" in data
    assert isinstance(data["documents"], list)


def test_export_endpoint(client):
    """Test export endpoint."""
    response = client.get("/export")
    assert response.status_code == 200
    data = response.json()
    assert "markdown" in data
    assert "count" in data
