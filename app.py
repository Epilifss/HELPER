from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'chave-secreta')

# Configuração do banco de dados
database_url = os.environ.get('DATABASE_URL', 'sqlite:///database.db')
# Ajuste para PostgreSQL no Render se necessário
if database_url.startswith('postgres://'):
    database_url = database_url.replace('postgres://', 'postgresql://', 1)
app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)


class Chamado(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    urgencia = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), default="Aberto")
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Rota inicial
@app.route("/")
def home():
    return redirect(url_for("login"))

# Cadastro de usuário
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        admin = request.form.get("admin")

        # Verifica se usuário já existe
        user = User.query.filter_by(username=username).first()
        if user:
            flash("Usuário já existe!")
            return redirect(url_for("register"))

        # Cria novo usuário
        new_user = User(
            username=username,
            password=generate_password_hash(password, method="pbkdf2:sha256"),
            is_admin=bool(int(admin))
        )
        db.session.add(new_user)
        db.session.commit()

        flash("Usuário criado com sucesso! Faça login.")
        return redirect(url_for("login"))

    return render_template("register.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):  # Confere senha criptografada
            if user.is_admin == 1:
                login_user(user)
                return redirect(url_for("dashboardAdmin"))
            else:
                login_user(user)
                return redirect(url_for("dashboard"))
        else:
            flash("Usuário ou senha inválidos")

    return render_template("login.html")

# Dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    chamados = Chamado.query.filter_by(user_id=current_user.id).all()
    return render_template("dashboard.html", chamados=chamados)

# Dashboard Admin
@app.route("/dashboardadmin")
@login_required
def dashboardAdmin():
    chamados_abertos = Chamado.query.filter_by(status="Aberto").all()
    chamados_em_atendimento = Chamado.query.filter_by(status="Em atendimento").all()
    chamados_concluidos = Chamado.query.filter_by(status="Concluído").all()
    users = User.query.all()
    return render_template("dashboard_admin.html", chamados_abertos=chamados_abertos, chamados_em_atendimento=chamados_em_atendimento, chamados_concluidos=chamados_concluidos, users=users)

# Novo Chamado
@app.route("/novo_chamado", methods=["POST"])
@login_required
def novo_chamado():
    titulo = request.form.get("titulo")
    descricao = request.form.get("descricao")
    urgencia = request.form.get("urgencia")

    if not titulo or not descricao:
        flash("Preencha todos os campos!")
        return redirect(url_for("dashboard"))

    chamado = Chamado(
        titulo=titulo,
        descricao=descricao,
        urgencia=urgencia,
        user_id=current_user.id
    )
    db.session.add(chamado)
    db.session.commit()

    flash("Chamado criado com sucesso!")
    return redirect(url_for("dashboard"))

# Iniciar atendimento (Admin)
@app.route("/iniciar_atendimento/<int:chamado_id>")
@login_required
def iniciar_atendimento(chamado_id):
    chamado = Chamado.query.get_or_404(chamado_id)
    chamado.status = "Em atendimento"
    db.session.commit()
    flash("Atendimento iniciado!")
    return redirect(url_for("dashboardAdmin"))

# Finalizar atendimento (Admin)
@app.route("/finalizar_atendimento/<int:chamado_id>")
@login_required
def finalizar_atendimento(chamado_id):
    chamado = Chamado.query.get_or_404(chamado_id)
    chamado.status = "Concluído"
    db.session.commit()
    flash("Atendimento finalizado!")
    return redirect(url_for("dashboardAdmin"))

# Logout
@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
