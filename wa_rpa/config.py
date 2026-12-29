from os import environ, getenv # Ambiente do processo
from pathlib import Path # Caminho do arquivo .env

def carregar_env(caminho=None):
    arquivo = Path(caminho) if caminho else Path(__file__).resolve().parent.parent / ".env" # .env na raiz do projeto
    if not arquivo.is_file(): return
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha: continue
        chave, valor = linha.split("=", 1)
        chave, valor = chave.strip(), valor.strip().strip('"').strip("'")
        if chave and chave not in environ: environ[chave] = valor # variavel ja definida no sistema prevalece

def cfg(nome, padrao=None):
    valor = getenv(nome)
    if valor is None or not str(valor).strip(): return padrao
    return str(valor).strip()

carregar_env()

DBs = ["MSSQL", "SQLITE", "MySQL", "PSSQL"] # Bancos aceitos pelo sql_connection
MSSQL = ["ODBC Driver 18 for SQL Server"] # Driver padrao do SQL Server

# Banco (env)
DB_SERVER = cfg("DB_SERVER")
DB_NAME = cfg("DB_NAME")
DB_UID = cfg("DB_UID")
DB_PWD = cfg("DB_PWD")
DB_DRIVER = cfg("DB_DRIVER", MSSQL[0])
DB_TRUST_CERT = cfg("DB_TRUST_CERT", "no") # "yes" so em ambientes confiaveis

SMTP_HOST = cfg("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(cfg("SMTP_PORT", "587"))
SMTP_EMAIL = cfg("SMTP_EMAIL") # Remetente
SMTP_PASSWORD = cfg("SMTP_PASSWORD") or cfg("SMTP_PWD") # Senha de app, nunca no codigo
SMTP_TO = cfg("SMTP_TO") # Destinatario dos erros
LOG_DIR = cfg("LOG_DIR", "logs")
DIST_DIR = cfg("DIST_DIR", "dist")
