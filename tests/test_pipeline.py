"""Test di integrazione della pipeline (rete mockata, CSV su file temporaneo)."""

import pandas as pd

from bookscraper import pipeline
from bookscraper.config import COLUMNS


def test_run_produce_un_csv_con_un_record_per_libro(
    monkeypatch, tmp_path, pagina_con_due_pod, pagina_finale
):
    # Niente rete: due pagine di catalogo già pronte.
    monkeypatch.setattr(
        pipeline, "estrai_sorgenti_pagine", lambda: iter([pagina_con_due_pod, pagina_finale])
    )
    # Evita di riconfigurare il logging globale durante il test.
    monkeypatch.setattr(pipeline, "configure_logging", lambda: None)

    out = tmp_path / "books.csv"
    pipeline.run(str(out))

    df = pd.read_csv(out)
    assert list(df.columns) == COLUMNS
    # 2 pod nella prima pagina + 1 nella seconda, tutti con titolo.
    assert len(df) == 3
    assert "A Light in the Attic" in df["titolo"].values
