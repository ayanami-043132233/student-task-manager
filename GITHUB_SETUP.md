# Створення GitHub-репозиторію

1. Увійдіть у https://github.com/.
2. Натисніть **New repository**.
3. Repository name: `student-task-manager`.
4. Description: `Student task management web application`.
5. Оберіть **Public** (якщо це дозволено вимогами курсу).
6. Не додавайте README, .gitignore або License через GitHub, оскільки вони вже є в цьому наборі.
7. Створіть репозиторій.
8. Розпакуйте ZIP-архів і відкрийте папку `student-task-manager` у терміналі.
9. Виконайте команди:

```bash
git init
git add .
git commit -m "chore: initialize Student Task Manager project"
git branch -M main
git remote add origin https://github.com/ВАШ_ЛОГІН/student-task-manager.git
git push -u origin main
```

Замініть `ВАШ_ЛОГІН` на свій GitHub username.

Після завантаження відкрийте `docs/team.docx` і `README.md`, замініть `[ПІБ студента]` та вставте посилання на репозиторій.
