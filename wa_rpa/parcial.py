from datetime import datetime # Relogio do agendamento
from webbrowser import open_new_tab # Abre o WhatsApp Web
from .config import DBs
from .emailer import enviar_email
from .wa import WA, dsp

class Parcial:
    def __init__(self, uid=None, pwd=None, server=None, database=None, bd=DBs[0], hora_inicio=0, hora_final=23, tipo="app"):
        """Agenda funcoes entre hora_inicio e hora_final. tipo: app ou web."""
        self.hora_inicio = hora_inicio # Primeira hora em que o lote pode rodar
        self.hora_final = hora_final # Hora que reinicia o contador
        self.whats = WA()
        self.type = tipo # app = desktop, web = WhatsApp Web
        if uid and pwd and server and database:
            self.engine = self.whats.sql_connection(uid, pwd, server, database, bd)

    def update(self):
        self.now = datetime.now()
        self.time = self.now.time()
        self.hora = int(self.now.hour)
        self.date = self.now.date()
        self.day = self.now.day
        self.month = self.now.month
        self.year = self.now.year
        self.fds = self.now.strftime("%a") # Sat/Sun separam fim de semana
        if self.hora == 24: self.hora = 0

    def definir_inicio(self):
        self.update()
        alternated = 0
        if self.hora == 0: alternated = 1
        if self.hora == 23: alternated = 0
        if self.hora_inicio == self.hora: alternated = self.hora_inicio
        if self.hora < self.hora_inicio: alternated = self.hora_inicio
        if self.hora > self.hora_inicio: alternated = self.hora + 1
        return alternated # Proxima hora cheia a executar

    def _rodar_lote(self, lote, h):
        try:
            for i in lote: i()
            return h + 1 # Avanca para nao repetir na mesma hora
        except Exception as erro:
            enviar_email(str(erro))
            return h

    def main_loop(self, funcs: list):
        if self.type == "web": open_new_tab("https://web.whatsapp.com/")
        h = self.definir_inicio()
        while True:
            self.update()
            for f in funcs:
                if type(f) == list: # Lista roda no fim de semana
                    if self.fds == "Sat" or self.fds == "Sun":
                        if self.hora == h: h = self._rodar_lote(f, h)
                if type(f) == tuple: # Tupla roda em dia de semana
                    if self.fds != "Sat" and self.fds != "Sun":
                        if self.hora == h: h = self._rodar_lote(f, h)
                if self.hora == self.hora_final: h = self.hora_inicio
            dsp(h)
