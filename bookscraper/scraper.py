"""Navigazione del sito e raccolta dell'HTML via HTTP (requests).

`books.toscrape.com` è un sito statico (HTML puro, niente JavaScript): l'HTML si
ottiene con una semplice GET, senza bisogno di un browser. La paginazione viene
seguita leggendo il link "next" da ogni pagina.
"""

import logging
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from ratelimit import limits, sleep_and_retry
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from .config import BASE_URL

logger = logging.getLogger(__name__)

# User-Agent esplicito: buona educazione verso il server ed evita risposte
# anomale a client "anonimi".
HEADERS = {"User-Agent": "bookscraper/0.1 (+https://books.toscrape.com)"}

REQUEST_TIMEOUT = 15


@retry(
    reraise=True,
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(requests.exceptions.RequestException),
)
@sleep_and_retry
@limits(calls=1, period=1)
def scarica_pagina(url):
    """
    Scarica l'HTML di una pagina via GET, con retry e rate limiting.

    :param url: URL della pagina da scaricare.
    :type url: str
    :return: Codice sorgente HTML della pagina.
    :rtype: str
    """
    response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    # Il server non dichiara il charset nell'header HTTP: requests lo indovina
    # (Latin-1) e corromperebbe i caratteri non-ASCII. Le pagine sono UTF-8
    # (<meta charset="utf-8">), quindi lo forziamo esplicitamente.
    response.encoding = "utf-8"
    logger.info(msg="Pagina scaricata", extra={"url": url, "status_code": response.status_code})
    return response.text


def _trova_pagina_successiva(html, url_corrente):
    """
    Estrae l'URL assoluto della pagina successiva dal link "next", o None se la
    paginazione è terminata.

    :param html: HTML della pagina corrente.
    :type html: str
    :param url_corrente: URL della pagina corrente, per risolvere il link relativo.
    :type url_corrente: str
    :return: URL assoluto della pagina successiva, oppure None.
    :rtype: str or None
    """
    next_link = BeautifulSoup(html, "html.parser").select_one("li.next > a")
    if not next_link or not next_link.get("href"):
        logger.info(msg="Pagine terminate (nessun link 'next' trovato)")
        return None
    return urljoin(url_corrente, next_link["href"])


def estrai_sorgenti_pagine():
    """
    Genera il codice sorgente HTML di tutte le pagine del sito books.toscrape.com.

    :yield: Codice sorgente HTML della pagina corrente.
    :rtype: generator of str
    """
    url = BASE_URL
    logger.info(msg="Avvio navigazione books.toscrape.com")
    while url:
        try:
            html = scarica_pagina(url)
        except requests.exceptions.RequestException:
            logger.error("Errore durante lo scarico di una pagina", exc_info=True)
            break

        yield html
        url = _trova_pagina_successiva(html, url)

    logger.info(msg="Navigazione terminata")
