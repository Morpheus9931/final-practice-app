import os
from datetime import datetime
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    notes = db.relationship(
        "StudyNote",
        back_populates="author",
        cascade="all, delete-orphan",
        order_by="desc(StudyNote.created_at)"
    )


class StudyNote(db.Model):
    __tablename__ = "study_notes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    author = db.relationship("User", back_populates="notes")


def create_app():
    app = Flask(__name__)
    os.makedirs(app.instance_path, exist_ok=True)

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    database_path = os.path.join(app.instance_path, "studyhub.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", f"sqlite:///{database_path}")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if app.config["SQLALCHEMY_DATABASE_URI"].startswith("postgres://"):
        app.config["SQLALCHEMY_DATABASE_URI"] = app.config["SQLALCHEMY_DATABASE_URI"].replace(
            "postgres://",
            "postgresql://",
            1
        )

    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.context_processor
    def inject_current_user():
        return {
            "current_user": get_current_user(),
            "app_name": "StudyHub"
        }

    @app.get("/")
    def home():
        highlights = [
            {
                "title": "Flask + шаблоны",
                "text": "Интерфейс собран на Jinja-шаблонах, а страницы рендерятся сервером без frontend-фреймворка."
            },
            {
                "title": "SQLite база данных",
                "text": "Пользователи и учебные заметки сохраняются в SQLite, что закрывает требование по работе с БД."
            },
            {
                "title": "Регистрация и логин",
                "text": "Пароли хешируются, а приложение проверяет существование пользователя по имени и email."
            }
        ]
        stats = {
            "users": User.query.count(),
            "notes": StudyNote.query.count()
        }
        return render_template("home.html", highlights=highlights, stats=stats)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if get_current_user():
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")

            error = validate_registration(username, email, password, confirm_password)
            if error:
                flash(error, "error")
                return render_template("register.html")

            existing_user = User.query.filter(or_(User.username == username, User.email == email)).first()
            if existing_user:
                flash("Пользователь с таким именем или email уже существует.", "error")
                return render_template("register.html")

            user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password)
            )
            db.session.add(user)
            db.session.commit()
            session["user_id"] = user.id
            flash("Регистрация прошла успешно. Добро пожаловать в кабинет.", "success")
            return redirect(url_for("dashboard"))

        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if get_current_user():
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            identifier = request.form.get("identifier", "").strip()
            password = request.form.get("password", "")

            user = User.query.filter(or_(User.username == identifier, User.email == identifier.lower())).first()

            if not user or not check_password_hash(user.password_hash, password):
                flash("Неверный логин/email или пароль.", "error")
                return render_template("login.html")

            session["user_id"] = user.id
            flash("Вход выполнен.", "success")
            return redirect(url_for("dashboard"))

        return render_template("login.html")

    @app.get("/logout")
    def logout():
        session.clear()
        flash("Вы вышли из аккаунта.", "success")
        return redirect(url_for("home"))

    @app.route("/dashboard", methods=["GET", "POST"])
    @login_required
    def dashboard():
        user = get_current_user()

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            content = request.form.get("content", "").strip()

            if len(title) < 3:
                flash("Заголовок заметки должен содержать минимум 3 символа.", "error")
            elif len(content) < 10:
                flash("Текст заметки должен содержать минимум 10 символов.", "error")
            else:
                note = StudyNote(title=title, content=content, author=user)
                db.session.add(note)
                db.session.commit()
                flash("Заметка сохранена в базе данных.", "success")
                return redirect(url_for("dashboard"))

        notes = StudyNote.query.filter_by(user_id=user.id).order_by(StudyNote.created_at.desc()).all()
        return render_template("dashboard.html", notes=notes)

    @app.post("/notes/<int:note_id>/delete")
    @login_required
    def delete_note(note_id):
        user = get_current_user()
        note = StudyNote.query.filter_by(id=note_id, user_id=user.id).first_or_404()
        db.session.delete(note)
        db.session.commit()
        flash("Заметка удалена.", "success")
        return redirect(url_for("dashboard"))

    return app


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return db.session.get(User, user_id)


def login_required(view_function):
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if not get_current_user():
            flash("Сначала войдите в аккаунт.", "error")
            return redirect(url_for("login"))
        return view_function(*args, **kwargs)

    return wrapped_view


def validate_registration(username, email, password, confirm_password):
    if len(username) < 3:
        return "Имя пользователя должно содержать минимум 3 символа."
    if "@" not in email or "." not in email:
        return "Введите корректный email."
    if len(password) < 6:
        return "Пароль должен содержать минимум 6 символов."
    if password != confirm_password:
        return "Пароли не совпадают."
    return None


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)