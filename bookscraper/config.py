"""Costanti e configurazione del logging.

Modulo foglia: non importa nulla dal resto del package (e nemmeno Selenium),
così può essere importato senza side-effect e senza dipendenze pesanti.
"""

import logging.config
import os

# --- Costanti del progetto -------------------------------------------------

BASE_URL = "https://books.toscrape.com/"
OUTPUT_FILE_NAME = "books.csv"

# Colonne del dataset prodotto.
COLUMNS = ["titolo", "valutazione_in_stelle", "prezzo", "disponibilita"]

# --- Logging ---------------------------------------------------------------

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "app.log")

# Log in formato JSON, compatibile con stack tipo ELK/Kibana per il
# monitoraggio dell'esecuzione. I log INFO (verbosi) vanno su file; a console
# si mostrano solo WARNING ed errori, per individuare le anomalie a colpo
# d'occhio.
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
            "format": "%(asctime)s %(levelname)s %(name)s %(funcName)s %(message)s",
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json",
            "level": "WARNING",
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": LOG_FILE,
            "maxBytes": 5 * 1024 * 1024,
            "backupCount": 5,
            "encoding": "utf-8",
            "formatter": "json",
            "level": "INFO",
        },
    },
    "root": {
        "level": "DEBUG",
        "handlers": ["console", "file"],
    },
}


def configure_logging():
    """Configura il logging dell'applicazione.

    Va chiamata una sola volta, dall'entry-point (`pipeline.run`), e **non**
    all'import: in questo modo importare un modulo del package non crea la
    cartella dei log né riconfigura il logging globale.
    """
    os.makedirs(LOG_DIR, exist_ok=True)
    logging.config.dictConfig(LOGGING_CONFIG)
