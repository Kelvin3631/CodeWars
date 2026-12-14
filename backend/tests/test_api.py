"""API tests: auth, RBAC-relevant behaviour, progression rules, hidden test protection.

Run with: pytest -q   (needs the packages in requirements.txt; no MySQL or Judge0 required)
"""
from app.models import Course, Exercise, Lesson, ProgrammingLanguage, TestCase, User
from app.services.code_execution import ExecResult

from tests.conftest import auth_headers, register


def make_course(db, lessons=2, with_exercise=True):
    lang = ProgrammingLanguage(name="Python", slug="python", runtime_identifier="python", monaco_language="python")
    db.add(lang); db.flush()
    courses = []
    for order, level in enumerate(["beginner", "intermediate"], start=1):
        c = Course(language_id=lang.id, title=f"Python {level}", level=level, level_order=order)
        db.add(c); courses.append(c)
    db.flush()
    ids = []
    for i in range(1, lessons + 1):
        l = Lesson(course_id=courses[0].id, title=f"L{i}", lesson_order=i, content="x")
        db.add(l); db.flush(); ids.append(l.id)
        if with_exercise:
            ex = Exercise(lesson_id=l.id, title=f"E{i}", passing_score=100)
            ex.test_cases = [TestCase(input_data="1", expected_output="2", is_hidden=False),
                             TestCase(input_data="SECRET-IN", expected_output="SECRET-OUT", is_hidden=True)]
            db.add(ex)
    adv = Lesson(course_id=courses[1].id, title="Inter 1", lesson_order=1, content="x")
    db.add(adv); db.commit()
    return lang, courses, ids, adv.id


# ---------- authentication ----------
def test_register_login_me(client):
    r = register(client)
    assert r.status_code == 201
    body = r.json()
    assert "password_hash" not in body["user"] and "password" not in body["user"]
    assert body["user"]["role"] == "student"
    r = client.post("/api/auth/login", json={"identifier": "ADA", "password": "Passw0rdx"})
    assert r.status_code == 200
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {r.json()['access_token']}"})
    assert me.status_code == 200 and me.json()["username"] == "ada"
    assert "password_hash" not in me.json()


def test_duplicate_account_rejected(client):
    assert register(client).status_code == 201
    assert register(client, email="other@example.com").status_code == 409  # same username
    assert register(client, username="other").status_code == 409  # same email


def test_password_mismatch_and_weak_rejected(client):
    r = client.post("/api/auth/register", json={"full_name": "A B", "username": "abc", "email": "a@b.co",
                                                  "password": "Passw0rdx", "confirm_password": "different1"})
    assert r.status_code == 422
    r = client.post("/api/auth/register", json={"full_name": "A B", "username": "abc", "email": "a@b.co",
                                                  "password": "allletters", "confirm_password": "allletters"})
    assert r.status_code == 422


def test_invalid_credentials_and_unauthorized(client):
    register(client)
    assert client.post("/api/auth/login", json={"identifier": "ada", "password": "wrong"}).status_code == 401
    assert client.post("/api/auth/login", json={"identifier": "nobody", "password": "x"}).status_code == 401
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/progress", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_role_cannot_be_self_assigned(client, db):
    r = client.post("/api/auth/register", json={"full_name": "Eve", "username": "eve", "email": "eve@x.co",
                                                  "password": "Passw0rdx", "confirm_password": "Passw0rdx", "role": "admin"})
    assert r.status_code == 201 and r.json()["user"]["role"] == "student"


def test_password_change_invalidates_old_tokens(client):
    h = auth_headers(client)
    r = client.post("/api/users/me/password", headers=h, json={"current_password": "Passw0rdx", "new_password": "Newpass123"})
    assert r.status_code == 200
    assert client.get("/api/auth/me", headers=h).status_code == 401
    new = {"Authorization": f"Bearer {r.json()['access_token']}"}
    assert client.get("/api/auth/me", headers=new).status_code == 200


def test_suspended_user_blocked(client, db):
    h = auth_headers(client)
    u = db.query(User).first(); u.account_status = "suspended"; db.commit()
    assert client.get("/api/auth/me", headers=h).status_code == 403


# ---------- progression ----------
def test_locked_lesson_not_accessible(client, db):
    _, _, ids, adv = make_course(db)
    h = auth_headers(client)
    assert client.get(f"/api/lessons/{ids[0]}", headers=h).status_code == 200
    assert client.get(f"/api/lessons/{ids[1]}", headers=h).status_code == 404  # needs lesson 1 first
    assert client.get(f"/api/lessons/{adv}", headers=h).status_code == 404  # next level locked


def test_opening_a_lesson_does_not_complete_it(client, db):
    _, courses, ids, _ = make_course(db)
    h = auth_headers(client)
    client.get(f"/api/lessons/{ids[0]}", headers=h)
    assert client.get(f"/api/progress/{courses[0].id}", headers=h).json()["progress_percentage"] == 0
    assert client.post(f"/api/lessons/{ids[0]}/complete", headers=h).status_code == 409


def test_submit_pass_completes_lesson_and_unlocks_next(client, db, fake_exec):
    _, courses, ids, _ = make_course(db)
    h = auth_headers(client)
    ex = db.query(Exercise).filter_by(lesson_id=ids[0]).one()
    fake_exec["fn"] = lambda src, stdin: ExecResult("ok", "2" if stdin == "1" else "SECRET-OUT", "", "", 0.01, 1)
    r = client.post(f"/api/exercises/{ex.id}/submit", headers=h, json={"source_code": "print(1)"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["exercise_passed"] and body["score"] == 100 and body["lesson_completed"]
    assert client.get(f"/api/lessons/{ids[1]}", headers=h).status_code == 200
    assert client.get(f"/api/progress/{courses[0].id}", headers=h).json()["progress_percentage"] == 50.0


def test_failed_submission_keeps_lesson_incomplete(client, db, fake_exec):
    _, _, ids, _ = make_course(db)
    h = auth_headers(client)
    ex = db.query(Exercise).filter_by(lesson_id=ids[0]).one()
    fake_exec["fn"] = lambda src, stdin: ExecResult("ok", "wrong", "", "", 0.01, 1)
    body = client.post(f"/api/exercises/{ex.id}/submit", headers=h, json={"source_code": "x"}).json()
    assert body["status"] == "failed" and body["score"] == 0 and not body["lesson_completed"]
    assert client.post(f"/api/lessons/{ids[0]}/complete", headers=h).status_code == 409
    assert client.get(f"/api/lessons/{ids[1]}", headers=h).status_code == 404


# ---------- hidden test protection ----------
def test_hidden_tests_never_in_responses(client, db, fake_exec):
    _, _, ids, _ = make_course(db)
    h = auth_headers(client)
    ex = db.query(Exercise).filter_by(lesson_id=ids[0]).one()
    fake_exec["fn"] = lambda src, stdin: ExecResult("ok", "wrong-answer", "", "", 0.01, 1)
    texts = [
        client.get(f"/api/exercises/{ex.id}", headers=h).text,
        client.get(f"/api/lessons/{ids[0]}", headers=h).text,
        client.post(f"/api/exercises/{ex.id}/submit", headers=h, json={"source_code": "x"}).text,
    ]
    for t in texts:
        assert "SECRET-IN" not in t and "SECRET-OUT" not in t
    assert client.get(f"/api/exercises/{ex.id}", headers=h).json()["hidden_test_count"] == 1


def test_submission_code_is_owner_only(client, db, fake_exec):
    _, _, ids, _ = make_course(db)
    h1 = auth_headers(client)
    h2 = auth_headers(client, name="Bob B", username="bob", email="bob@example.com")
    ex = db.query(Exercise).filter_by(lesson_id=ids[0]).one()
    sub = client.post(f"/api/exercises/{ex.id}/submit", headers=h1, json={"source_code": "mine"}).json()["id"]
    assert client.get(f"/api/exercises/submissions/{sub}/code", headers=h1).status_code == 200
    assert client.get(f"/api/exercises/submissions/{sub}/code", headers=h2).status_code == 404


def test_execution_service_down_returns_503(client, db, monkeypatch):
    from app.services.code_execution import ExecutionServiceError
    _, _, ids, _ = make_course(db)
    h = auth_headers(client)
    ex = db.query(Exercise).filter_by(lesson_id=ids[0]).one()

    def boom(*a, **k):
        raise ExecutionServiceError("down")
    monkeypatch.setattr("app.routers.exercises.execute", boom)
    r = client.post(f"/api/exercises/{ex.id}/run", headers=h, json={"source_code": "x"})
    assert r.status_code == 503 and "down" not in r.text
