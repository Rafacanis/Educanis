from flask import render_template, flash, redirect, url_for, request, jsonify
from app import app, db, mail
from app.models import User, Professor, Materia, Disponibilidade, Grade, AulaAlocada
from flask_login import current_user, login_user, logout_user, login_required
import calendar
from datetime import date, datetime 
from app.logic import gerar_grade_automatica
from flask_mail import Message
from threading import Thread
from sqlalchemy import case, and_

# Definições fixas de dias e horários para consistência
DIAS_SEMANA = ['Segunda-feira', 'Terça-feira', 'Quarta-feira', 'Quinta-feira', 'Sexta-feira']
HORARIOS_AULA = ['19:00', '20:00', '21:00', '22:00']

# --- Função auxiliar para envio de e-mail assíncrono ---
def send_async_email(app, msg):
    with app.app_context():
        mail.send(msg)

def send_email(subject, sender, recipients, text_body, html_body):
    msg = Message(subject, sender=sender, recipients=recipients)
    msg.body = text_body
    msg.html = html_body
    Thread(target=send_async_email, args=(app, msg)).start()

# --- Rotas de Autenticação ---
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form.get('email')).first()
        if user is None or not user.check_password(request.form.get('password')):
            flash('E-mail ou senha inválidos', 'danger')
            return redirect(url_for('login'))
        login_user(user)
        return redirect(url_for('dashboard'))

    return render_template('login.html', title='Login', body_class='login-layout')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- Rota do Dashboard ---
@app.route('/dashboard')
@login_required
def dashboard():
    total_professores = Professor.query.count()
    total_materias = Materia.query.count()
    total_grades = Grade.query.count()

    return render_template('dashboard.html', 
                           title='Dashboard', 
                           active_page='dashboard',
                           total_professores=total_professores,
                           total_materias=total_materias,
                           total_grades=total_grades)

# --- ROTAS DE GERENCIAMENTO DE PROFESSORES ---
@app.route('/professores')
@login_required
def gerenciar_professores():
    professores = Professor.query.order_by(Professor.nome).all()
    return render_template('gerenciar_professores.html', 
                           title='Gerenciar Professores', 
                           professores=professores,
                           active_page='professores')

@app.route('/professores/adicionar', methods=['POST'])
@login_required
def adicionar_professor():
    nome = request.form.get('nome')
    email = request.form.get('email')
    
    if not nome or not email:
        flash('Nome e e-mail do professor são obrigatórios.', 'danger')
        return redirect(url_for('gerenciar_professores'))

    if Professor.query.filter_by(email=email).first():
        flash('Já existe um professor com este e-mail.', 'warning')
        return redirect(url_for('gerenciar_professores'))

    novo_professor = Professor(nome=nome, email=email)
    db.session.add(novo_professor)
    db.session.commit()
    flash(f'Professor "{nome}" adicionado. Agora defina suas matérias e disponibilidades.', 'success')
    return redirect(url_for('editar_professor', professor_id=novo_professor.id))

@app.route('/professores/editar/<int:professor_id>', methods=['GET', 'POST'])
@login_required
def editar_professor(professor_id):
    professor = Professor.query.get_or_404(professor_id)
    
    if request.method == 'POST':
        professor.nome = request.form.get('nome')
        professor.email = request.form.get('email')

        materia_ids = request.form.getlist('materias')
        professor.materias = []
        for materia_id in materia_ids:
            materia = Materia.query.get(materia_id)
            if materia:
                professor.materias.append(materia)
        
        disponibilidades_form = request.form.getlist('disponibilidades')
        Disponibilidade.query.filter_by(professor_id=professor.id).delete()
        for disp_str in disponibilidades_form:
            dia, horario = disp_str.split('_')
            nova_disponibilidade = Disponibilidade(professor_id=professor.id, dia_semana=dia, horario=horario)
            db.session.add(nova_disponibilidade)

        db.session.commit()
        flash(f'Professor "{professor.nome}" atualizado com sucesso!', 'success')
        return redirect(url_for('editar_professor', professor_id=professor.id))

    todas_as_materias = Materia.query.order_by(Materia.nome).all()
    materias_do_professor_ids = {materia.id for materia in professor.materias}
    disponibilidades_atuais = {f"{d.dia_semana}_{d.horario}" for d in professor.disponibilidades}
    
    return render_template('editar_professor.html', 
                           title=f'Editar Professor: {professor.nome}',
                           professor=professor,
                           todas_as_materias=todas_as_materias,
                           materias_do_professor_ids=materias_do_professor_ids,
                           dias_semana=DIAS_SEMANA,
                           horarios=HORARIOS_AULA,
                           disponibilidades_atuais=disponibilidades_atuais,
                           active_page='professores')

@app.route('/professores/remover/<int:professor_id>', methods=['POST'])
@login_required
def remover_professor(professor_id):
    professor = Professor.query.get_or_404(professor_id)

    aulas_alocadas_count = professor.aulas.count()
    if aulas_alocadas_count > 0:
        flash(f'Não é possível remover o professor "{professor.nome}" pois ele está alocado em {aulas_alocadas_count} aula(s) em grades existentes. Remova-o das grades primeiro.', 'danger')
        return redirect(url_for('gerenciar_professores'))
    
    db.session.delete(professor)
    db.session.commit()
    flash(f'Professor "{professor.nome}" removido com sucesso!', 'success')
    return redirect(url_for('gerenciar_professores'))


# --- ROTAS DE MATÉRIAS (APENAS VISUALIZAÇÃO) ---
@app.route('/materias')
@login_required
def gerenciar_materias():
    materias = Materia.query.order_by(Materia.demanda_semanal.desc(), Materia.nome).all()
    return render_template('gerenciar_materias.html', 
                           title='Matérias Fixas', 
                           materias=materias,
                           active_page='materias')

@app.route('/materias/atualizar_demanda/<int:materia_id>', methods=['POST'])
@login_required
def atualizar_demanda_materia(materia_id):
    materia = Materia.query.get_or_404(materia_id)
    try:
        nova_demanda = int(request.form.get('demanda_semanal'))
        if nova_demanda < 0:
            flash('A demanda semanal não pode ser negativa.', 'danger')
        else:
            materia.demanda_semanal = nova_demanda
            db.session.commit()
            flash(f'Demanda de "{materia.nome}" atualizada para {nova_demanda} aulas/semana.', 'success')
    except (ValueError, TypeError):
        flash('Valor inválido para a demanda.', 'danger')
    
    return redirect(url_for('gerenciar_materias'))

# --- ROTAS DE GERENCIAMENTO DE GRADES ---
@app.route('/grades')
@login_required
def gerenciar_grades():
    grades = Grade.query.order_by(Grade.id.desc()).all()
    mes_atual = date.today().month
    ano_atual = date.today().year
    meses = [(i, calendar.month_name[i]) for i in range(1, 13)]
    anos = list(range(ano_atual, ano_atual + 3))
    return render_template('gerenciar_grades.html', 
                           title='Gerenciar Grades', 
                           grades=grades,
                           meses=meses,
                           anos=anos,
                           mes_atual=mes_atual,
                           ano_atual=ano_atual,
                           active_page='grades')

@app.route('/grades/criar', methods=['POST'])
@login_required
def criar_grade():
    mes_num = request.form.get('mes')
    ano_num = request.form.get('ano')
    mes_nome = calendar.month_name[int(mes_num)]
    mes_ref = f"{mes_nome}/{ano_num}"
    
    if Grade.query.filter_by(mes_referencia=mes_ref).first():
        flash(f'Uma grade para {mes_ref} já existe.', 'warning')
        return redirect(url_for('gerenciar_grades'))
    
    nova_grade = Grade(mes_referencia=mes_ref, status='Rascunho')
    db.session.add(nova_grade)
    db.session.commit()
    flash(f'Grade para {mes_ref} criada com sucesso.', 'success')
    return redirect(url_for('visualizar_grade', grade_id=nova_grade.id))

@app.route('/grade/<int:grade_id>')
@login_required
def visualizar_grade(grade_id):
    grade = Grade.query.get_or_404(grade_id)
    
    order_case = case(
        {day: index for index, day in enumerate(DIAS_SEMANA)},
        value=AulaAlocada.dia_semana
    )
    aulas = grade.aulas.order_by(order_case, AulaAlocada.horario).all()
    
    grade_data = {dia: {h: None for h in HORARIOS_AULA} for dia in DIAS_SEMANA}
    for aula in aulas:
        if aula.dia_semana in grade_data and aula.horario in grade_data[aula.dia_semana]:
            grade_data[aula.dia_semana][aula.horario] = aula
        
    return render_template('visualizar_grade.html',
                           title=f"Grade: {grade.mes_referencia}",
                           grade=grade,
                           grade_data=grade_data,
                           dias_semana=DIAS_SEMANA,
                           horarios_aula=HORARIOS_AULA,
                           active_page='grades')

@app.route('/grade/<int:grade_id>/gerar', methods=['POST'])
@login_required
def gerar_grade_automatica_route(grade_id):
    grade = Grade.query.get_or_404(grade_id)
    if grade.status == 'Publicada':
        flash('A grade já foi publicada. Para gerar novamente, reverta para rascunho.', 'warning')
        return redirect(url_for('visualizar_grade', grade_id=grade_id))

    sucesso, mensagem = gerar_grade_automatica(grade_id)
    if sucesso:
        flash(mensagem, 'success')
    else:
        flash(mensagem, 'danger')
    return redirect(url_for('visualizar_grade', grade_id=grade_id))

@app.route('/grade/<int:grade_id>/publicar', methods=['POST'])
@login_required
def publicar_grade(grade_id):
    grade = Grade.query.get_or_404(grade_id)

    if grade.status == 'Publicada':
        flash('Esta grade já está publicada.', 'info')
        return redirect(url_for('visualizar_grade', grade_id=grade.id))
    
    grade.status = 'Publicada'
    grade.data_publicacao = datetime.now()
    db.session.commit()
    
    flash(f'Grade "{grade.mes_referencia}" publicada com sucesso!', 'success')

    professores_com_aulas_na_grade = db.session.query(Professor).join(AulaAlocada).filter(AulaAlocada.grade_id == grade.id).distinct().all()

    if not professores_com_aulas_na_grade:
        flash('Nenhuma aula alocada nesta grade para enviar e-mails. A grade foi publicada sem e-mails.', 'warning')
        return redirect(url_for('visualizar_grade', grade_id=grade.id))

    for professor in professores_com_aulas_na_grade:
        order_case_email = case(
            {day: index for index, day in enumerate(DIAS_SEMANA)},
            value=AulaAlocada.dia_semana
        )
        aulas_do_professor = AulaAlocada.query.filter_by(grade_id=grade.id, professor_id=professor.id).order_by(order_case_email, AulaAlocada.horario).all()
        
        grade_por_dia = {dia: [] for dia in DIAS_SEMANA}
        for aula in aulas_do_professor:
            if aula.dia_semana in grade_por_dia:
                grade_por_dia[aula.dia_semana].append({
                    'horario': aula.horario,
                    'materia': aula.materia.nome
                })

        html_body = render_template(
            'email/grade_publicada.html',
            professor_nome=professor.nome,
            grade_mes_referencia=grade.mes_referencia,
            grade_por_dia=grade_por_dia,
            dias_semana=DIAS_SEMANA,
            horarios_aula=HORARIOS_AULA
        )
        
        send_email(
            subject=f'[EduCanis] Sua Grade de Aulas para {grade.mes_referencia}',
            sender=app.config['MAIL_USERNAME'],
            recipients=[professor.email],
            text_body=f'Prezado(a) {professor.nome},\n\nSua grade de aulas para {grade.mes_referencia} foi publicada.',
            html_body=html_body
        )
        flash(f'E-mail enviado para {professor.nome} ({professor.email}).', 'info')
    
    return redirect(url_for('visualizar_grade', grade_id=grade.id))

@app.route('/grade/<int:grade_id>/reverter_rascunho', methods=['POST'])
@login_required
def reverter_rascunho(grade_id):
    grade = Grade.query.get_or_404(grade_id)
    if grade.status == 'Rascunho':
        flash('A grade já está em modo Rascunho.', 'info')
    else:
        grade.status = 'Rascunho'
        grade.data_publicacao = None
        db.session.commit()
        flash('Grade revertida para Rascunho. As edições estão habilitadas.', 'success')
    return redirect(url_for('visualizar_grade', grade_id=grade_id))

# --- ROTAS DE EDIÇÃO MANUAL (AJAX) FORAM REMOVIDAS ---
# A ROTA /editar_manual FOI REMOVIDA
# AS ROTAS /api/ FOI REMOVIDA