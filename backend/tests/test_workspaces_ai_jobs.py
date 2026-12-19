def test_workspaces_file_upload_notes_ai_and_jobs(client):
    client.post("/api/v1/auth/demo", json={"tier": "pro"})

    # Create workspace
    ws = client.post("/api/v1/workspaces", json={"name": "LLM Research", "description": "Notes & CSVs"})
    assert ws.status_code == 201
    ws_id = ws.json()["id"]

    # Upload CSV dataset
    csv_bytes = b"x,y\n1,10\n2,20\n3,30\n"
    up = client.post(
        f"/api/v1/workspaces/{ws_id}/files",
        files={"file": ("sample.csv", csv_bytes, "text/csv")},
    )
    assert up.status_code == 201
    file_id = up.json()["id"]
    profile = up.json()["profile_summary"]
    assert profile["rows"] == 3
    assert profile["columns"] == 2
    assert profile["column_profiles"][1]["mean"] == 20.0

    # Download uploaded file
    dl = client.get(f"/api/v1/files/{file_id}/download")
    assert dl.status_code == 200
    assert dl.content == csv_bytes

    # Create and update note
    note = client.post("/api/v1/notes", json={"lesson_slug": "linear-regression", "workspace_id": ws_id, "content": "Initial note"})
    assert note.status_code == 201
    note_id = note.json()["id"]
    upd = client.patch(f"/api/v1/notes/{note_id}", json={"content": "Updated note"})
    assert upd.status_code == 200
    assert upd.json()["content"] == "Updated note"

    # Ask AI Tutor
    ai_resp = client.post(
        "/api/v1/ai/ask",
        json={"question": "Why square residuals in MSE?", "lesson_slug": "linear-regression", "workspace_id": ws_id, "mode": "interview_drill"},
    )
    assert ai_resp.status_code == 200
    assert ai_resp.json()["provider_used"] == "local-rag"
    assert "MSE" in ai_resp.json()["answer"]

    # Background job execution (dataset analysis)
    job = client.post("/api/v1/jobs", json={"job_type": "dataset_analysis", "workspace_id": ws_id, "file_id": file_id})
    assert job.status_code == 202
    job_id = job.json()["id"]

    job_status = client.get(f"/api/v1/jobs/{job_id}")
    assert job_status.status_code == 200
    assert job_status.json()["status"] == "completed"
    assert len(job_status.json()["output_payload"]["ml_readiness_recommendations"]) >= 1

    # User isolation: register a second user and ensure they cannot read first user's workspace or job
    client.post("/api/v1/auth/register", json={"email": "bob@example.com", "password": "Password123!", "display_name": "Bob"})
    assert client.get(f"/api/v1/workspaces/{ws_id}/files").status_code == 404
    assert client.get(f"/api/v1/jobs/{job_id}").status_code == 404
