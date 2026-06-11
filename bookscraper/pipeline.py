"""Orchestrazione della pipeline di scraping ed entry-point."""

import logging

from .config import OUTPUT_FILE_NAME, configure_logging
from .parsing import estrazione_product_pod_info, estrazione_product_pods_html
from .scraper import estrai_sorgenti_pagine
from .storage import (
    converti_product_pods_to_dataframe,
    inizializza_csv,
    salva_product_pods_df_to_csv,
)

logger = logging.getLogger(__name__)


def run(output_file=OUTPUT_FILE_NAME):
    """Esegue l'intera pipeline: naviga il catalogo, estrae i dati di ogni
    libro e li accoda al CSV, pagina per pagina.

    :param output_file: Percorso del CSV di output.
    :type output_file: str
    :return: None
    :rtype: None
    """
    configure_logging()
    logger.info("Avvio della pipeline di scraping")

    inizializza_csv(output_file)
    for sorgente in estrai_sorgenti_pagine():
        product_pods = list(estrazione_product_pods_html(sorgente))
        # estrazione_product_pod_info ritorna None per i pod privi di titolo:
        # vanno scartati, non scritti come righe vuote nel CSV.
        product_pods_info = [
            info for info in map(estrazione_product_pod_info, product_pods) if info is not None
        ]
        product_pods_df = converti_product_pods_to_dataframe(product_pods_info)
        salva_product_pods_df_to_csv(product_pods_df, output_file)

    logger.info("Pipeline completata")


def main():
    """Entry-point da riga di comando."""
    run()


if __name__ == "__main__":
    main()
