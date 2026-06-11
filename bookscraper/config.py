"""Costanti e configurazione del logging.

Modulo foglia: non importa nulla dal resto del package, così può essere
importato senza side-effect e senza dipendenze pesanti.
"""

import logging
import logging.handlers
import os

# --- Costanti del progetto -------------------------------------------------

BASE_URL = "https://books.toscrape.com/"
OUTPUT_FILE_NAME = "books.csv"

# Colonne del dataset prodotto.
COLUMNS = ["titolo", "valutazione_in_stelle", "prezzo", "disponibilita"]

# --- Logging ---------------------------------------------------------------

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "app.log")

_CONSOLE_FORMAT = "%(asctime)s  %(levelname)-8s  %(name)s  %(message)s"
_JSON_FORMAT = "%(asctime)s %(levelname)s %(name)s %(funcName)s %(message)s"


def configure_logging() -> None:
    """Configura il logging dell'applicazione.

    Va chiamata una sola volta, dall'entry-point (``pipeline.run``), e **non**
    all'import: importare un modulo del package non riconfigura il logging
    globale.

    Comportamento predefinito: log a console a livello INFO, formato leggibile.
    Nessuna cartella ``logs/`` viene creata.

    Per abilitare la scrittura su file rotante in formato JSON (compatibile con
    stack ELK/Kibana), impostare la variabile d'ambiente ``LOG_TO_FILE=1`` prima
    di eseguire la pipeline::

        LOG_TO_FILE=1 python -m bookscraper
    """
    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter(_CONSOLE_FORMAT))
    root.addHandler(console)

    if os.environ.get("LOG_TO_FILE"):
        from pythonjsonlogger import jsonlogger

        os.makedirs(LOG_DIR, exist_ok=True)
        file_handler = logging.handlers.RotatingFileHandler(
            LOG_FILE,
            maxBytes=5 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8",
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(jsonlogger.JsonFormatter(_JSON_FORMAT))
        root.addHandler(file_handler)
