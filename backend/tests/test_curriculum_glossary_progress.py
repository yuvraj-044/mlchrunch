def test_curriculum_counts_and_search(client):
    resp = client.get("/api/v1/curriculum")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_lessons"] == 110
    assert body["free_lessons"] == 8
    assert len(body["parts"]) == 13  # Intro + 12 Parts

    search = client.get("/api/v1/curriculum?q=XGBoost")
    assert search.status_code == 200
    titles = [x["title"] for x in search.json()["items"]]
    assert "Random Forest and XGBoost" in titles

    part = client.get("/api/v1/curriculum/classical-machine-learning")
    assert part.status_code == 200
    assert len(part.json()["lessons"]) == 23


def test_glossary_listing_and_letter_filter(client):
    resp = client.get("/api/v1/glossary")
    assert resp.status_code == 200
    assert resp.json()["total_terms"] >= 80

    letter = client.get("/api/v1/glossary/a")
    assert letter.status_code == 200
    assert any(t["term"] == "Attention Mechanism" for t in letter.json()["terms"])


def test_progress_sync_requires_auth_and_persists(client):
    unauth = client.get("/api/v1/progress")
    assert unauth.status_code == 401

    client.post("/api/v1/auth/demo", json={"tier": "free"})
    put_resp = client.put("/api/v1/progress", json={"done": ["Linear Regression", "how-netflix-picks-your-next-show"]})
    assert put_resp.status_code == 200
    assert put_resp.json()["done"] == ["linear-regression", "how-netflix-picks-your-next-show"]

    get_resp = client.get("/api/v1/progress")
    assert get_resp.status_code == 200
    assert get_resp.json()["done"] == ["linear-regression", "how-netflix-picks-your-next-show"]
