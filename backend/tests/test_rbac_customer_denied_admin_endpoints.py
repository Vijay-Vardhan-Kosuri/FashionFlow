import pytest

@pytest.mark.django_db
@pytest.mark.parametrize("path", [
    "/api/v1/rbac/roles/",
    "/api/v1/accounts/users/",
    "/api/v1/audit/logs/",
    "/api/v1/payments/summary/",
    "/api/v1/inventory/transfers/",
])
def test_customer_denied_protected_endpoints(customer_client, path):
    assert customer_client.get(path).status_code == 403
