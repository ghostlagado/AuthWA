import smtplib # Envio de email
import email.message # Montagem do email
from time import strftime as st # Hora do erro
from .config import SMTP_HOST, SMTP_PORT, SMTP_EMAIL, SMTP_PASSWORD, SMTP_TO
from .log import logger

def conectar_email(em=None, pwd=None):
    usuario = em or SMTP_EMAIL # SMTP_EMAIL no ambiente
    senha = pwd or SMTP_PASSWORD # SMTP_PASSWORD no ambiente
    if not usuario or not senha: raise RuntimeError("Defina SMTP_EMAIL e SMTP_PASSWORD no ambiente")
    sm = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
    sm.starttls()
    try:
        sm.login(usuario, senha)
    except Exception as e:
        logger.error(e)
        print(f"Erro de Login - Email: {e}")
        sm.quit()
        raise
    return sm, usuario

def enviar_erro(erro, data):
    if not SMTP_TO: raise RuntimeError("Defina SMTP_TO no ambiente")
    corpo_email = f"""
    <body style="background-color: black; color: white; font-family: Arial, Helvetica, sans-serif">
        <div style="display: flex; justify-content: center; justify-items: center;align-items: center;">
            <div>
                <img src='https://portalprod.gpsvista.com.br/assets/media/logos/Gpslogo.svg' style="width: 200px;"/>
            </div>
        </div>
        <div style="margin-left: 30px;">
            <h1>Log de Erros</h1>
            <p>O <b> Parcial(AuthWA) </b> obteve um erro na data {data}</p>
            <p>{erro}</p>
        </div>
        <div style="margin-top: 300px; margin-left: 50px; margin-bottom: 50px; display: flex;">
            <img src="https://avatars.githubusercontent.com/u/64221923?v=4" alt="foto" style="border-radius: 50%; width: 200px;"/>
            <div style="font-family: 'Courier New', Courier, monospace; margin-left: 30px; margin-top: 30px;">
                <p style="margin-bottom: -10;">Att</p>
                <p style="margin-bottom: -10;">Guilherme Breve</p>
                <p style="margin-bottom: -10;">Analista de Projetos</p>
                <p style="color: gray; margin-bottom: -10;"><i>+55 439966617904</i></p>
            </div>
        </div>
    </body>
    """
    sm, email_from = conectar_email()
    try:
        msg = email.message.Message()
        msg["Subject"] = "Erro no AuthWA" # Assunto
        msg["From"] = email_from # Remetente
        msg["To"] = SMTP_TO # Destinatario
        msg.add_header("Content-Type", "text/html")
        msg.set_payload(corpo_email)
        sm.sendmail(msg["From"], [msg["To"]], msg.as_string().encode("utf-8"))
        print("Erro enviado por email, ja iremos tratar o problema ☺")
    finally:
        sm.quit() # Encerra a sessao SMTP

def enviar_email(erro):
    data = st("%x - %X")
    try:
        enviar_erro(str(erro), data)
        logger.error(erro)
    except Exception as e:
        logger.error(erro)
        print(f"Erro ao enviar email: {e}")
