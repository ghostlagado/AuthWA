import logging # Logs de erro
from os import makedirs
from .config import LOG_DIR

try: makedirs(LOG_DIR, exist_ok=True) # Pasta de logs
except OSError: ...
logging.basicConfig(filename=f"{LOG_DIR}/error_logs.log", filemode="a", level=logging.ERROR, format="Horario do erro: %(asctime)s - %(levelname)s, Aqruivo: %(filename)s, Mensagem:%(message)s")
logger = logging.getLogger("root")
