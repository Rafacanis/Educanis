from app import db, login_manager
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from datetime import datetime, date

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Tabela de associação para Professor e Matéria
professor_materias = db.Table('professor_materias',
    db.Column('professor_id', db.Integer, db.ForeignKey('professor.id'), primary_key=True),
    db.Column('materia_id', db.Integer, db.ForeignKey('materia.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    # Modelo apenas para o login do Administrador
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Professor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    
    materias = db.relationship('Materia', secondary=professor_materias, backref='professores')
    disponibilidades = db.relationship('Disponibilidade', backref='professor', lazy='dynamic', cascade="all, delete-orphan")
    # Relacionamento reverso para AulaAlocada (não precisamos definir 'cascade' aqui)
    aulas = db.relationship('AulaAlocada', backref='professor', lazy='dynamic')


class Materia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)
    # Demanda de aulas por semana (conforme regras de negócio)
    demanda_semanal = db.Column(db.Integer, default=1, nullable=False)

class Disponibilidade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dia_semana = db.Column(db.String(20), nullable=False)
    horario = db.Column(db.String(10), nullable=False)
    professor_id = db.Column(db.Integer, db.ForeignKey('professor.id'), nullable=False)

class Grade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mes_referencia = db.Column(db.String(50), nullable=False) # Ex: 'Outubro/2025'
    status = db.Column(db.String(20), nullable=False, default='Rascunho') # 'Rascunho', 'Publicada'
    data_publicacao = db.Column(db.DateTime, nullable=True) # Data da publicação
    aulas = db.relationship('AulaAlocada', backref='grade', lazy='dynamic', cascade="all, delete-orphan")

class AulaAlocada(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dia_semana = db.Column(db.String(20), nullable=False)
    horario = db.Column(db.String(10), nullable=False)
    
    grade_id = db.Column(db.Integer, db.ForeignKey('grade.id'), nullable=False)
    # Chaves estrangeiras são NOT NULL por padrão, o que causa o IntegrityError
    professor_id = db.Column(db.Integer, db.ForeignKey('professor.id'), nullable=False)
    materia_id = db.Column(db.Integer, db.ForeignKey('materia.id'), nullable=False)

    # Definimos os relacionamentos aqui para fácil acesso
    materia = db.relationship('Materia')