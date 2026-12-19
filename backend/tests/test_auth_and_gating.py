def test_register_login_profile_and_signout(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "alice@example.com", "password": "Password123!", "display_name": "Alice"},
    )
    assert reg.status_code == 200
    data = reg.json()
    assert data["account"]["signed_in"] is True
    assert data["account"]["plan"] == "free"
    assert data["account"]["paid"] is False

    # Protected lesson must be gated for free user
    locked = client.get("/api/v1/lessons/the-transformer-block")
    assert locked.status_code == 200
    assert locked.json()["state"]["kind"] == "locked"
    assert "lesson" not in locked.json()["state"]

    # Free lesson must return full steps and SVG diagrams
    free_les = client.get("/api/v1/lessons/linear-regression")
    assert free_les.status_code == 200
    assert free_les.json()["state"]["kind"] == "ok"
    assert len(free_les.json()["state"]["lesson"]["steps"]) >= 6

    # Update profile
    upd = client.patch("/api/v1/auth/profile", json={"display_name": "Alice ML", "theme": "dark"})
    assert upd.status_code == 200
    assert upd.json()["display_name"] == "Alice ML"
    assert upd.json()["theme"] == "dark"

    # Sign out
    out = client.post("/api/v1/auth/signout")
    assert out.status_code == 200
    assert client.get("/api/v1/auth/me").json()["signed_in"] is False

    # Login back
    login = client.post("/api/v1/auth/login", json={"email": "alice@example.com", "password": "Password123!"})
    assert login.status_code == 200
    assert login.json()["account"]["display_name"] == "Alice ML"


def test_demo_accounts_free_vs_pro(client):
    free_resp = client.post("/api/v1/auth/demo", json={"tier": "free"})
    assert free_resp.status_code == 200
    assert free_resp.json()["account"]["paid"] is False
    assert client.get("/api/v1/lessons/attention").json()["state"]["kind"] == "locked"

    pro_resp = client.post("/api/v1/auth/demo", json={"tier": "pro"})
    assert pro_resp.status_code == 200
    assert pro_resp.json()["account"]["paid"] is True
    unlocked = client.get("/api/v1/lessons/attention")
    assert unlocked.status_code == 200
    assert unlocked.json()["state"]["kind"] == "ok"
    assert len(unlocked.json()["state"]["lesson"]["steps"]) >= 6
