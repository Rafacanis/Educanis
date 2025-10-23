# EduCanis - Sistema de Geração Automática de Grade Horária

![EduCanis Dashboard](https://i.imgur.com/your-dashboard-screenshot.png) EduCanis é uma aplicação web desenvolvida em Flask para auxiliar na administração de cursinhos populares, com foco na geração e otimização automática de grades horárias com base na disponibilidade de professores voluntários.

Este projeto foi desenvolvido como parte da Atividade Extensionista II: Tecnologia Aplicada à Inclusão Digital, do curso de Tecnólogo em Ciência de Dados da UNINTER.

## Funcionalidades Principais

* **Painel de Administrador Seguro:** Acesso ao sistema protegido por login e senha, garantindo que apenas usuários autorizados possam gerenciar as grades e professores.
* **Gestão de Professores:**
    * Cadastro de novos professores com nome e e-mail.
    * Edição de dados de professores existentes.
    * Associação de matérias que cada professor pode lecionar.
    * Definição de disponibilidade horária por dia da semana através de uma grade interativa de checkboxes.
    * Remoção de professores, com validação para impedir a exclusão se o professor estiver alocado em grades existentes.
    ![Gestão de Professores](https://i.imgur.com/your-professors-list-screenshot.png) ![Edição de Professor e Disponibilidade](https://i.imgur.com/your-edit-professor-screenshot.png) * **Gestão de Matérias (Fixas):**
    * Visualização das matérias oferecidas pelo cursinho.
    * Definição da demanda semanal de aulas para cada matéria (quantas aulas são necessárias por semana).
    ![Gestão de Matérias](https://i.imgur.com/your-subjects-list-screenshot.png) * **Criação e Gestão de Grades:**
    * Criação de grades de horário por mês/ano de referência (ex: "Outubro/2025").
    * Visualização do status da grade (Rascunho ou Publicada).
    * Histórico das grades criadas.
    ![Lista de Grades](https://i.imgur.com/your-grades-list-screenshot.png) * **Algoritmo de Geração Automática:**
    * Um clique no botão "Gerar Grade Automática" aciona um algoritmo de alocação inteligente que preenche a grade.
    * O algoritmo respeita as seguintes restrições:
        * A demanda total de aulas por matéria.
        * A disponibilidade de dias e horários de cada professor.
        * As matérias que cada professor está apto a lecionar.
        * Priorização de professores com mais matérias ou menos disponibilidade para otimizar o preenchimento.
        * Balanceamento de carga para distribuir as aulas de forma justa entre os professores.
    ![Grade Gerada Automaticamente](https://i.imgur.com/your-generated-grade-screenshot.png) * **Publicação e Notificação:**
    * O administrador pode "Publicar" a grade, finalizando-a e tornando-a oficial.
    * Ao publicar, o sistema envia automaticamente um e-mail personalizado para cada professor alocado na grade, contendo um resumo de suas aulas e horários para o mês.
    ![E-mail de Notificação](https://i.imgur.com/your-email-screenshot.png) * **Reversão de Status:** Permite ao administrador reverter uma grade de "Publicada" para "Rascunho", habilitando edições caso seja necessário fazer ajustes.

## Tecnologias Utilizadas

* **Backend:** Python 3.10+, Flask
* **Banco de Dados:** SQLAlchemy (com SQLite para desenvolvimento e PostgreSQL/MySQL para produção)
* **Migrações:** Flask-Migrate (Alembic)
* **Autenticação:** Flask-Login
* **Envio de E-mail:** Flask-Mail
* **Frontend:** HTML5, CSS3, JavaScript
* **Templates:** Jinja2
* **ORM:** SQLAlchemy

## Estrutura do Projeto

educanis_final/ 
├── app/ 
│ ├── templates/ 
│ │ ├── _admin_base.html 
│ │ ├── dashboard.html 
│ │ ├── editar_professor.html 
│ │ ├── gerenciar_grades.html 
│ │ ├── gerenciar_materias.html 
│ │ ├── gerenciar_professores.html 
│ │ ├── login.html 
│ │ ├── visualizar_grade.html 
│ │ └── email/ 
│ │ └── grade_publicada.html 
│ ├── static/ 
│ │ ├── css/ 
│ │ │ └── style.css 
│ │ └── js/ 
│ │ └── script.js 
│ ├── init.py # Inicialização da aplicação Flask 
│ ├── config.py # Configurações da aplicação (email, database) 
│ ├── models.py # Definição dos modelos do banco de dados (SQLAlchemy) 
│ ├── routes.py # Definição das rotas e lógica de requisições 
│ └── logic.py # Lógica do algoritmo de geração automática de grades 
├── migrations/ # Pasta de migrações do banco de dados (gerada pelo Flask-Migrate) 
├── venv/ # Ambiente virtual (não incluído no controle de versão) 
├── run.py # Ponto de entrada para rodar a aplicação 
├── config.py # Configurações globais (incluindo Flask-Mail) 
└── README.md # Este arquivo de documentação

## Instruções de Instalação e Execução

Siga os passos abaixo para configurar e executar o projeto localmente.

### 1. Pré-requisitos

* **Python 3.10 ou superior**
* `pip` (gerenciador de pacotes do Python)

### 2. Clonar o Repositório

```bash
git clone [URL_DO_SEU_REPOSITORIO_GIT] # Se você estiver usando Git
cd educanis_final

Se você baixou como ZIP, descompacte a pasta e navegue até educanis_final no seu terminal.

3. Configurar o Ambiente Virtual
É altamente recomendado usar um ambiente virtual (venv) para isolar as dependências do projeto.

# Criar o ambiente virtual
python -m venv venv

# Ativar o ambiente
# No Windows (CMD):
venv\Scripts\activate
# No macOS/Linux (bash ou zsh):
source venv/bin/activate

4. Instalar as Dependências
Com o ambiente virtual ativado, instale todas as bibliotecas Python necessárias usando pip:
pip install Flask Flask-SQLAlchemy Flask-Migrate Flask-Login Flask-Mail Werkzeug
Nota: Werkzeug é uma dependência do Flask, mas às vezes é útil instalar explicitamente.

5. Configurar o E-mail
O sistema utiliza Flask-Mail para enviar notificações aos professores. Você precisará configurar suas credenciais de servidor SMTP.

Abra o arquivo config.py (na raiz do projeto ou dentro de app/ se você o moveu para lá) e edite as variáveis MAIL_ com suas próprias credenciais:

# Exemplo de configuração no config.py
# MAIL_SERVER = 'smtp.gmail.com'
# MAIL_PORT = 587
# MAIL_USE_TLS = True
# MAIL_USERNAME = 'seu-email@gmail.com' # Use um email real
# MAIL_PASSWORD = 'sua-senha-de-aplicativo-do-gmail' # Para Gmail, use uma senha de aplicativo
# MAIL_DEFAULT_SENDER = 'seu-email@gmail.com' # Opcional, mas recomendado

Importante: Se você estiver usando Gmail, precisará gerar uma "Senha de Aplicativo" nas configurações de segurança da sua conta Google, pois a senha normal não funcionará. Pesquise por "gerar senha de aplicativo Gmail" para mais detalhes.

6. Configurar o Banco de Dados
Após instalar as dependências, execute as migrações do Flask-Migrate para criar o banco de dados (app.db por padrão, que usa SQLite) e as tabelas necessárias:

flask db init
flask db migrate -m "Versão inicial"
flask db upgrade

Se você receber erros de "No application found", certifique-se de que está na pasta raiz do projeto e que a variável de ambiente FLASK_APP=run.py está configurada ou o run.py está importando corretamente seu app.

7. Criar o Usuário Administrador e Pré-Popular Matérias
É fundamental ter um usuário administrador para acessar o painel e matérias predefinidas para começar a usar o sistema.

Execute o shell interativo do Flask e cole o script de inicialização.

flask shell

Dentro do shell, cole o seguinte código. Lembre-se de trocar sua_senha_forte_aqui por uma senha segura:

from app import db
from app.models import User, Materia

# 1. Criar o usuário admin
admin_email = 'admin@educanis.com'
admin_password = 'sua_senha_forte_aqui' # !!! TROQUE ISSO PELA SUA SENHA REAL !!!

if not User.query.filter_by(email=admin_email).first():
    admin_user = User(email=admin_email)
    admin_user.set_password(admin_password)
    db.session.add(admin_user)
    print(f"Usuário admin '{admin_email}' criado.")
else:
    print(f"Usuário admin '{admin_email}' já existe.")

# 2. Pré-popular as matérias
materias_com_demanda = {
    'Língua Portuguesa': 3, 'Literatura': 1, 'Redação': 1, 'Matemática': 4,
    'História': 2, 'Geografia': 2, 'Biologia': 2, 'Física': 2, 'Química': 2,
    'Atualidades': 1
}
print("\nVerificando e adicionando matérias...")
for nome, demanda in materias_com_demanda.items():
    if not Materia.query.filter_by(nome=nome).first():
        nova_materia = Materia(nome=nome, demanda_semanal=demanda)
        db.session.add(nova_materia)
        print(f"Adicionando matéria: {nome} (Demanda: {demanda})")
    else:
        print(f"Matéria '{nome}' já existe. Demanda atual: {Materia.query.filter_by(nome=nome).first().demanda_semanal}")

db.session.commit()
print("\nProcesso de inicialização do banco de dados concluído.")
exit() # Digite 'exit()' ou Ctrl+D para sair do shell

8. Executar a Aplicação
Com o ambiente virtual ativado, o banco de dados configurado e o usuário admin criado, você pode iniciar o servidor Flask:

python run.py

O servidor estará rodando em http://127.0.0.1:5000/.

9. Acesso ao Sistema
URL: Abra seu navegador e acesse http://127.0.0.1:5000/

Admin E-mail: admin@educanis.com

Admin Senha: (A senha que você definiu na Etapa 7)

Licença
Este projeto é de código aberto e está licenciado sob a MIT License. ## Contato

Para dúvidas ou sugestões, entre em contato:

Desenvolvedor: Rafael Barreira de Oliveira

E-mail: raficanis@gmail.com