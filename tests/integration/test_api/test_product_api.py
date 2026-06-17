"""Integration tests for the Product API."""


class TestProductAPI:
    """Tests that go through the full HTTP stack with a real SQLite :memory: DB."""

    def test_create_and_get_product(self, test_client):
        """Create a product via POST, then fetch it via GET."""
        # Create
        response = test_client.post("/api/v1/products", json={
            "sku": "INT-001",
            "name": "Integration Test Product",
            "description": "Test",
            "unit_of_measure": "UN",
            "cost_price": "5.50",
            "selling_price": "15.00",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["sku"] == "INT-001"
        assert data["name"] == "Integration Test Product"
        product_id = data["id"]

        # Get by ID
        response = test_client.get(f"/api/v1/products/{product_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == product_id
        assert data["sku"] == "INT-001"

    def test_list_products_empty(self, test_client):
        """Listing products should return empty list initially."""
        response = test_client.get("/api/v1/products")
        assert response.status_code == 200
        data = response.json()
        assert data["products"] == []
        assert data["total"] == 0

    def test_list_products_with_data(self, test_client):
        """List products after creating one."""
        test_client.post("/api/v1/products", json={
            "sku": "LIST-001", "name": "List Test",
            "cost_price": "10.00", "selling_price": "20.00",
        })
        response = test_client.get("/api/v1/products")
        assert response.status_code == 200
        data = response.json()
        assert len(data["products"]) >= 1
        assert data["total"] >= 1

    def test_create_product_invalid_sku(self, test_client):
        """Creating a product with an invalid SKU should return 422 (Pydantic catches min_length)."""
        response = test_client.post("/api/v1/products", json={
            "sku": "ab",  # Too short
            "name": "Bad SKU",
        })
        assert response.status_code == 422

    def test_create_product_selling_below_cost(self, test_client):
        """Creating a product with selling price below cost should return 400."""
        response = test_client.post("/api/v1/products", json={
            "sku": "OVER-001",
            "name": "Overpriced",
            "cost_price": "50.00",
            "selling_price": "10.00",
        })
        assert response.status_code == 400

    def test_delete_product(self, test_client):
        """Soft-delete a product."""
        # Create
        response = test_client.post("/api/v1/products", json={
            "sku": "DEL-001", "name": "To Delete",
            "cost_price": "1.00", "selling_price": "2.00",
        })
        product_id = response.json()["id"]

        # Delete
        response = test_client.delete(f"/api/v1/products/{product_id}")
        assert response.status_code == 204

        # Should still exist but be inactive
        response = test_client.get(f"/api/v1/products/{product_id}")
        assert response.status_code == 200
        assert response.json()["is_active"] is False

    def test_health_check(self, test_client):
        """Health check endpoint should return 200."""
        response = test_client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
