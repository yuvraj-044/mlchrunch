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
    part_json = part.json()
    assert len(part_json["lessons"]) == 23
    assert part_json["topic"]["introduction"]
    assert len(part_json["topic"]["learning_objectives"]) >= 3
    assert len(part_json["topic"]["subtopics_meta"]) == 4
    assert len(part_json["topic"]["related_topics"]) >= 2
    assert part_json["topic"]["summary"]
    assert len(part_json["topic"]["practical_applications"]) >= 2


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


def test_lesson_exercise_stripping_validation_and_persistence(client):
    # Sign in as Pro so both free and pro lessons with exercises are accessible
    login = client.post("/api/v1/auth/demo", json={"tier": "pro"})
    assert login.status_code == 200

    # Verify linear-regression upgraded schema & answer stripping
    les_resp = client.get("/api/v1/lessons/linear-regression")
    assert les_resp.status_code == 200
    lesson = les_resp.json()["state"]["lesson"]
    assert len(lesson["steps"]) == 9
    assert "code" in lesson["steps"][5]
    assert len(lesson["practical_applications"]) >= 1
    assert len(lesson["common_mistakes"]) >= 1

    ex_step = lesson["steps"][2]["exercise"]
    assert "prompt" in ex_step
    assert "correct_index" not in ex_step
    assert "explanation" not in ex_step

    # Incorrect attempt
    wrong = client.post("/api/v1/lessons/linear-regression/exercise/check", json={"step_index": 2, "selected_index": 0})
    assert wrong.status_code == 200
    assert wrong.json()["correct"] is False
    assert wrong.json()["saved"] is True

    # Correct attempt overwrites latest attempt per step_index
    right = client.post("/api/v1/lessons/linear-regression/exercise/check", json={"step_index": 2, "selected_index": 2})
    assert right.status_code == 200
    assert right.json()["correct"] is True
    assert right.json()["expected_index"] == 2
    assert "370k" in right.json()["explanation"]

    # Attempts persist across requests
    att = client.get("/api/v1/lessons/linear-regression/exercise/attempts")
    assert att.status_code == 200
    assert att.json()["attempts"]["2"]["selected_answer"] == "2"
    assert att.json()["attempts"]["2"]["is_correct"] is True


def test_complete_curriculum_parity_and_chapter_related_links(client):
    import json
    from pathlib import Path
    from app.curriculum_catalog import build_curriculum_records, build_topic_records
    from app.glossary_catalog import build_glossary_records

    manifest_path = Path(__file__).resolve().parents[2] / "docs" / "curriculum" / "curriculum_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest_by_slug = {m["slug"]: m for m in manifest["lessons"]}

    topics = build_topic_records()
    lessons = build_curriculum_records(build_glossary_records())
    countable = [l for l in lessons if l["slug"] != "welcome"]

    assert len(topics) == 13
    assert len(countable) == 110

    total_steps = 0
    for l in countable:
        expected_steps = len(manifest_by_slug[l["slug"]]["step_titles"])
        assert len(l["steps"]) == expected_steps
        assert len(l["steps"]) in (9, 10)
        total_steps += len(l["steps"])
        assert any("exercise" in s for s in l["steps"])
        assert not any("if naive baselines fail" in str(s).lower() for s in l["steps"])

    assert total_steps == 1083

    # Verify related links filter strictly by chapter_title and exclude self, prev, and next
    locked_resp = client.get("/api/v1/lessons/decision-trees")
    assert locked_resp.status_code == 200
    body = locked_resp.json()
    assert body["state"]["kind"] == "locked"
    related_slugs = [r["slug"] for r in body["state"]["outline"]["related"]]
    excluded = {"decision-trees", body["prev"]["slug"], body["next"]["slug"]}
    assert related_slugs
    assert not (set(related_slugs) & excluded)


def test_every_topic_subtopic_lesson_route_and_404s(client):
    import json
    from pathlib import Path
    from app.curriculum_catalog import slugify

    manifest_path = Path(__file__).resolve().parents[2] / "docs" / "curriculum" / "curriculum_manifest.json"
    manifest = json.loads(manifest_path.read_text())

    # Sign in as Pro so we verify full unlocked content & chapter slugs on every route
    login = client.post("/api/v1/auth/demo", json={"tier": "pro"})
    assert login.status_code == 200

    cur = client.get("/api/v1/curriculum")
    assert cur.status_code == 200
    parts = cur.json()["parts"]
    assert len(parts) == 13

    # Validate all 13 Topic endpoints + prev/next topic links
    for i, part in enumerate(parts):
        r = client.get(f"/api/v1/curriculum/{part['part_slug']}")
        assert r.status_code == 200
        pj = r.json()
        assert pj["part_slug"] == part["part_slug"]
        assert (pj["prev_topic"] is None) == (i == 0)
        assert (pj["next_topic"] is None) == (i == len(parts) - 1)
        for st in pj["topic"]["subtopics_meta"]:
            assert st["slug"] == slugify(st["title"])

    # Validate all 15 Subtopic endpoints from manifest
    manifest_subtopics = [st for st in manifest["subtopics"]]
    assert len(manifest_subtopics) == 15
    for s_idx, st in enumerate(manifest_subtopics):
        pslug = st["part_slug"]
        sslug = slugify(st["title"])
        sr = client.get(f"/api/v1/curriculum/{pslug}/{sslug}")
        assert sr.status_code == 200, f"Subtopic failed: {pslug}/{sslug}"
        sj = sr.json()
        assert sj["subtopic"]["title"] == st["title"]
        assert [l["slug"] for l in sj["lessons"]] == st["lessons"]
        assert (sj["prev_subtopic"] is None) == (s_idx == 0)
        assert (sj["next_subtopic"] is None) == (s_idx == len(manifest_subtopics) - 1)

    # Validate every single one of the 110 manifest lessons + welcome + prev/next sequence
    assert client.get("/api/v1/lessons/welcome").json()["state"]["kind"] == "welcome"
    ordered = manifest["lessons"]
    assert len(ordered) == 110
    for idx, m in enumerate(ordered):
        lr = client.get(f"/api/v1/lessons/{m['slug']}")
        assert lr.status_code == 200, f"Lesson route failed: {m['slug']}"
        body = lr.json()
        assert body["state"]["kind"] == "ok"
        les = body["state"]["lesson"]
        assert les["slug"] == m["slug"]
        assert les["title"] == m["title"]
        assert len(les["steps"]) == len(m["step_titles"])
        if idx == 0:
            assert body["prev"] is None
        else:
            assert body["prev"]["slug"] == ordered[idx - 1]["slug"]
        if idx == len(ordered) - 1:
            assert body["next"] is None
        else:
            assert body["next"]["slug"] == ordered[idx + 1]["slug"]

    # Validate 404 responses on invalid topic, mismatched subtopic, invalid lesson, invalid glossary
    assert client.get("/api/v1/curriculum/no-such-part").status_code == 404
    assert client.get("/api/v1/curriculum/classical-machine-learning/2-1-neural-network-foundations").status_code == 404
    assert client.get("/api/v1/curriculum/intro/no-such-subtopic").status_code == 404
    assert client.get("/api/v1/lessons/no-such-lesson").status_code == 404
    assert client.get("/api/v1/glossary/zz").status_code == 404


def test_e2e_learning_workflow_resume_and_account_isolation(client):
    # 1. Register fresh Learner A (starts at 0 completed, 0 exercises, no last_visited)
    reg_a = client.post(
        "/api/v1/auth/register",
        json={"email": "alice.learner@example.com", "password": "Password123!", "display_name": "Alice"},
    )
    assert reg_a.status_code == 200
    prog_a0 = client.get("/api/v1/progress").json()
    assert prog_a0["completed_count"] == 0
    assert prog_a0["overall_percent"] == 0
    assert prog_a0["last_visited"] is None
    assert prog_a0["quiz_summary"]["solved_count"] == 0

    # 2. Browse Topic -> Subtopic -> Lesson & visit step 4
    topic_r = client.get("/api/v1/curriculum/classical-machine-learning").json()
    assert topic_r["progress"] == {"completed_count": 0, "total_count": 23, "percent": 0}
    sub_r = client.get("/api/v1/curriculum/classical-machine-learning/1-1-regression-basics").json()
    assert sub_r["progress"] == {"completed_count": 0, "total_count": 5, "percent": 0}

    visit_r = client.post("/api/v1/progress/visit", json={"lesson_slug": "linear-regression", "step": 4})
    assert visit_r.status_code == 200
    vj = visit_r.json()
    assert vj["last_visited"]["slug"] == "linear-regression"
    assert vj["last_visited"]["step"] == 4
    assert vj["resume_target"]["slug"] == "linear-regression"
    assert vj["resume_target"]["step"] == 4
    assert vj["resume_target"]["reason"] == "last_visited"

    # Returning to lesson without explicit ?step reflects saved step 4
    les_a = client.get("/api/v1/lessons/linear-regression").json()["state"]["lesson"]
    assert les_a["last_step"] == 4
    assert les_a["completed"] is False

    # 3. Submit incorrect then correct MCQ answers -> verify feedback and live quiz stats
    ex_wrong = client.post("/api/v1/lessons/linear-regression/exercise/check", json={"step_index": 2, "selected_index": 1})
    assert ex_wrong.status_code == 200
    assert ex_wrong.json()["correct"] is False
    assert ex_wrong.json()["lesson_quiz"] == {"attempted": 1, "solved": 0, "total": 2}

    ex_right = client.post("/api/v1/lessons/linear-regression/exercise/check", json={"step_index": 2, "selected_index": 2})
    assert ex_right.status_code == 200
    assert ex_right.json()["correct"] is True
    assert ex_right.json()["lesson_quiz"] == {"attempted": 1, "solved": 1, "total": 2}

    # 4. Complete lesson -> verify real topic & subtopic progress update + next lesson becomes resume target
    comp_r = client.put("/api/v1/progress", json={"done": ["linear-regression"]})
    assert comp_r.status_code == 200
    cj = comp_r.json()
    assert cj["done"] == ["linear-regression"]
    assert cj["completed_count"] == 1
    assert cj["quiz_summary"]["solved_count"] == 1
    assert cj["resume_target"]["slug"] == "how-netflix-picks-your-next-show"

    topic_a1 = client.get("/api/v1/curriculum/classical-machine-learning").json()
    assert topic_a1["progress"] == {"completed_count": 1, "total_count": 23, "percent": 4}
    sub_a1 = client.get("/api/v1/curriculum/classical-machine-learning/1-1-regression-basics").json()
    assert sub_a1["progress"] == {"completed_count": 1, "total_count": 5, "percent": 20}
    assert next(l for l in sub_a1["lessons"] if l["slug"] == "linear-regression")["completed"] is True

    # 5. Sign out -> signed-out / Anonymous must see zero progress leakage from Alice
    assert client.post("/api/v1/auth/signout").status_code == 200
    assert client.get("/api/v1/progress").status_code == 401
    anon_topic = client.get("/api/v1/curriculum/classical-machine-learning").json()
    assert anon_topic["progress"] == {"completed_count": 0, "total_count": 23, "percent": 0}

    # 6. Register Learner B -> verify zero state leakage and independent progression
    reg_b = client.post(
        "/api/v1/auth/register",
        json={"email": "bob.learner@example.com", "password": "Password123!", "display_name": "Bob"},
    )
    assert reg_b.status_code == 200
    prog_b0 = client.get("/api/v1/progress").json()
    assert prog_b0["completed_count"] == 0
    assert prog_b0["last_visited"] is None
    assert prog_b0["quiz_summary"]["solved_count"] == 0
    assert client.get("/api/v1/lessons/linear-regression/exercise/attempts").json()["attempts"] == {}

    # Bob completes Vectors & Matrices instead
    client.put("/api/v1/progress", json={"done": ["vectors-and-matrices"]})
    assert client.get("/api/v1/progress").json()["done"] == ["vectors-and-matrices"]

    # 7. Sign back in as Alice -> verify Alice's exact completion, step 4 history, and quiz attempts survived untouched
    client.post("/api/v1/auth/signout")
    login_a = client.post("/api/v1/auth/login", json={"email": "alice.learner@example.com", "password": "Password123!"})
    assert login_a.status_code == 200
    prog_a_back = client.get("/api/v1/progress").json()
    assert prog_a_back["done"] == ["linear-regression"]
    assert prog_a_back["last_visited"]["slug"] == "linear-regression"
    assert prog_a_back["last_visited"]["step"] == 4
    assert prog_a_back["lesson_steps"]["linear-regression"] == 4
    assert prog_a_back["quiz_summary"]["solved_count"] == 1
    assert client.get("/api/v1/lessons/linear-regression/exercise/attempts").json()["attempts"]["2"]["is_correct"] is True
