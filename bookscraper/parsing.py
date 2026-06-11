"""Funzioni di estrazione dei dati dall'HTML (parsing con BeautifulSoup).

Dipendono solo da `bs4`: nessun I/O di rete.
"""

import logging
import re
from typing import Any

from bs4 import BeautifulSoup, Tag

logger = logging.getLogger(__name__)

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def estrai_valutazione_da_classe(classi: list[str]) -> int | None:
    """
    Estrae una valutazione numerica da una lista di classi CSS
    contenente una valutazione in formato testuale.

    :param classi: Lista di classi CSS da cui estrarre la valutazione.
    :return: Valutazione numerica da 1 a 5, oppure None se non trovata o input non valido.
    """
    try:
        if not isinstance(classi, list) or "star-rating" not in classi:
            logger.warning(
                msg="Input non valido o 'star-rating' non presente",
                extra={"classi": classi},
            )
            return None

        for c in classi:
            if c in RATING_MAP:
                valutazione = RATING_MAP[c]
                logger.info(
                    msg="Valutazione estratta correttamente",
                    extra={"valutazione": valutazione},
                )
                return valutazione

        logger.warning(
            msg="Nessuna valutazione trovata nella lista classi",
            extra={"classi": classi},
        )
        return None

    except Exception:
        logger.error("Errore durante l'estrazione della valutazione", exc_info=True)
        return None


def estrai_prezzo(prezzo_str: str) -> float | None:
    """
    Estrae il valore numerico del prezzo da una stringa che lo contiene.

    :param prezzo_str: Stringa contenente il prezzo.
    :return: Valore del prezzo come numero in virgola mobile, oppure None se non trovato.
    """
    try:
        match = re.search(r"([\d]+\.\d{2})", prezzo_str)
        if match:
            valore = float(match.group(1))
            logger.info(msg="Prezzo estratto correttamente", extra={"prezzo": valore})
            return valore
        else:
            logger.warning(
                msg="Nessun prezzo trovato nella stringa",
                extra={"prezzo_str": prezzo_str},
            )
            return None
    except Exception:
        logger.error("Errore durante l'estrazione del prezzo", exc_info=True)
        return None


def estrazione_product_pods_html(html: str) -> list[Tag]:
    """
    Estrae tutti gli elementi HTML article con classe product_pod dalla pagina HTML.

    :param html: Contenuto HTML della pagina.
    :return: Lista di tag BeautifulSoup corrispondenti ai product_pod.
    """
    try:
        if not html:
            logger.warning(msg="HTML vuoto o None, nessun tag estratto")
            return []

        soup = BeautifulSoup(html, "html.parser")
        product_pods = soup.find_all("article", class_="product_pod")

        if not product_pods:
            logger.warning(msg="Nessun tag 'product_pod' trovato nella pagina HTML")

        logger.info(
            msg="Estrazione product pods html avvenuta con successo",
            extra={"tag_estratti": len(product_pods)},
        )
        return product_pods

    except Exception:
        logger.error("Errore durante l'estrazione dei product pods dall'HTML", exc_info=True)
        return []


def _estrai_titolo(html: Tag) -> str | None:
    """Estrae il titolo da un product_pod, o None se il tag manca."""
    try:
        return html.find("h3").find("a")["title"].strip()
    except (AttributeError, TypeError, KeyError):
        logger.warning(msg="Titolo mancante nel product_pod")
        return None


def _estrai_valutazione(html: Tag) -> int | None:
    """Estrae la valutazione da un product_pod, o None se il tag manca."""
    try:
        return estrai_valutazione_da_classe(html.find("p", class_="star-rating")["class"])
    except (AttributeError, TypeError, KeyError):
        logger.warning(msg="Tag valutazione mancante nel product_pod")
        return None


def _estrai_prezzo(html: Tag) -> float | None:
    """Estrae il prezzo da un product_pod, o None se il tag manca."""
    try:
        return estrai_prezzo(html.find("p", class_="price_color").get_text(strip=True))
    except (AttributeError, TypeError):
        logger.warning(msg="Tag prezzo mancante nel product_pod")
        return None


def _estrai_disponibilita(html: Tag) -> bool | None:
    """Estrae la disponibilità da un product_pod, o None se il tag manca."""
    try:
        return "in stock" in html.find("p", class_="availability").get_text(strip=True).lower()
    except (AttributeError, TypeError):
        logger.warning(msg="Tag disponibilità mancante nel product_pod")
        return None


def estrazione_product_pod_info(html: Tag) -> dict[str, Any] | None:
    """
    Estrae le informazioni strutturate da un singolo blocco HTML product_pod.

    Ogni campo viene estratto in modo indipendente: l'assenza di un campo non
    azzera gli altri (il campo mancante resta ``None``). Un product_pod privo di
    **titolo** — la chiave minima identificativa — viene invece scartato.

    :param html: Tag HTML rappresentante un singolo product_pod.
    :return: Dizionario con le informazioni del prodotto, oppure None se il
        record è privo di titolo e va saltato.
    """
    titolo = _estrai_titolo(html)
    if not titolo:
        logger.warning(msg="product_pod privo di titolo: record saltato")
        return None

    product_pod_info = {
        "titolo": titolo,
        "valutazione_in_stelle": _estrai_valutazione(html),
        "prezzo": _estrai_prezzo(html),
        "disponibilita": _estrai_disponibilita(html),
    }

    logger.info(msg="Estratte info per product pod", extra=product_pod_info)
    return product_pod_info
