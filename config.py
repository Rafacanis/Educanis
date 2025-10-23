# app/config.py (adicione esta linha e confirme as demais)
SECRET_KEY = '0123456789' # <-- Escolha uma chave complexa e aleatória

# Configurações do Banco de Dados
SQLALCHEMY_DATABASE_URI = 'sqlite:///app.db'  # Usaremos um arquivo SQLite chamado app.db
SQLALCHEMY_TRACK_MODIFICATIONS = False # Desativa o rastreamento de modificações, o que é recomendado

MAIL_SERVER = 'smtp.googlemail.com'
MAIL_PORT = 587
MAIL_USE_TLS = True
MAIL_USERNAME = 'raficanis@gmail.com' # Use um email Gmail aqui
MAIL_PASSWORD = 'atyrulbzfzmeqwzr' # Gerada no site do Google
ADMINS = ['raficanis@gmail.com'] # E-mail do administrador para relatórios, etc.

