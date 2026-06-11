# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.3
#   kernelspec:
#     display_name: Python 3
#     name: python3
# ---

# %% [markdown] id="view-in-github" colab_type="text"
# <a href="https://colab.research.google.com/github/profession-ai-data-engineering-master/profession_ai_data_engineering_progetto5/blob/main/profession_ai_data_engineering_progetto5.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>

# %% [markdown] id="FVYdS5uG5DD5"
# # Scraping delle pagine di una libreria online
#
# ## Contesto del Progetto
# BookSmart Solutions S.r.l. è un’azienda specializzata nella vendita online di libri. L’azienda desidera migliorare le sue analisi di mercato e comprendere meglio la concorrenza, raccogliendo dati strutturati dalle pagine di una libreria online concorrente.  
# Per farlo, è necessario implementare **uno script di scraping** che estragga informazioni chiave dai libri presenti nel sito.
#
# ## Obiettivo del Progetto
# L’obiettivo principale è realizzare uno **script di web scraping** che possa estrarre le seguenti informazioni dai libri presenti nella libreria online:
#
# - **Titolo del libro**  
# - **Valutazione in stelle** (rating)  
# - **Prezzo del libro**  
# - **Disponibilità** (se in stock o esaurito)  
#
# Una volta estratti, i dati dovranno essere organizzati in un formato strutturato e salvati in un file CSV, così da poter essere utilizzati dal team di marketing e vendita per l’analisi delle informazioni.
#
# ## Valore Aggiunto
# Il progetto fornisce diversi vantaggi per BookSmart Solutions:
#
# 1. **Analisi Competitiva Avanzata**  
#    L’accesso ai dati sui prezzi, sulle valutazioni e sulla disponibilità consente all’azienda di confrontare le sue offerte con quelle della concorrenza, migliorando le strategie di pricing e marketing.  
# 2. **Ottimizzazione dell’Offerta di Prodotti**  
#    Grazie alle informazioni raccolte, il team potrà identificare rapidamente i titoli più venduti o più apprezzati dal pubblico, permettendo a BookSmart di focalizzarsi sui prodotti che hanno maggiori probabilità di successo.  
# 3. **Automazione delle Ricerche di Mercato**  
#    Lo scraping automatizza un processo che altrimenti richiederebbe risorse e tempo, rendendo più efficiente la raccolta di dati importanti.  
# 4. **Integrazione con Sistemi Interni**  
#    Il file CSV prodotto può essere integrato facilmente con altri sistemi aziendali, come piattaforme di business intelligence o strumenti di analisi dei dati.  
#
# ## Fasi del Progetto
#
# ### 1. Estrarre i Dati delle Pagine dei Libri
# Lo script deve effettuare il scraping delle pagine del sito web della libreria online <https://books.toscrape.com> e raccogliere le seguenti informazioni per ogni libro:
#
# - **Titolo**: Nome del libro  
# - **Valutazione in stelle**: Rappresentata graficamente nel sito, deve essere convertita in un valore numerico (ad es. da 1 a 5 stelle).  
# - **Prezzo**: Catturare il prezzo indicato.  
# - **Disponibilità**: Verificare se il libro è disponibile o esaurito.  
#
# ### 2. Strutturare i Dati
# I dati raccolti verranno strutturati in un formato tabellare con le seguenti colonne:
#
# - Titolo  
# - Valutazione in stelle  
# - Prezzo  
# - Disponibilità  
#
# ### 3. Salvataggio in CSV
# I dati devono essere salvati in un file chiamato **`books.csv`**.  
# Questo file sarà facilmente leggibile da strumenti di analisi come Excel, Tableau o Power BI, e potrà essere utilizzato anche per ulteriori elaborazioni automatiche.
#
# ### 4. Gestione delle Eccezioni
# Durante lo scraping, è fondamentale gestire le eccezioni per evitare che lo script si interrompa in caso di errori come:
#
# - **Errori di rete**: in caso di timeout o mancanza connessione al sito, lo script deve ritentare l’accesso o saltare il libro problematico.  
# - **Modifiche nel layout della pagina**: se la struttura HTML della pagina cambia, lo script deve essere abbastanza flessibile da adattarsi e continuare a raccogliere i dati.  
# - **Dati mancanti**: lo script deve essere in grado di gestire l’assenza di alcuni campi (ad es. se un libro non ha recensioni) senza fermarsi.  
#
# ## Conclusione
# Questo progetto di scraping fornirà a BookSmart Solutions una base dati completa e aggiornata delle offerte concorrenti, dando un importante vantaggio competitivo nel settore dell’e-commerce di libri. Grazie a queste informazioni, l’azienda potrà ottimizzare le proprie strategie di marketing e vendita, migliorando l’efficacia complessiva delle sue operazioni.
#
#

# %% [markdown] id="6EE4bcGC9_K5"
# # Scelte progettuali
# Per questo progetto ho deciso di impostare il tutto come una pipeline sfruttando i concetti di composizione di funzioni e limitandomi al paradigma funzionale.

# %% [markdown] id="O94Zxx-4-brb"
# # Setup selenium

# %% [markdown] id="63bJys2rXqke"
# Ho riorganizzato lo script shell per ottimizzare l'installazione ed evitare di ripetere passaggi non necessari.

# %% colab={"base_uri": "https://localhost:8080/"} id="nWbsT9zuE_kJ" outputId="09e6a278-7c38-411c-99be-beb325ab5406"
# %%shell

# set -e

# if ! command -v google-chrome >/dev/null; then
#   echo "Installo Google Chrome..."
#   curl -sSL https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb -o /tmp/chrome.deb
#   sudo DEBIAN_FRONTEND=noninteractive dpkg -i /tmp/chrome.deb >/dev/null 2>&1 || sudo DEBIAN_FRONTEND=noninteractive apt-get -qq -y install -f >/dev/null
#   rm -f /tmp/chrome.deb
#   echo "Installazione completata con successo!"
# else
#   echo "Google Chrome già installato"
# fi

# if ! command -v chromedriver >/dev/null; then
#   echo "Installo ChromeDriver..."
#   CHROME_DRIVER_VERSION=$(curl -sS https://chromedriver.storage.googleapis.com/LATEST_RELEASE)
#   curl -sSL "https://chromedriver.storage.googleapis.com/${CHROME_DRIVER_VERSION}/chromedriver_linux64.zip" -o /tmp/chromedriver.zip
#   unzip -oq /tmp/chromedriver.zip -d /tmp/
#   chmod +x /tmp/chromedriver
#   sudo mv /tmp/chromedriver /usr/local/bin/chromedriver
#   rm -f /tmp/chromedriver.zip
#   echo "🎉 Installazione completata con successo!"
# else
#   echo "ChromeDriver già installato"
# fi

# if [ ! -f /lib/udev/rules.d/70-u2f.rules ]; then
#   echo "Installo regole udev per U2F..."
#   curl -sSL http://archive.ubuntu.com/ubuntu/pool/main/libu/libu2f-host/libu2f-udev_1.1.4-1_all.deb -o /tmp/libu2f-udev.deb
#   sudo DEBIAN_FRONTEND=noninteractive dpkg -i /tmp/libu2f-udev.deb >/dev/null 2>&1 || sudo DEBIAN_FRONTEND=noninteractive apt-get -qq -y install -f >/dev/null
#   rm -f /tmp/libu2f-udev.deb
#   echo "Installazione completata con successo!"
# else
#   echo "Udev rules per U2F già installate"
# fi


# %% [markdown] id="ToQ4f934TGyP"
# Verifico la versione di ChromeDriver installata

# %% colab={"base_uri": "https://localhost:8080/"} id="CBjr_lxMLQCs" outputId="de676b5d-42b1-44ed-e940-e816367cbbb6"
# !chromedriver --version

# %% [markdown] id="_Jw05rVzTMvX"
# # Installazione pacchetti

# %% id="e7ifvHEkHf20" colab={"base_uri": "https://localhost:8080/"} outputId="bd70a330-e7e4-4e15-d86f-058163427cc2"
# %pip install -q selenium chromedriver-autoinstaller ratelimit python-json-logger

# %% [markdown] id="8vMvyqLqTVMo"
# # Imports

# %% id="1I_VHhDlkk0i"
import sys, shutil, os
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import re
from ratelimit import limits, sleep_and_retry
from bs4 import BeautifulSoup
import pandas as pd
import logging.config
from pythonjsonlogger import jsonlogger
import logging
from logging.handlers import RotatingFileHandler
from tenacity import (
    retry, stop_after_attempt, wait_exponential, retry_if_exception_type
)
from selenium.common.exceptions import TimeoutException, WebDriverException

# %% [markdown] id="fOwsvhQGqixB"
# # Costanti

# %% id="i_Uh_Uq2q5c1"
OUTPUT_FILE_NAME = "books.csv"

# %% [markdown] id="c6HBOqwaTYgv"
# # Configurazione del logger

# %% [markdown] id="2jJun8WrTbtk"
# La mia intenzione è di configurare il log in formato json in modo che sia compatibile con eventuali stack ELK per il monitoraggio dei log della procedura. Esula dall'obiettivo dell'esercizio ma ritengo sia una buona pratica che favorirà il monitoraggio dell'esecuzione e l'eventuale impostazione di alert (Kibana con modulo Alerting) in caso di fallimento dell'esecuzione.
#
# I log a level info li scrivo su file in quanto molto verbosi, quelli a console li passo a WARN per rintracciare situazioni anomale o errori in maniera puntuale.

# %% id="1b8L60xtfkaM"
# assicuriamoci che la cartella esista
os.makedirs("logs", exist_ok=True)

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
            "level": "WARN",
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "logs/app.log",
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
logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

# %% [markdown] id="FqFCuWXiUHmi"
# # Configurazione del driver per Selenium

# %% id="h2OeG6HRFrL6"
# Forza l'uso del binario di Chrome appena installato
chrome_bin = "/usr/bin/google-chrome"

# Directory temporanea per il profilo (evita permessi /dev/shm piccoli)
profile_dir = "/tmp/colab_chrome_profile"
shutil.rmtree(profile_dir, ignore_errors=True)
os.makedirs(profile_dir, exist_ok=True)

# 1️⃣ Scarica/aggiorna ChromeDriver se necessario
chromedriver_autoinstaller.install()   # in ~/.wdm/...

# 2️⃣ Imposta le opzioni per il container Colab
options = Options()
options.binary_location = chrome_bin
options.add_argument("--headless=new")      # motore headless moderno
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--window-size=1920,1080")
options.add_argument(f"--user-data-dir={profile_dir}")
options.add_argument("--remote-debugging-port=9222")


# %% [markdown] id="8_tl7-32UR5w"
# # Utilities

# %% id="0iqT08VKrkIx"
def estrai_valutazione_da_classe(classi):
    """
    Estrae una valutazione numerica da una lista di classi CSS contenente una valutazione in formato testuale.

    :param classi: Lista di classi CSS da cui estrarre la valutazione.
    :type classi: list
    :return: Valutazione numerica da 1 a 5, oppure None se non trovata o input non valido.
    :rtype: int or None
    """
    try:
        if not isinstance(classi, list) or 'star-rating' not in classi:
            logger.warning(msg="Input non valido o 'star-rating' non presente", extra={"classi": classi})
            return None

        rating_map = {
            "One": 1,
            "Two": 2,
            "Three": 3,
            "Four": 4,
            "Five": 5
        }

        for c in classi:
            if c in rating_map:
                valutazione = rating_map[c]
                logger.info(msg="Valutazione estratta correttamente", extra={"valutazione": valutazione})
                return valutazione

        logger.warning(msg="Nessuna valutazione trovata nella lista classi", extra={"classi": classi})
        return None

    except Exception as e:
        logger.error("Errore durante l'estrazione della valutazione", exc_info=True)
        return None


# %% id="i-Dyb-8eUWAk"
def estrai_prezzo(prezzo_str):
    """
    Estrae il valore numerico del prezzo da una stringa che lo contiene.

    :param prezzo_str: Stringa contenente il prezzo.
    :type prezzo_str: str
    :return: Valore del prezzo come numero in virgola mobile, oppure None se non trovato.
    :rtype: float or None
    """
    try:
        match = re.search(r'([\d]+\.\d{2})', prezzo_str)
        if match:
            valore = float(match.group(1))
            logger.info(msg=f"Prezzo estratto correttamente", extra={"prezzo": valore})
            return valore
        else:
            logger.warning(msg="Nessun prezzo trovato nella stringa", extra={"prezzo_str": prezzo_str})
            return None
    except Exception as e:
        logger.error("Errore durante l'estrazione del prezzo", exc_info=True)
        return None


# %% id="GDNzHk_kUgxe"
def inizializza_csv():
    """
    Inizializza il CSV vuoto con intestazioni predefinite per i prodotti.

    :return: None
    :rtype: None
    """
    csv_path = OUTPUT_FILE_NAME
    columns = ['titolo', 'valutazione_in_stelle', 'prezzo', 'disponibilita']

    try:
        pd.DataFrame(columns=columns).to_csv(csv_path, index=False)
        logger.info(msg=f"CSV inizializzato correttamente in '{csv_path}'", extra={"columns": columns})
    except Exception as e:
        logger.error("Errore durante l'inizializzazione del CSV", exc_info=True)


# %% [markdown] id="4dFg2dcwU41k"
# # Html Generator

# %% [markdown] id="Zc2J-LFLVlmr"
# Ho deciso di gestire il timing ed eventuali retry utilizzando la libreria ratelimit. La mia idea era quella di sfruttare un generatore python per scorrere le pagine ed estrarre l'html. Essendo che ogni pagina ha al più 20 elementi considero ogni pagina come la dimensione dei miei bulk e di step in step farò processare ogni bulk dalla pipeline delle mie funzioni.

# %% id="b6FN8pDIbRiA"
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

    except Exception as e:
        logger.error("Errore durante l'estrazione del sorgente HTML della pagina", exc_info=True)
        return ""


# %% id="iXHtwcLor2rh"
def estrai_sorgenti_pagine():
    """
    Genera il codice sorgente HTML di tutte le pagine del sito books.toscrape.com.

    :yield: Codice sorgente HTML della pagina corrente.
    :rtype: generator of str
    """
    try:
        with webdriver.Chrome(options=options) as driver:
            logger.info(msg="Avvio navigazione books.toscrape.com")
            driver.get("https://books.toscrape.com/")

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
                except Exception as e:
                    logger.error("Errore durante la navigazione o l'estrazione di una pagina", exc_info=True)
                    break

    except Exception as e:
        logger.error("Errore durante l'inizializzazione del driver o l'accesso al sito", exc_info=True)



# %% [markdown] id="VpvP9WC-UiOF"
# # Pipeline

# %% id="P-Ha0B5rvbKg"
def estrazione_product_pods_html(html):
    """
    Estrae tutti gli elementi HTML article con classe product_pod dalla pagina HTML.

    :param html: Contenuto HTML della pagina.
    :type html: str
    :return: Lista di tag BeautifulSoup corrispondenti ai product_pod.
    :rtype: list[bs4.element.Tag]
    """
    try:
        if not html:
            logger.warning(msg = "HTML vuoto o None, nessun tag estratto")
            return []

        soup = BeautifulSoup(html, "html.parser")
        product_pods = soup.find_all('article', class_='product_pod')

        if not product_pods:
            logger.warning(msg = "Nessun tag 'product_pod' trovato nella pagina HTML")

        logger.info(msg = "Estrazione product pods html avvenuta con successo", extra={"tag_estratti": len(product_pods)})
        return product_pods

    except Exception as e:
        logger.error("Errore durante l'estrazione dei product pods dall'HTML", exc_info=True)
        return []



# %% id="HgbwQGJRUOZr"
def estrazione_product_pod_info(html):
    """
    Estrae le informazioni strutturate da un singolo blocco HTML product_pod.

    :param html: Tag HTML rappresentante un singolo product_pod.
    :type html: bs4.element.Tag
    :return: Dizionario contenente le informazioni del prodotto.
    :rtype: dict
    """
    try:
        titolo = html.find('h3').find('a')['title'].strip()
        valutazione_in_stelle = estrai_valutazione_da_classe(html.find('p', class_="star-rating")["class"])
        prezzo = estrai_prezzo(html.find('p', class_="price_color").get_text(strip=True))
        disponibilita = "in stock" in html.find("p", class_="availability").get_text(strip=True).lower()

        product_pod_info = {
            "titolo": titolo,
            "valutazione_in_stelle": valutazione_in_stelle,
            "prezzo": prezzo,
            "disponibilita": disponibilita
        }

        logger.info(msg = "Estratte info per product pod", extra = product_pod_info)
        return product_pod_info

    except AttributeError as e:
        logger.warning(msg = f"Tag mancante nell'HTML: {e}")
    except Exception as e:
        logger.error("Errore durante l'estrazione delle info da product pod", exc_info=True)
    return {
        "titolo": None,
        "valutazione_in_stelle": None,
        "prezzo": None,
        "disponibilita": None
    }


# %% id="PSdUlpITcmFu"
def converti_product_pods_to_dataframe(product_pods_info):
    """
    Converte una lista di dizionari contenenti informazioni sui prodotti in un DataFrame Pandas.

    :param product_pods_info: Lista di dizionari con le informazioni estratte dai product_pod.
    :type product_pods_info: list[dict]
    :return: DataFrame contenente le informazioni strutturate dei prodotti.
    :rtype: pandas.DataFrame
    """
    try:
        if not product_pods_info:
            logger.warning(msg = "Lista di product_pods vuota o None, restituito DataFrame vuoto")
            return pd.DataFrame()

        product_pods_df = pd.DataFrame(product_pods_info)
        logger.info(
            msg = "DataFrame generato correttamente",
            extra = {
                "prodotti_in_df": product_pods_df.reset_index().to_dict(orient="records"),
                "prodotti_in_df_count": len(product_pods_df.index)
            }
        )
        return product_pods_df

    except Exception as e:
        logger.error("Errore durante la conversione dei product_pods in DataFrame", exc_info=True)
        return pd.DataFrame()


# %% id="MC4sSNfNe2H3"
def salva_product_pods_df_to_csv(product_pods_df):
    """
    Salva il DataFrame contenente informazioni sui prodotti accodandolo al CSV.

    :param product_pods_df: DataFrame con le informazioni da salvare.
    :type product_pods_df: pandas.DataFrame
    :return: None
    :rtype: None
    """
    try:
        if product_pods_df.empty:
            logger.warning(msg = f"Attenzione: Dataframe vuoto, nessun dato scritto in {OUTPUT_FILE_NAME}")
            return
        product_pods_df.to_csv(OUTPUT_FILE_NAME, mode='a', header=False, index=False)
        logger.info(msg = f"DataFrame trascritto in {OUTPUT_FILE_NAME}",extra={"prodotti_inseriti": len(product_pods_df.index)})
    except Exception as e:
        logger.error(f"Errore durante la scrittura del DataFrame in {OUTPUT_FILE_NAME}", exc_info=True)


# %% [markdown] id="gzM1B-I5WeLP"
# # Esecuzione della pipeline

# %% id="PMH-Ta0jyUxP"
inizializza_csv()
for sorgente in estrai_sorgenti_pagine():
    product_pods = list(estrazione_product_pods_html(sorgente))
    product_pods_info = list(map(estrazione_product_pod_info,product_pods))
    product_pods_df = converti_product_pods_to_dataframe(product_pods_info)
    salva_product_pods_df_to_csv(product_pods_df)
