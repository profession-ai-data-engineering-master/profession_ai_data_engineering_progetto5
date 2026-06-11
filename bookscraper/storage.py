"""Strutturazione dei dati e persistenza su CSV (pandas)."""

import logging

import pandas as pd

from .config import COLUMNS, OUTPUT_FILE_NAME

logger = logging.getLogger(__name__)


def inizializza_csv(output_file=OUTPUT_FILE_NAME):
    """
    Inizializza il CSV vuoto con le intestazioni predefinite.

    :param output_file: Percorso del file CSV da inizializzare.
    :type output_file: str
    :return: None
    :rtype: None
    """
    try:
        pd.DataFrame(columns=COLUMNS).to_csv(output_file, index=False)
        logger.info(
            msg=f"CSV inizializzato correttamente in '{output_file}'",
            extra={"columns": COLUMNS},
        )
    except Exception:
        logger.error("Errore durante l'inizializzazione del CSV", exc_info=True)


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
            logger.warning(msg="Lista di product_pods vuota o None, restituito DataFrame vuoto")
            return pd.DataFrame()

        product_pods_df = pd.DataFrame(product_pods_info)
        logger.info(
            msg="DataFrame generato correttamente",
            extra={
                "prodotti_in_df": product_pods_df.reset_index().to_dict(orient="records"),
                "prodotti_in_df_count": len(product_pods_df.index),
            },
        )
        return product_pods_df

    except Exception:
        logger.error("Errore durante la conversione dei product_pods in DataFrame", exc_info=True)
        return pd.DataFrame()


def salva_product_pods_df_to_csv(product_pods_df, output_file=OUTPUT_FILE_NAME):
    """
    Salva il DataFrame contenente informazioni sui prodotti accodandolo al CSV.

    :param product_pods_df: DataFrame con le informazioni da salvare.
    :type product_pods_df: pandas.DataFrame
    :param output_file: Percorso del file CSV su cui accodare i dati.
    :type output_file: str
    :return: None
    :rtype: None
    """
    try:
        if product_pods_df.empty:
            logger.warning(msg=f"Attenzione: Dataframe vuoto, nessun dato scritto in {output_file}")
            return
        product_pods_df.to_csv(output_file, mode="a", header=False, index=False)
        logger.info(
            msg=f"DataFrame trascritto in {output_file}",
            extra={"prodotti_inseriti": len(product_pods_df.index)},
        )
    except Exception:
        logger.error(f"Errore durante la scrittura del DataFrame in {output_file}", exc_info=True)
