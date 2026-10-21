def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_link(client):
    response = client.post("/links", json={"url": "https://example.com"})
    assert response.status_code == 201
    body = response.json()
    assert "code" in body
    assert body["original_url"] == "https://example.com/"

def test_create_link_invalid_url(client):
    response = client.post("/links", json={"url": "not a url"})
    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["type"] == "url_parsing"
    assert error["loc"] == ["body", "url"]    

def test_redirect(client):
    created = client.post("/links", json={"url": "https://example.com"})
    code = created.json()["code"]

    response = client.get(f"/{code}", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["location"] == "https://example.com/"    


def test_stats_after_redirect(client):
    created = client.post("/links", json={"url": "https://example.com"})
    code = created.json()["code"]

    client.get(f"/{code}", follow_redirects=False)

    response = client.get(f"/links/{code}/stats")

    assert response.status_code == 200
    assert response.json()["clicks"] == 1