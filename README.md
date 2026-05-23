# Итоговая работа на Flask

Веб-приложение для итоговой работы: Flask, шаблоны Jinja2, база данных SQLite, регистрация и авторизация с хешированием паролей.

## Что реализовано

- Flask-приложение с несколькими страницами
- шаблоны `base.html`, `home.html`, `register.html`, `login.html`, `dashboard.html`
- база данных SQLite через SQLAlchemy
- регистрация нового пользователя
- проверка уже существующих пользователей по имени и email
- безопасное хранение паролей через хеширование
- вход и выход из аккаунта
- личный кабинет с заметками, которые сохраняются в базе

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

После запуска откройте `http://127.0.0.1:5000`.

## Структура

- `app.py` — Flask-приложение, маршруты и модели
- `templates/` — HTML-шаблоны
- `static/styles.css` — стили
- `instance/studyhub.db` — SQLite база, создается автоматически

## GitHub

Для публикации в GitHub создайте пустой репозиторий и затем выполните:

```bash
git init
git add .
git commit -m "Initial Flask final project"
git branch -M main
git remote add origin git@github.com:USERNAME/REPOSITORY.git
git push -u origin main
```

## SSH для GitHub

На этой машине `ssh-keygen` удобнее запускать из установленного Git for Windows:

```powershell
& "C:\Program Files\Git\usr\bin\ssh-keygen.exe" -t ed25519 -C "your_email@example.com"
```

Дальше отвечайте так:

- `Enter file in which to save the key` -> просто нажмите Enter
- `Enter passphrase` -> можно ввести пароль на ключ или просто нажать Enter
- `Enter same passphrase again` -> повторите пароль или снова Enter

После этого появятся файлы:

- `%USERPROFILE%\\.ssh\\id_ed25519`
- `%USERPROFILE%\\.ssh\\id_ed25519.pub`

В GitHub откройте `Settings` -> `SSH and GPG keys` -> `New SSH key` и заполните так:

- `Title` -> любое понятное имя, например `Timur Windows PC`
- `Key type` -> `Authentication Key`
- `Key` -> содержимое файла `id_ed25519.pub`

Проверка подключения:

```powershell
& "C:\Program Files\Git\usr\bin\ssh.exe" -T git@github.com
```

Если GitHub спросит `Are you sure you want to continue connecting`, введите `yes`.

## Публикация через SSH

После добавления ключа в GitHub можно публиковать проект так:

```bash
git init
git add .
git commit -m "Initial Flask final project"
git branch -M main
git remote add origin git@github.com:USERNAME/REPOSITORY.git
git push -u origin main
```

Если репозиторий уже создан и remote добавлен, достаточно:

```bash
git add .
git commit -m "Update final Flask project"
git push
```