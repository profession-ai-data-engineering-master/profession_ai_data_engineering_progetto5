"""Funzioni di estrazione dei dati dall'HTML (parsing con BeautifulSoup).

Dipendono solo da `bs4`: nessun I/O di rete, nessun Selenium.
"""

import logging
import re

from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def estrai_valutazione_da_classe(classi):
    """
    Estrae una valutazione numerica da una lista di classi CSS contenente una valutazione in formato testuale.

    :param classi: Lista di classi CSS da cui estrarre la valutazione.
    :type classi: list
    :return: Valutazione numerica da 1 a 5, oppure None se non trovata o input non valido.
    :rtype: int or None
    """
    try:
        if not isinstance(classi, list) or "star-rating" not in classi:
            logger.warning(msg="Input non valido o 'star-rating' non presente", extra={"classi": classi})
            return None

        for c in classi:
            if c in RATING_MAP:
                valutazione = RATING_MAP[c]
                logger.info(msg="Valutazione estratta correttamente", extra={"valutazione": valutazione})
                return valutazione

        logger.warning(msg="Nessuna valutazione trovata nella lista classi", extra={"classi": classi})
        return None

    except Exception:
        logger.error("Errore durante l'estrazione della valutazione", exc_info=True)
        return None


def estrai_prezzo(prezzo_str):
    """
    Estrae il valore numerico del prezzo da una stringa che lo contiene.

    :param prezzo_str: Stringa contenente il prezzo.
    :type prezzo_str: str
    :return: Valore del prezzo come numero in virgola mobile, oppure None se non trovato.
    :rtype: float or None
    """
    try:
        match = re.search(r"([\d]+\.\d{2})", prezzo_str)
        if match:
            valore = float(match.group(1))
            logger.info(msg="Prezzo estratto correttamente", extra={"prezzo": valore})
            return valore
        else:
            logger.warning(msg="Nessun prezzo trovato nella stringa", extra={"prezzo_str": prezzo_str})
            return None
    except Exception:
        logger.error("Errore durante l'estrazione del prezzo", exc_info=True)
        return None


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
            logger.warning(msg="HTML vuoto o None, nessun tag estratto")
            return []

        soup = BeautifulSoup(html, "html.parser")
        product_pods = soup.find_all("article", class_="product_pod")

        if not product_pods:
            logger.warning(msg="Nessun tag 'product_pod' trovato nella pagina HTML")

        logger.info(msg="Estrazione product pods html avvenuta con successo", extra={"tag_estratti": len(product_pods)})
        return product_pods

    except Exception:
        logger.error("Errore durante l'estrazione dei product pods dall'HTML", exc_info=True)
        return []


def estrazione_product_pod_info(html):
    """
    Estrae le informazioni strutturate da un singolo blocco HTML product_pod.

    :param html: Tag HTML rappresentante un singolo product_pod.
    :type html: bs4.element.Tag
    :return: Dizionario contenente le informazioni del prodotto.
    :rtype: dict
    """
    try:
        titolo = html.find("h3").find("a")["title"].strip()
        valutazione_in_stelle = estrai_valutazione_da_classe(html.find("p", class_="star-rating")["class"])
        prezzo = estrai_prezzo(html.find("p", class_="price_color").get_text(strip=True))
        disponibilita = "in stock" in html.find("p", class_="availability").get_text(strip=True).lower()

        product_pod_info = {
            "titolo": titolo,
            "valutazione_in_stelle": valutazione_in_stelle,
            "prezzo": prezzo,
            "disponibilita": disponibilita,
        }

        logger.info(msg="Estratte info per product pod", extra=product_pod_info)
        return product_pod_info

    except AttributeError as e:
        logger.warning(msg=f"Tag mancante nell'HTML: {e}")
    except Exception:
        logger.error("Errore durante l'estrazione delle info da product pod", exc_info=True)
    return {
        "titolo": None,
        "valutazione_in_stelle": None,
        "prezzo": None,
        "disponibilita": None,
    }
