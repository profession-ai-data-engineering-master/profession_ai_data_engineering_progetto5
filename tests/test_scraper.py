"""Test della navigazione e raccolta HTML.

Il retry (tenacity) e il rate limiting (ratelimit) sono comportamenti
dichiarativi di libreria con attese reali: non li esercitiamo con attese vere.
Verifichiamo la nostra logica — forzatura dell'encoding, paginazione, gestione
degli errori — e ci limitiamo a un'asserzione sulla configurazione del retry.
"""

from unittest.mock import MagicMock

import requests

from bookscraper import scraper
from bookscraper.scraper import (
    _trova_pagina_successiva,
    estrai_sorgenti_pagine,
    scarica_pagina,
)

# --- scarica_pagina --------------------------------------------------------


def test_scarica_pagina_forza_utf8_e_ritorna_il_testo(monkeypatch):
    response = MagicMock()
    response.text = "<html>ciao</html>"
    response.status_code = 200

    get = MagicMock(return_value=response)
    monkeypatch.setattr(scraper.requests, "get", get)

    assert scarica_pagina("https://example.com") == "<html>ciao</html>"
    # L'encoding va forzato a utf-8 (il server non dichiara il charset).
    assert response.encoding == "utf-8"
    response.raise_for_status.assert_called_once()
    # Richiesta con timeout esplicito e User-Agent.
    _, kwargs = get.call_args
    assert kwargs["timeout"] == scraper.REQUEST_TIMEOUT
    assert "User-Agent" in kwargs["headers"]


def test_scarica_pagina_configura_tre_tentativi_di_retry():
    # Asserzione sulla configurazione dichiarativa, senza attese reali.
    assert scarica_pagina.retry.stop.max_attempt_number == 3


# --- _trova_pagina_successiva ---------------------------------------------


def test_trova_pagina_successiva_risolve_url_assoluto(pagina_con_due_pod):
    url = _trova_pagina_successiva(pagina_con_due_pod, "https://books.toscrape.com/")
    assert url == "https://books.toscrape.com/page-2.html"


def test_nessuna_pagina_successiva_sulla_pagina_finale(pagina_finale):
    assert _trova_pagina_successiva(pagina_finale, "https://books.toscrape.com/") is None


# --- estrai_sorgenti_pagine -----------------------------------------------


def test_segue_la_paginazione_fino_allultima(monkeypatch, pagina_con_due_pod, pagina_finale):
    # Prima pagina ha il link 'next', la seconda no: due pagine in totale.
    pagine = iter([pagina_con_due_pod, pagina_finale])
    monkeypatch.setattr(scraper, "scarica_pagina", lambda url: next(pagine))

    risultato = list(estrai_sorgenti_pagine())
    assert risultato == [pagina_con_due_pod, pagina_finale]


def test_errore_di_rete_interrompe_senza_propagare(monkeypatch):
    def esplode(url):
        raise requests.exceptions.RequestException("boom")

    monkeypatch.setattr(scraper, "scarica_pagina", esplode)

    # L'errore viene loggato e la navigazione si interrompe: nessuna eccezione,
    # nessuna pagina prodotta.
    assert list(estrai_sorgenti_pagine()) == []
