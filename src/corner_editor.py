"""Éditeur Streamlit des quatre sommets du document."""

import base64
import time
from pathlib import Path

import cv2
import streamlit as st

from src.manual_correction import initial_corners, validate_corners
from src.pipeline import process_document

_editor = st.components.v2.component(
    "docuscan_corners",
    html="""
    <div class="pair">
    <div><strong>Original · 4 coins</strong><time aria-label="Durée de correction"></time>
    <div class="stage">
        <img alt="Photo à recadrer" draggable="false">
        <svg preserveAspectRatio="none" aria-hidden="true">
            <polygon vector-effect="non-scaling-stroke"/>
        </svg>
        <canvas class="lens" width="224" height="224" hidden aria-hidden="true"></canvas>
        <button aria-label="Coin 1">1</button>
        <button aria-label="Coin 2">2</button>
        <button aria-label="Coin 3">3</button>
        <button aria-label="Coin 4">4</button>
    </div></div>
    <div><strong>Aperçu du redressement</strong>
        <div class="result">
            <img alt="Document redressé">
            <canvas hidden></canvas>
            <span hidden>Vérifiez le contour</span>
        </div>
    </div>
    </div>
    """,
    css="""
    time {float:right; font-variant-numeric:tabular-nums; background:#ede6fa;
        padding:3px 8px; color:#583b95; border-radius:6px; font-weight:bold}
    .pair {display:grid; grid-template-columns:minmax(0, 1.2fr) minmax(0, 1fr);
        gap:12px; font:14px sans-serif; color:#40385a}
    @media (max-width:540px) {.pair {grid-template-columns:minmax(0,1fr)}}
    [hidden] {display:none!important}
    .result {display:grid; place-items:center; background:#f1eef8; border-radius:10px;
        margin:18px auto; min-height:120px; padding:8px}
    .result img, .result canvas {width:100%; max-height:48vh; object-fit:contain}
    .stage {position:relative; margin:18px auto; width:calc(100% - 36px); user-select:none}
    img {display:block; width:100%}
    svg {position:absolute; inset:0; width:100%; height:100%; pointer-events:none}
    polygon {stroke:#ac91ff; stroke-width:3; fill:#8064bc26}
    button {position:absolute; transform:translate(-50%,-50%); touch-action:none;
        width:32px; height:32px; border:2px solid white; border-radius:50%;
        color:white; background:#6947ac; box-shadow:0 1px 6px #25213e99;
        font:bold 14px sans-serif; cursor:grab}
    .lens {position:absolute; z-index:2; pointer-events:none; width:min(112px,42%);
        height:auto; border-radius:50%; border:3px solid white; background:#25213e;
        box-shadow:0 2px 12px #25213e80}
    button:active {cursor:grabbing}
    button:focus-visible {outline:3px solid #25213e; z-index:1}
    """,
    js=(Path(__file__).with_name("live_preview.js").read_text(encoding="utf-8")
        + "\n" + Path(__file__).with_suffix(".js").read_text(encoding="utf-8")),
)


def start_edit(image, key, detected=None):
    st.session_state.editor = {
        "key": key, "initial": initial_corners(image, detected).tolist(),
        "revision": 0, "started": time.monotonic(),
    }


def display_photo(image, limit):
    """Limiter le transfert au navigateur sans réduire le scan exporté."""
    height, width = image.shape[:2]
    scale = min(1, limit / max(height, width))
    if scale < 1:
        size = (max(1, round(width * scale)), max(1, round(height * scale)))
        image = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
    _, encoded = cv2.imencode(".jpg", image)
    return "data:image/jpeg;base64," + base64.b64encode(encoded).decode()


def stop_timer():
    """Horodater le clic avant le recalcul du rendu par Streamlit."""
    editor = st.session_state.editor
    editor["seconds"] = time.monotonic() - editor["started"]


def edit_document(image, mode):
    """Garder le scan validé intact tant que l'utilisateur ajuste le cadre."""
    editor = st.session_state.editor
    key = f"corners_{editor['key']}_{editor['revision']}"
    points = editor.get("points", editor["initial"])
    preview = None
    try:
        corners = validate_corners(image, points)
        preview = process_document(image, corners, mode)
    except (ValueError, cv2.error):
        st.warning("Formez un quadrilatère sans côtés croisés, avec quatre coins distincts.")

    def update_points():
        editor["points"] = st.session_state[key].points

    data = {
        "photo": display_photo(image, 1600), "points": points,
        "width": image.shape[1], "height": image.shape[0],
        "preview": display_photo(preview, 900) if preview is not None else None,
        "elapsed": time.monotonic() - editor["started"],
    }
    st.markdown("**03 · Correction manuelle**")
    st.caption("Loupe ×3 · Flèches pour affiner, Maj pour avancer de 10 pixels. "
               "Le filtre choisi s’applique au relâchement.")
    _editor(key=key, data=data, default={"points": points}, on_points_change=update_points)

    apply, reset, cancel = st.columns(3)
    if apply.button("Appliquer", type="primary", disabled=preview is None, on_click=stop_timer):
        return corners, preview, editor["seconds"]
    if reset.button("Réinitialiser"):
        editor.pop("points", None)
        editor["revision"] += 1
        st.rerun()
    if cancel.button("Annuler"):
        st.session_state.pop("editor")
        st.rerun()
    return None
