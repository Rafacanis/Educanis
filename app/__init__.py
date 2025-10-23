from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_mail import Mail # Importação para Flask-Mail

app = Flask(__name__)
app.config['SECRET_KEY'] = '0123456789' # Certifique-se de que é uma chave forte
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configurações do Flask-Mail (usando Mailtrap como exemplo, ajuste para seu provedor)
app.config['MAIL_SERVER'] = 'smtp.googlemail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'raficanis@gmail.com'
app.config['MAIL_PASSWORD'] = 'atyrulbzfzmeqwzr'
app.config['MAIL_DEFAULT_SENDER'] = 'no-reply@educanis.com' 

db = SQLAlchemy(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = 'login' # Nome da função da rota de login
mail = Mail(app) # Inicializa o Flask-Mail

# Importações de rotas e modelos DEPOIS da inicialização de 'app', 'db', 'login_manager' e 'mail'
from app import routes, models