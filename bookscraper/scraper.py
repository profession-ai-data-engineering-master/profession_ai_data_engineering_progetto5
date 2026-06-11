"""Navigazione del sito e raccolta dell'HTML via Selenium (Chrome headless).

L'unico modulo che dipende da Selenium. Le opzioni di Chrome sono costruite in
modo portabile (nessun path hardcoded): Selenium Manager individua Chrome e il
driver da solo, e il profilo usa una cartella temporanea cross-platform.
"""

import logging
import tempfile

from ratelimit import limits, sleep_and_retry
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from .config import BASE_URL

logger = logging.getLogger(__name__)


def build_chrome_options():
    """Costruisce le opzioni di Chrome per l'esecuzione headless e portabile.

    :return: Opzioni configurate per il WebDriver.
    :rtype: selenium.webdriver.chrome.options.Options
    """
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    # Profilo in una cartella temporanea valida su qualsiasi sistema operativo.
    options.add_argument(f"--user-data-dir={tempfile.mkdtemp(prefix='bookscraper-chrome-')}")
    return options


@retry(
    reraise=True,
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((TimeoutException, WebDriverException)),
)
@sleep_and_retry
@limits(calls=1, period=1)
def estrai_sorgente_pagina(driver):
    """
    Attende che tutti gli elementi della pagina con classe product_pod siano presenti
    e restituisce il codice sorgente HTML della pagina corrente.

    :param driver: Istanza di Selenium WebDriver attiva.
    :type driver: selenium.webdriver.remote.webdriver.WebDriver
    :return: Codice sorgente HTML della pagina corrente.
    :rtype: str
    """
    try:
        WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "product_pod"))
        )

        pagina_corrente_element = driver.find_element(By.CLASS_NAME, "current")
        pagina_corrente = pagina_corrente_element.text if pagina_corrente_element else "sconosciuta"

        logger.info(msg="Estrazione sorgente pagina completata", extra={"pagina_corrente": pagina_corrente})
        return driver.page_source

    except Exception:
        logger.error("Errore durante l'estrazione del sorgente HTML della pagina", exc_info=True)
        return ""


def estrai_sorgenti_pagine():
    """
    Genera il codice sorgente HTML di tutte le pagine del sito books.toscrape.com.

    :yield: Codice sorgente HTML della pagina corrente.
    :rtype: generator of str
    """
    try:
        with webdriver.Chrome(options=build_chrome_options()) as driver:
            logger.info(msg="Avvio navigazione books.toscrape.com")
            driver.get(BASE_URL)

            WebDriverWait(driver, 15).until(
                EC.presence_of_all_elements_located((By.CLASS_NAME, "product_pod"))
            )

            while True:
                try:
                    yield estrai_sorgente_pagina(driver)
                    next_button = driver.find_elements(By.XPATH, "//li[@class='next'][1]/a")

                    if not next_button:
                        logger.info(msg="Pagine terminate (nessun bottone 'next' trovato)")
                        break

                    next_button[0].click()
                    logger.info(msg="Navigazione alla pagina successiva")

                    WebDriverWait(driver, 10).until(
                        EC.presence_of_all_elements_located((By.CLASS_NAME, "product_pod"))
                    )
                except Exception:
                    logger.error("Errore durante la navigazione o l'estrazione di una pagina", exc_info=True)
                    break

    except Exception:
        logger.error("Errore durante l'inizializzazione del driver o l'accesso al sito", exc_info=True)
