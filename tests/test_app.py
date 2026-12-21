import pytest

import src.app as application


@pytest.fixture
def client(tmp_path, monkeypatch):
    database = tmp_path / "test.db"
    monkeypatch.setattr(application, "DATABASE", database)

    application.init_db()

    application.app.config["TESTING"] = True

    with application.app.test_client() as client:
        yield client


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Мои учебные задания".encode() in response.data


def test_add_task(client):
    response = client.post("/add", data={
        "title": "Подготовить лабораторную",
        "description": "Лабораторная работа №1",
        "deadline": "2026-12-25T18:00",
        "priority": "Высокий",
        "category_id": "1"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert "Подготовить лабораторную".encode() in response.data


def test_add_task_without_title(client):
    response = client.post("/add", data={
        "title": "",
        "description": "Описание"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert "Введите название задания.".encode() in response.data


def test_edit_task(client):
    client.post("/add", data={
        "title": "Старое название",
        "priority": "Средний"
    })

    connection = application.get_db_connection()
    task = connection.execute(
        "SELECT id FROM tasks"
    ).fetchone()
    connection.close()

    response = client.post(f"/edit/{task['id']}", data={
        "title": "Новое название",
        "description": "Обновлённое описание",
        "priority": "Высокий"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert "Новое название".encode() in response.data


def test_complete_task(client):
    client.post("/add", data={
        "title": "Тестовое задание",
        "priority": "Средний"
    })

    connection = application.get_db_connection()
    task = connection.execute(
        "SELECT id FROM tasks"
    ).fetchone()
    connection.close()

    client.post(f"/complete/{task['id']}")

    connection = application.get_db_connection()
    result = connection.execute(
        "SELECT status FROM tasks WHERE id = ?", (task["id"],)
    ).fetchone()
    connection.close()

    assert result["status"] == "Выполнено"


def test_delete_task(client):
    client.post("/add", data={
        "title": "Задание для удаления",
        "priority": "Низкий"
    })

    connection = application.get_db_connection()
    task = connection.execute(
        "SELECT id FROM tasks"
    ).fetchone()
    connection.close()

    response = client.post(
        f"/delete/{task['id']}",
        follow_redirects=True
    )

    assert response.status_code == 200

    connection = application.get_db_connection()
    result = connection.execute(
        "SELECT id FROM tasks WHERE id = ?", (task["id"],)
    ).fetchone()
    connection.close()

    assert result is None
