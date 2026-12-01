"""
Tests for the restocking order endpoints.
"""
from datetime import datetime, timedelta

import pytest

import mock_data


@pytest.fixture(autouse=True)
def clean_restocking_orders():
    """Clear the in-memory order list so tests do not affect each other."""
    mock_data.restocking_orders.clear()
    yield
    mock_data.restocking_orders.clear()


def make_order(items, budget=100000):
    return {"items": items, "budget": budget}


class TestForecastPricing:
    """Forecast records carry the data needed to price a restock."""

    def test_forecasts_have_cost_and_lead_time(self, client):
        """Every forecast has a unit cost and lead time."""
        response = client.get("/api/demand")

        assert response.status_code == 200
        for forecast in response.json():
            assert forecast["unit_cost"] > 0
            assert forecast["lead_time_days"] > 0


class TestCreateRestockingOrder:
    """Tests for POST /api/restocking-orders."""

    def test_creates_order_priced_from_server_data(self, client):
        """Total, line cost and status are computed on the server."""
        forecasts = {f["item_sku"]: f for f in client.get("/api/demand").json()}
        wdg = forecasts["WDG-001"]

        response = client.post(
            "/api/restocking-orders",
            json=make_order([{"item_sku": "WDG-001", "quantity": 10}]),
        )

        assert response.status_code == 201
        order = response.json()
        assert order["status"] == "Submitted"
        assert order["order_number"].startswith("RST-")
        assert order["items"][0]["unit_cost"] == wdg["unit_cost"]
        assert order["total_cost"] == round(10 * wdg["unit_cost"], 2)

    def test_lead_time_is_longest_among_items(self, client):
        """The order lead time is the max across its items."""
        forecasts = {f["item_sku"]: f for f in client.get("/api/demand").json()}
        expected = max(
            forecasts["WDG-001"]["lead_time_days"],
            forecasts["FLT-405"]["lead_time_days"],
        )

        response = client.post(
            "/api/restocking-orders",
            json=make_order(
                [
                    {"item_sku": "WDG-001", "quantity": 5},
                    {"item_sku": "FLT-405", "quantity": 5},
                ]
            ),
        )

        order = response.json()
        assert order["lead_time_days"] == expected
        submitted = datetime.fromisoformat(order["submitted_date"])
        delivery = datetime.fromisoformat(order["expected_delivery"])
        assert delivery - submitted == timedelta(days=expected)

    def test_rejects_empty_items(self, client):
        """An order with no items is a 400."""
        response = client.post("/api/restocking-orders", json=make_order([]))

        assert response.status_code == 400

    def test_rejects_unknown_sku(self, client):
        """An unknown SKU is a 400."""
        response = client.post(
            "/api/restocking-orders",
            json=make_order([{"item_sku": "NOPE-999", "quantity": 1}]),
        )

        assert response.status_code == 400
        assert "NOPE-999" in response.json()["detail"]

    def test_rejects_total_over_budget(self, client):
        """A total above the stated budget is a 400 and nothing is stored."""
        response = client.post(
            "/api/restocking-orders",
            json=make_order([{"item_sku": "WDG-001", "quantity": 100}], budget=10),
        )

        assert response.status_code == 400
        assert client.get("/api/restocking-orders").json() == []

    def test_rejects_non_positive_quantity(self, client):
        """Quantity below 1 fails request validation."""
        response = client.post(
            "/api/restocking-orders",
            json=make_order([{"item_sku": "WDG-001", "quantity": 0}]),
        )

        assert response.status_code == 422


class TestListRestockingOrders:
    """Tests for GET /api/restocking-orders."""

    def test_empty_by_default(self, client):
        """No orders exist before anything is submitted."""
        response = client.get("/api/restocking-orders")

        assert response.status_code == 200
        assert response.json() == []

    def test_lists_newest_first(self, client):
        """Submitted orders come back newest first."""
        for sku in ["WDG-001", "FLT-405"]:
            client.post(
                "/api/restocking-orders",
                json=make_order([{"item_sku": sku, "quantity": 1}]),
            )

        orders = client.get("/api/restocking-orders").json()

        assert [o["items"][0]["item_sku"] for o in orders] == ["FLT-405", "WDG-001"]
