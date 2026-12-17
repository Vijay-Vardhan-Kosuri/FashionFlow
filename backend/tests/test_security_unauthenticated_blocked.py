import pytest

@pytest.mark.django_db
@pytest.mark.parametrize("url", [
    "/api/v1/products/",
    "/api/v1/inventory/",
    "/api/v1/orders/",
    "/api/v1/customers/",
    "/api/v1/rbac/roles/",
    "/api/v1/audit/logs/",
])
def test_unauthenticated_requests_rejected(api_client, url):
    assert api_client.get(url).status_code == 401
