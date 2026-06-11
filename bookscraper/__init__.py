"""bookscraper — pipeline di web scraping per books.toscrape.com.

Estrae titolo, valutazione, prezzo e disponibilità dei libri del catalogo e li
salva in un CSV. Eseguibile con `python -m bookscraper`.

Per non forzare l'import delle dipendenze pesanti (requests, pandas) a chi usa
solo il parsing, l'entry-point non è importato qui: usare
`from bookscraper.pipeline import run` o `python -m bookscraper`.
"""

__version__ = "0.1.0"
