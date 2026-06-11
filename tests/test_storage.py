"""Test della strutturazione e persistenza su CSV."""

import pandas as pd

from bookscraper.config import COLUMNS
from bookscraper.storage import (
    converti_product_pods_to_dataframe,
    inizializza_csv,
    salva_product_pods_df_to_csv,
)

RECORD = [
    {"titolo": "A", "valutazione_in_stelle": 3, "prezzo": 51.77, "disponibilita": True},
    {"titolo": "B", "valutazione_in_stelle": 5, "prezzo": 10.0, "disponibilita": False},
]


# --- inizializza_csv -------------------------------------------------------


def test_inizializza_csv_scrive_solo_le_intestazioni(tmp_path):
    out = tmp_path / "books.csv"
    inizializza_csv(str(out))

    df = pd.read_csv(out)
    assert list(df.columns) == COLUMNS
    assert df.empty


# --- converti_product_pods_to_dataframe ------------------------------------


def test_conversione_lista_dict_in_dataframe():
    df = converti_product_pods_to_dataframe(RECORD)
    assert len(df) == 2
    assert list(df.columns) == COLUMNS


def test_conversione_lista_vuota_ritorna_dataframe_vuoto():
    df = converti_product_pods_to_dataframe([])
    assert isinstance(df, pd.DataFrame)
    assert df.empty


# --- salva_product_pods_df_to_csv ------------------------------------------


def test_append_accoda_le_righe_senza_riscrivere_header(tmp_path):
    out = tmp_path / "books.csv"
    inizializza_csv(str(out))
    salva_product_pods_df_to_csv(converti_product_pods_to_dataframe(RECORD), str(out))

    df = pd.read_csv(out)
    assert list(df.columns) == COLUMNS
    assert len(df) == 2
    assert df.iloc[0]["titolo"] == "A"


def test_dataframe_vuoto_non_scrive_nulla(tmp_path):
    out = tmp_path / "books.csv"
    inizializza_csv(str(out))
    salva_product_pods_df_to_csv(pd.DataFrame(), str(out))

    # Resta solo l'header: nessuna riga dati aggiunta.
    assert pd.read_csv(out).empty


def test_due_append_consecutivi_accumulano(tmp_path):
    out = tmp_path / "books.csv"
    inizializza_csv(str(out))
    df = converti_product_pods_to_dataframe(RECORD)
    salva_product_pods_df_to_csv(df, str(out))
    salva_product_pods_df_to_csv(df, str(out))

    assert len(pd.read_csv(out)) == 4
