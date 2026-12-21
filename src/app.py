import sqlite3
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, flash

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE = BASE_DIR / "instance" / "student_tasks.db"

app = Flask(__name__)
app.secret_key = "student-task-manager-secret-key"


def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)

    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL UNIQUE,
            description TEXT
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(150) NOT NULL,
            description TEXT,
            deadline DATETIME,
            priority VARCHAR(20) DEFAULT 'Средний',
            status VARCHAR(20) DEFAULT 'Не выполнено',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            category_id INTEGER,
            FOREIGN KEY (category_id) REFERENCES categories (id)
        )
    """)

    default_categories = [
        ("Учёба", "Задания по учёбе"),
        ("Лабораторные", "Лабораторные работы"),
        ("Экзамены", "Подготовка к экзаменам")
    ]

    connection.executemany(
        "INSERT OR IGNORE INTO categories (name, description) VALUES (?, ?)",
        default_categories
    )

    connection.commit()
    connection.close()


@app.route("/")
def index():
    connection = get_db_connection()

    tasks = connection.execute("""
        SELECT tasks.*, categories.name AS category_name
        FROM tasks
        LEFT JOIN categories ON tasks.category_id = categories.id
        ORDER BY
            CASE tasks.status WHEN 'Не выполнено' THEN 0 ELSE 1 END,
            tasks.deadline IS NULL,
            tasks.deadline ASC
    """).fetchall()

    total = connection.execute(
        "SELECT COUNT(*) FROM tasks"
    ).fetchone()[0]

    completed = connection.execute(
        "SELECT COUNT(*) FROM tasks WHERE status = 'Выполнено'"
    ).fetchone()[0]

    connection.close()

    return render_template(
        "index.html",
        tasks=tasks,
        total=total,
        completed=completed
    )


@app.route("/add", methods=["GET", "POST"])
def add_task():
    connection = get_db_connection()
    categories = connection.execute(
        "SELECT * FROM categories ORDER BY name"
    ).fetchall()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        deadline = request.form.get("deadline") or None
        priority = request.form.get("priority", "Средний")
        category_id = request.form.get("category_id") or None

        if not title:
            flash("Введите название задания.", "error")
            connection.close()
            return render_template("task_form.html", categories=categories, task=None)

        if priority not in ("Низкий", "Средний", "Высокий"):
            priority = "Средний"

        connection.execute("""
            INSERT INTO tasks (title, description, deadline, priority, category_id)
            VALUES (?, ?, ?, ?, ?)
        """, (title, description, deadline, priority, category_id))

        connection.commit()
        connection.close()

        flash("Задание успешно добавлено.", "success")
        return redirect(url_for("index"))

    connection.close()
    return render_template("task_form.html", categories=categories, task=None)


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    connection = get_db_connection()

    task = connection.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()

    if task is None:
        connection.close()
        flash("Задание не найдено.", "error")
        return redirect(url_for("index"))

    categories = connection.execute(
        "SELECT * FROM categories ORDER BY name"
    ).fetchall()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        deadline = request.form.get("deadline") or None
        priority = request.form.get("priority", "Средний")
        category_id = request.form.get("category_id") or None

        if not title:
            flash("Введите название задания.", "error")
            connection.close()
            return render_template(
                "task_form.html", categories=categories, task=task
            )

        if priority not in ("Низкий", "Средний", "Высокий"):
            priority = "Средний"

        connection.execute("""
            UPDATE tasks
            SET title = ?, description = ?, deadline = ?,
                priority = ?, category_id = ?
            WHERE id = ?
        """, (title, description, deadline, priority, category_id, task_id))

        connection.commit()
        connection.close()

        flash("Задание обновлено.", "success")
        return redirect(url_for("index"))

    connection.close()
    return render_template("task_form.html", categories=categories, task=task)


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    connection = get_db_connection()

    connection.execute("""
        UPDATE tasks
        SET status = CASE
            WHEN status = 'Выполнено' THEN 'Не выполнено'
            ELSE 'Выполнено'
        END
        WHERE id = ?
    """, (task_id,))

    connection.commit()
    connection.close()

    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    connection = get_db_connection()

    connection.execute(
        "DELETE FROM tasks WHERE id = ?", (task_id,)
    )

    connection.commit()
    connection.close()

    flash("Задание удалено.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
