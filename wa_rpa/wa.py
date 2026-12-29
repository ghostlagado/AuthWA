import pyautogui as pg # Automacao da tela
from time import sleep as sl, strftime as st # Esperas e horario
from pyperclip import copy # Texto na area de transferencia
from ctpaperclip import PyClipboardPlus # Imagem na area de transferencia
from pandas import read_sql_query # Consulta vira tabela
from dataframe_image import export # Tabela vira png
from os import system, makedirs # Terminal e pastas
from sqlalchemy import create_engine # Conexao SQL
from urllib.parse import quote_plus # Escapa usuario e senha na URL
from PIL import Image # Montagem da imagem com logo
from .config import DBs, MSSQL, DIST_DIR, DB_SERVER, DB_NAME, DB_UID, DB_PWD, DB_DRIVER, DB_TRUST_CERT

pg.PAUSE = 1 # Pausa entre acoes do pyautogui
pg.FAILSAFE = False

def cola(txt: str):
    copy(txt)
    pg.hotkey("ctrl", "v") # Cola o texto copiado

def dsp(x):
    print(st(f"Horario de inicio {x} - %x - %X"))
    sl(1)
    system("cls") # Limpa o terminal

def _focar_whatsapp():
    pg.hotkey("alt", "tab") # Alterna para a janela do WhatsApp

def _colar_imagem(pc, img, mensagem, espera):
    pc.write_image_to_clipboard(img)
    pg.hotkey("ctrl", "v")
    sl(espera)
    cola(mensagem)
    sl(1)
    pg.press("enter")

def _enviar_texto(mensagem):
    cola(mensagem)
    pg.press("enter")

def _limpar_busca():
    pg.hotkey("ctrl", "f")
    pg.hotkey("ctrl", "a")
    pg.press("backspace") # Apaga o termo pesquisado

class WA:
    def __init__(self):
        self.pc = PyClipboardPlus()
        self.engine = None
        try: makedirs(DIST_DIR, exist_ok=True) # Pasta das imagens geradas
        except OSError: ...

    def sql_connection(self, uid=None, pwd=None, server=None, database=None, bd=DBs[0], driver=None, trust_cert=None):
        """Conecta ao banco. Sem credenciais usa DB_* do ambiente (.env)."""
        uid = uid or DB_UID
        pwd = pwd or DB_PWD
        server = server or DB_SERVER
        database = database or DB_NAME
        driver = driver or DB_DRIVER
        trust_cert = (trust_cert or DB_TRUST_CERT or "no")
        if bd == "MSSQL":
            if not all([uid, pwd, server, database]):
                raise RuntimeError("Defina DB_UID, DB_PWD, DB_SERVER e DB_NAME no ambiente para MSSQL")
        if uid: uid = quote_plus(uid)
        if pwd: pwd = quote_plus(pwd)
        if server: server = quote_plus(server)
        if database: database = quote_plus(database)
        if bd == "MSSQL": url = f"mssql://{uid}:{pwd}@{server}/{database}?driver={quote_plus(driver)}&TrustServerCertificate={quote_plus(trust_cert)}"
        if bd == "PSSQL": url = f"postgresql+psycopg2://{uid}:{pwd}@{server}/{database}"
        if bd == "MySQL": url = f"mysql://{uid}:{pwd}@{server}/{database}"
        if bd == "SQLITE": url = f"sqlite:///{database}"
        self.engine = create_engine(url) # Engine reutilizada nas imagens SQL
        return self.engine

    def enviar_msg_nc(self, num, mensagem, img=None):
        _focar_whatsapp()
        sl(3)
        pg.hotkey("ctrl", "n") # Novo chat pelo numero
        sl(2)
        cola(num)
        sl(2)
        pg.press("tab")
        sl(1)
        pg.press("tab")
        sl(1)
        pg.press("enter")
        sl(7)
        if img: # Envia imagem e legenda
            _colar_imagem(self.pc, img, mensagem, 5)
            pg.press("esc")
        else: # So texto
            _enviar_texto(mensagem)
            pg.press("esc")
        _focar_whatsapp()

    def enviar_msg(self, nome, mensagem, img=None):
        _focar_whatsapp()
        sl(3)
        pg.hotkey("ctrl", "f") # Busca o contato
        sl(2)
        cola(nome)
        sl(2)
        pg.hotkey("ctrl", "1") # Abre o primeiro resultado
        sl(7)
        if img: # Envia imagem e legenda
            _colar_imagem(self.pc, img, mensagem, 6)
            pg.press("esc")
        else: # So texto
            _enviar_texto(mensagem)
            pg.press("esc")
        _limpar_busca()
        _focar_whatsapp()

    def continuos_msg(self, nome, listMsg, img=None):
        _focar_whatsapp()
        sl(3)
        pg.hotkey("ctrl", "f") # Busca o contato
        sl(2)
        cola(nome)
        sl(2)
        pg.hotkey("ctrl", "1") # Abre o primeiro resultado
        sl(7)
        if img: # Uma imagem por mensagem da lista
            for mensagem in listMsg:
                _colar_imagem(self.pc, img, mensagem, 5)
            pg.press("esc")
        else: # Uma mensagem de texto por item
            for mensagem in listMsg:
                _enviar_texto(mensagem)
                sl(1)
            pg.press("esc")
        _limpar_busca()
        _focar_whatsapp()

    def enviar_msg_web(self, nome, mensagem, img=None):
        _focar_whatsapp() # WhatsApp Web em foco
        pg.hotkey("ctrl", "alt", "n") # Nova conversa no Web
        cola(nome)
        pg.press("enter")
        if img: # Envia imagem e legenda
            self.pc.write_image_to_clipboard(img)
            pg.hotkey("ctrl", "v")
            cola(mensagem)
            pg.press("enter")
            pg.press("esc")
        else: # So texto
            _enviar_texto(mensagem)
            pg.press("esc")
        _focar_whatsapp()

    def criar_imagem_SQL(self, consulta, arquivo=None):
        arquivo = arquivo or f"{DIST_DIR}/temp.png"
        with self.engine.connect() as conn:
            df = read_sql_query(consulta, conn)
            export(df, filename=arquivo, max_cols=-1, max_rows=-1, table_conversion="matplotlib")
            return arquivo

    def criar_imagem_SQL_GGPS(self, consulta, arquivo=None, escalonadas=None):
        arquivo = arquivo or f"{DIST_DIR}/temp.png"
        with self.engine.connect() as conn:
            df = read_sql_query(consulta, conn)
            if df.empty and escalonadas: return "src/zeradas.png" # Tabela vazia usa imagem pronta
            export(df, filename=arquivo, max_cols=-1, max_rows=-1, table_conversion="matplotlib")
            dt = Image.open(arquivo)
            logo = Image.open("src/GPS.png")
            hm = dt.size[1] + logo.size[1]
            wm = dt.size[0]
            modelo = Image.new("RGBA", (wm, hm), color="#DFDFDF")
            mid = int(modelo.width / 2) - int(logo.width / 2)
            modelo.paste(logo, (mid, 0), logo) # Logo centralizada no topo
            modelo.paste(dt, (0, logo.height + 1))
            modelo.save(arquivo)
            return arquivo
