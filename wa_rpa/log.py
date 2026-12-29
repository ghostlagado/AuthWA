import logging # Logs de erro
import re
from os import makedirs
from .config import LOG_DIR

_SENSITIVE = re.compile(r"(?i)((?:mssql|mysql|postgresql(?:\+psycopg2)?|sqlite)://)([^@\s/]+)@")
_UIDPWD = re.compile(r"(?i)\b(uid|pwd|password)\s*=\s*[^;,\s]+")
_SECRET_KV = re.compile(r"(?i)\b(token|api[_-]?key|secret|senha)\s*[:=]\s*[^\s,;]+")

class _MaskFilter(logging.Filter):
    def filter(self, record):
        msg = record.getMessage()
        msg = _SENSITIVE.sub(r"\1***:***@", msg)
        msg = _UIDPWD.sub(r"\1=***", msg)
        msg = _SECRET_KV.sub(r"\1=***", msg)
        record.msg = msg
        record.args = ()
        return True

try: makedirs(LOG_DIR, exist_ok=True) # Pasta de logs
except OSError: ...
logging.basicConfig(filename=f"{LOG_DIR}/error_logs.log", filemode="a", level=logging.ERROR, format="Horario do erro: %(asctime)s - %(levelname)s, Aqruivo: %(filename)s, Mensagem:%(message)s")
logger = logging.getLogger("root")
logger.addFilter(_MaskFilter())
