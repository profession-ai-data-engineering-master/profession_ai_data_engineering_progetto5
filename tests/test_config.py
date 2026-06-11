"""Test della configurazione del logging."""

import logging

import pytest

from bookscraper import config


@pytest.fixture
def root_logger_pulito():
    """Salva e ripristina lo stato del root logger: configure_logging muta lo
    stato globale e non deve sporcare gli altri test."""
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    root.handlers.clear()
    try:
        yield root
    finally:
        root.handlers[:] = handlers
        root.setLevel(level)


def _handler_aggiunti(root, prima):
    """Handler presenti dopo configure_logging ma non prima (pytest aggancia i
    propri LogCaptureHandler al root: contiamo solo ciò che aggiunge il codice)."""
    return [h for h in root.handlers if h not in prima]


def test_default_aggiunge_solo_un_handler_a_console(root_logger_pulito, monkeypatch, tmp_path):
    monkeypatch.delenv("LOG_TO_FILE", raising=False)
    monkeypatch.chdir(tmp_path)

    prima = root_logger_pulito.handlers[:]
    config.configure_logging()
    aggiunti = _handler_aggiunti(root_logger_pulito, prima)

    assert len(aggiunti) == 1
    assert isinstance(aggiunti[0], logging.StreamHandler)
    assert not isinstance(aggiunti[0], logging.handlers.RotatingFileHandler)
    # Senza LOG_TO_FILE non deve creare la cartella dei log.
    assert not (tmp_path / config.LOG_DIR).exists()


def test_log_to_file_aggiunge_handler_su_file(root_logger_pulito, monkeypatch, tmp_path):
    monkeypatch.setenv("LOG_TO_FILE", "1")
    monkeypatch.chdir(tmp_path)

    prima = root_logger_pulito.handlers[:]
    config.configure_logging()
    aggiunti = _handler_aggiunti(root_logger_pulito, prima)

    assert any(isinstance(h, logging.handlers.RotatingFileHandler) for h in aggiunti)
    assert (tmp_path / config.LOG_DIR).exists()
