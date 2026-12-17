def test_health_endpoint(api_client):
    res = api_client.get("/api/health/")
    assert res.status_code == 200 and res.data["status"] == "ok" if hasattr(res, "data") else b"ok" in res.content
