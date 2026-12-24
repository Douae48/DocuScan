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
    assert scanner.selectbox[0].value == "Auto / Manuel"
    assert {b.label for b in scanner.get("download_button")} == {
        "Exporter les mesures CSV", "Télécharger PNG", "Télécharger JPEG", "Télécharger PDF"
    }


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


def test_automatic_scan_filters_rotation_zoom_and_views(scanner):
    from pathlib import Path
    sample = Path(__file__).resolve().parents[1] / "data/samples/document_sofia.jpg"
    scanner.file_uploader[0].upload(sample.name, sample.read_bytes(), "image/jpeg").run()
    click(scanner, "Numériser le document")
    scan = scanner.session_state["scan"]
    assert not scan.get("manual")
    height, width = scan["results"]["color"].shape[:2]
    click(scanner, "Rotation ↷")
    assert scanner.metric[-1].value == f"{height} × {width}"
    for view in ("Résultat seul", "Original seul", "Avant / Après"):
        scanner.selectbox[0].select(view).run()
        assert not scanner.exception
    scanner.slider[0].set_value(200).run()
    assert scanner.metric[-1].value == f"{height} × {width}"
    click(scanner, "↶ Rotation")
    assert scanner.metric[-1].value == f"{width} × {height}"
    for label in ("Gris", "Noir & blanc", "Couleur"):
        scanner.radio[1].set_value(label).run()
        assert len(scanner.get("download_button")) == 3
    assert set(scanner.session_state["scan"]["results"]) == {"color", "binary", "grayscale"}


@pytest.mark.parametrize("content", [b"", b"invalid image"])
def test_bad_upload_clears_previous_scan(scanner, content):
    click(scanner, "Placer les coins manuellement")
    click(scanner, "Appliquer")
    scanner.file_uploader[0].upload("bad.jpg", content, "image/jpeg").run()
    assert not scanner.exception
    assert "illisible" in scanner.error[0].value
    assert "scan" not in scanner.session_state
    assert not scanner.get("download_button")


def test_remove_photo_discards_editor(scanner):
    click(scanner, "Placer les coins manuellement")
    scanner.file_uploader[0].clear().run()
    assert "editor" not in scanner.session_state
    assert not scanner.exception


def test_about_credits_all_members(scanner):
    scanner.button(key="nav_À propos").click().run()
    text = " ".join(item.value for item in scanner.markdown)
    for member in ("Kouchih Douae", "Sofia Hazime", "Adam Biloul"):
        assert member in text


@pytest.mark.parametrize("shape", [(120, 240, 3), (240, 120), (80, 80)])
def test_preview_preserves_aspect_and_original_resolution(shape):
    import base64
    from src.corner_editor import display_photo

    photo = np.zeros(shape, np.uint8)
    encoded = display_photo(photo, 120).split(",", 1)[1]
    preview = cv2.imdecode(np.frombuffer(base64.b64decode(encoded), np.uint8), 0)
    assert max(preview.shape) == min(120, max(shape[:2]))
    assert preview.shape[0] / preview.shape[1] == shape[0] / shape[1]
    assert photo.shape == shape


def test_timer_survives_reset_and_stops_on_apply(scanner, monkeypatch):
    from types import SimpleNamespace
    from src import corner_editor

    now = 100.0
    monkeypatch.setattr(corner_editor, "time", SimpleNamespace(monotonic=lambda: now))
    click(scanner, "Placer les coins manuellement")
    now += 4
    click(scanner, "Réinitialiser")
    now += 3.5
    click(scanner, "Appliquer")
    assert scanner.session_state["scan"]["seconds"] == 7.5
    now += 6
    click(scanner, "Ajuster les coins")
    now += 2
    click(scanner, "Annuler")
    assert scanner.session_state["scan"]["seconds"] == 7.5
    click(scanner, "Ajuster les coins")
    now += 1
    click(scanner, "Appliquer")
    assert scanner.session_state["scan"]["seconds"] == 1


@pytest.mark.parametrize("width,height", [(1920, 1080), (640, 480)])
def test_camera_requests_full_hd_and_reports_actual_size(scanner, width, height):
    scanner.radio[0].set_value("Caméra").run()
    camera = scanner.get("camera_input")[0]
    assert camera.resolution == "1080p"
    photo = np.full((height, width, 3), 160, np.uint8)
    camera.upload("capture.jpg", cv2.imencode(".jpg", photo)[1].tobytes()).run()
    assert not scanner.exception
    assert any(f"{width} × {height} px" in item.value for item in scanner.caption)
    assert any("Résolution faible" in item.value for item in scanner.info) == (height < 720)
    click(scanner, "Placer les coins manuellement")
    click(scanner, "Appliquer")
    assert scanner.metric[-2].value == f"{width} × {height}"
