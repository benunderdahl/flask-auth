from flask import Flask, render_template, request, url_for, redirect, flash, send_from_directory
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'TOP-SECRET'

class Base(DeclarativeBase):
    pass

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

class User(db.Model, UserMixin):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(1000))

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return render_template("index.html")

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route('/register', methods=["GET", "POST"])
def register():
    if request.method == "POST":
        new_user = User()
        new_user.name = request.form.get("name")
        new_user.email = request.form.get("email")
        new_user.password = generate_password_hash(request.form.get("password"), "pbkdf2:sha256", 8)
        try:
            db.session.add(new_user)
            db.session.commit()
            return render_template("secrets.html", user=new_user)
        except SQLAlchemyError as e:
            print(e)
            db.session.rollback()
            return redirect("/register")
    return render_template("register.html")

@app.route('/login', methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect("/secrets")
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = db.session.query(User).filter_by(email=email).first()
        try:
            if check_password_hash(user.password, password):
                flash("You have successfully logged in!", "success")
                login_user(user)
                return redirect("/secrets")
        except:
            flash("Invalid email or password. Please try again.", "danger")
            return redirect("/login")
    return render_template("login.html")

@app.route('/secrets')
@login_required
def secrets():
    flash("", "success")
    return render_template("secrets.html", user=current_user)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect("/")


@app.route('/download')
def download():
    return send_from_directory("./static/files","cheat_sheet.pdf", as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
