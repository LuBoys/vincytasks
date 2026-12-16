import sqlite3

import pytest

from app import create_app


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_home_page(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"VinciTasks" in resp.data
    assert b"/static/style.css" in resp.data
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert "frame-ancestors 'none'" in resp.headers["Content-Security-Policy"]


def test_create_and_list(client):
    resp = client.post("/tasks", json={"title": "Écrire le pipeline"})
    assert resp.status_code == 201
    assert resp.get_json()["done"] is False
    tasks = client.get("/tasks").get_json()
    assert [t["title"] for t in tasks] == ["Écrire le pipeline"]


def test_title_required(client):
    resp = client.post("/tasks", json={"title": "  "})
    assert resp.status_code == 400


def test_create_rejects_non_object_json(client):
    resp = client.post("/tasks", json=["titre"])
    assert resp.status_code == 400


def test_default_priority(client):
    resp = client.post("/tasks", json={"title": "Préparer le TP"})
    assert resp.status_code == 201
    assert resp.get_json()["priority"] == "normale"


@pytest.mark.parametrize("priority", ["basse", "normale", "haute"])
def test_valid_priority(client, priority):
    resp = client.post("/tasks", json={"title": "Préparer le TP", "priority": priority})
    assert resp.status_code == 201
    task = resp.get_json()
    assert task["priority"] == priority
    assert client.get(f"/tasks/{task['id']}").get_json()["priority"] == priority


@pytest.mark.parametrize("priority", ["urgente", "", None, 42, [], {}])
def test_invalid_priority(client, priority):
    resp = client.post("/tasks", json={"title": "Préparer le TP", "priority": priority})
    assert resp.status_code == 400
    assert client.get("/tasks").get_json() == []


def test_existing_database_gets_default_priority(tmp_path):
    database = tmp_path / "existing.db"
    with sqlite3.connect(database) as db:
        db.execute(
            "CREATE TABLE tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)"
        )
        db.execute("INSERT INTO tasks (title) VALUES (?)", ("Tâche existante",))
    db.close()

    app = create_app({"TESTING": True, "DATABASE": str(database)})
    tasks = app.test_client().get("/tasks").get_json()
    assert tasks == [{"id": 1, "title": "Tâche existante", "done": False, "priority": "normale"}]


def test_complete_task(client):
    task_id = client.post("/tasks", json={"title": "Relire la PR"}).get_json()["id"]
    resp = client.post(f"/tasks/{task_id}/done")
    assert resp.status_code == 200
    assert resp.get_json()["done"] is True


def test_unknown_task(client):
    assert client.get("/tasks/999").status_code == 404


def test_search(client):
    client.post("/tasks", json={"title": "Configurer la CI"})
    client.post("/tasks", json={"title": "Déployer en recette"})
    titles = [t["title"] for t in client.get("/tasks/search?q=CI").get_json()]
    assert titles == ["Configurer la CI"]


def test_search_treats_sql_as_text(client):
    client.post("/tasks", json={"title": "Tâche privée"})
    resp = client.get("/tasks/search", query_string={"q": "' OR 1=1 --"})
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_import_yaml_titles(client):
    resp = client.post("/tasks/import", data="- Première tâche\n- Deuxième tâche\n")
    assert resp.status_code == 201
    assert resp.get_json() == {"imported": 2}
    assert [task["title"] for task in client.get("/tasks").get_json()] == [
        "Première tâche",
        "Deuxième tâche",
    ]


def test_import_rejects_unsafe_yaml(client, tmp_path):
    marker = tmp_path / "commande-executee"
    payload = f'!!python/object/apply:os.system ["touch {marker}"]'
    resp = client.post("/tasks/import", data=payload)
    assert resp.status_code == 400
    assert not marker.exists()


def test_import_rejects_non_list_yaml(client):
    resp = client.post("/tasks/import", data="titre: tâche")
    assert resp.status_code == 400


def test_import_rejects_malformed_yaml(client):
    resp = client.post("/tasks/import", data="- [non fermé")
    assert resp.status_code == 400


def test_import_rejects_oversized_body(client):
    resp = client.post("/tasks/import", data="a" * (64 * 1024 + 1))
    assert resp.status_code == 413
