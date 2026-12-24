"""Parcours Streamlit de correction, sans navigateur externe."""

import cv2
import numpy as np
import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def scanner():
    app = AppTest.from_file("../app.py").run()
    app.button(key="nav_Scanner").click().run()
    blank = np.full((101, 201, 3), 200, dtype=np.uint8)
    photo = cv2.imencode(".png", blank)[1].tobytes()
    app.file_uploader[0].upload("blank.png", photo, "image/png").run()
    assert not app.exception
    return app


def click(app, label):
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception


def test_failed_detection_opens_editor(scanner):
    click(scanner, "Numériser le document")
    assert scanner.session_state["editor"]["fallback"]
    click(scanner, "Appliquer")
    scan = scanner.session_state["scan"]
    assert scan["manual"]
    assert scan["results"]["color"].shape == (90, 180, 3)
    assert len(scanner.get("download_button")) == 3


def test_manual_reset_cancel_and_new_document(scanner):
    click(scanner, "Placer les coins manuellement")
    click(scanner, "Réinitialiser")
    assert scanner.session_state["editor"]["revision"] == 1
    click(scanner, "Appliquer")
    original = scanner.session_state["scan"]
    click(scanner, "Ajuster les coins")
    click(scanner, "Annuler")
    assert scanner.session_state["scan"] is original
    click(scanner, "Nouveau document")
    assert "scan" not in scanner.session_state
    assert "editor" not in scanner.session_state


@pytest.mark.parametrize("label, mode", [("Gris", "grayscale"), ("Noir & blanc", "binary")])
def test_single_channel_preview(scanner, label, mode):
    click(scanner, "Placer les coins manuellement")
    scanner.radio[1].set_value(label).run()
    assert not scanner.exception
    click(scanner, "Appliquer")
    assert scanner.session_state["scan"]["results"][mode].ndim == 2
