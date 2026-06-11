"""Test del parsing dell'HTML (funzioni pure, nessun I/O)."""

from bs4 import BeautifulSoup

from bookscraper.parsing import (
    estrai_prezzo,
    estrai_valutazione_da_classe,
    estrazione_product_pod_info,
    estrazione_product_pods_html,
)

# --- estrai_valutazione_da_classe -----------------------------------------


def test_valutazione_estratta_dalla_classe():
    assert estrai_valutazione_da_classe(["star-rating", "Three"]) == 3


def test_valutazione_senza_star_rating_ritorna_none():
    assert estrai_valutazione_da_classe(["Three"]) is None


def test_valutazione_input_non_lista_ritorna_none():
    assert estrai_valutazione_da_classe("star-rating Three") is None


def test_valutazione_classe_senza_rating_valido_ritorna_none():
    assert estrai_valutazione_da_classe(["star-rating", "Sei"]) is None


# --- estrai_prezzo ---------------------------------------------------------


def test_prezzo_estratto_da_stringa_con_valuta():
    assert estrai_prezzo("£51.77") == 51.77


def test_prezzo_senza_numero_ritorna_none():
    assert estrai_prezzo("Gratis") is None


# --- estrazione_product_pods_html -----------------------------------------


def test_estrae_tutti_i_product_pod(pagina_con_due_pod):
    pods = estrazione_product_pods_html(pagina_con_due_pod)
    assert len(pods) == 2


def test_html_vuoto_ritorna_lista_vuota():
    assert estrazione_product_pods_html("") == []


def test_html_senza_product_pod_ritorna_lista_vuota():
    assert estrazione_product_pods_html("<html><body>niente</body></html>") == []


# --- estrazione_product_pod_info ------------------------------------------


def _primo_pod(html: str):
    return BeautifulSoup(html, "html.parser").find("article", class_="product_pod")


def test_info_complete_da_pod_completo(product_pod_completo):
    info = estrazione_product_pod_info(_primo_pod(product_pod_completo))
    assert info == {
        "titolo": "A Light in the Attic",
        "valutazione_in_stelle": 3,
        "prezzo": 51.77,
        "disponibilita": True,
    }


def test_pod_senza_titolo_viene_scartato(product_pod_senza_titolo):
    assert estrazione_product_pod_info(_primo_pod(product_pod_senza_titolo)) is None


def test_estrazione_resiliente_per_campo(product_pod_senza_prezzo):
    # Manca solo il prezzo: gli altri campi devono restare valorizzati.
    info = estrazione_product_pod_info(_primo_pod(product_pod_senza_prezzo))
    assert info["titolo"] == "Libro Senza Prezzo"
    assert info["valutazione_in_stelle"] == 4
    assert info["prezzo"] is None
    assert info["disponibilita"] is True


def test_solo_il_titolo_presente_gli_altri_campi_sono_none():
    # Pod con titolo ma senza rating, prezzo e disponibilità: il record non va
    # scartato (ha il titolo), gli altri campi diventano None in modo isolato.
    html = '<article class="product_pod"><h3><a title="Solo Titolo">x</a></h3></article>'
    info = estrazione_product_pod_info(_primo_pod(html))
    assert info == {
        "titolo": "Solo Titolo",
        "valutazione_in_stelle": None,
        "prezzo": None,
        "disponibilita": None,
    }
