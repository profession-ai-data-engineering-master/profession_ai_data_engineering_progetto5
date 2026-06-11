"""Fixtures condivise: frammenti HTML che riproducono la struttura reale di
books.toscrape.com, così i test di parsing lavorano su input realistici senza
toccare la rete.
"""

import pytest

# Un singolo product_pod completo, ricalcato sulla struttura del sito reale.
PRODUCT_POD_COMPLETO = """
<article class="product_pod">
    <div class="image_container">
        <a href="catalogue/a-light-in-the-attic_1000/index.html">
            <img src="media/cache/2c/da/2cda.jpg" alt="A Light in the Attic" class="thumbnail">
        </a>
    </div>
    <p class="star-rating Three"><i class="icon-star"></i></p>
    <h3><a href="catalogue/a-light-in-the-attic_1000/index.html"
           title="A Light in the Attic">A Light in the ...</a></h3>
    <div class="product_price">
        <p class="price_color">&pound;51.77</p>
        <p class="instock availability"><i class="icon-ok"></i> In stock </p>
    </div>
</article>
"""

# Un product_pod a cui manca il blocco prezzo: serve a verificare l'estrazione
# resiliente per-campo (prezzo None, ma titolo/rating/disponibilità presenti).
PRODUCT_POD_SENZA_PREZZO = """
<article class="product_pod">
    <p class="star-rating Four"><i class="icon-star"></i></p>
    <h3><a href="catalogue/foo_1/index.html" title="Libro Senza Prezzo">Libro Senza ...</a></h3>
    <div class="product_price">
        <p class="instock availability"><i class="icon-ok"></i> In stock </p>
    </div>
</article>
"""

# Un product_pod privo di titolo: deve essere scartato a monte.
PRODUCT_POD_SENZA_TITOLO = """
<article class="product_pod">
    <p class="star-rating One"><i class="icon-star"></i></p>
    <div class="product_price">
        <p class="price_color">&pound;10.00</p>
        <p class="availability">Out of stock</p>
    </div>
</article>
"""


def _pagina(pods: str, next_href: str | None) -> str:
    """Costruisce una pagina di catalogo con i product_pod dati e,
    opzionalmente, il link 'next' della paginazione."""
    next_li = f'<li class="next"><a href="{next_href}">next</a></li>' if next_href else ""
    return f"""
    <html><body>
        <section>
            <ol class="row">{pods}</ol>
            <ul class="pager">{next_li}</ul>
        </section>
    </body></html>
    """


@pytest.fixture
def product_pod_completo() -> str:
    return PRODUCT_POD_COMPLETO


@pytest.fixture
def product_pod_senza_prezzo() -> str:
    return PRODUCT_POD_SENZA_PREZZO


@pytest.fixture
def product_pod_senza_titolo() -> str:
    return PRODUCT_POD_SENZA_TITOLO


@pytest.fixture
def pagina_con_due_pod() -> str:
    """Pagina con due product_pod e un link alla pagina successiva."""
    return _pagina(PRODUCT_POD_COMPLETO + PRODUCT_POD_SENZA_PREZZO, "page-2.html")


@pytest.fixture
def pagina_finale() -> str:
    """Ultima pagina: un product_pod e nessun link 'next'."""
    return _pagina(PRODUCT_POD_COMPLETO, next_href=None)
