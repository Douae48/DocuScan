"""Éditeur Streamlit des quatre sommets du document."""

import base64
from pathlib import Path

import cv2
import streamlit as st

from src.manual_correction import initial_corners, validate_corners
from src.pipeline import process_document

_editor = st.components.v2.component(
    "docuscan_corners",
    html="""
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
    </div>
    """,
    css="""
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
    js=Path(__file__).with_suffix(".js").read_text(encoding="utf-8"),
)


def start_edit(image, key, detected=None):
    st.session_state.editor = {
        "key": key, "initial": initial_corners(image, detected).tolist(),
        "revision": 0,
    }


def edit_document(image, mode):
    """Garder le scan validé intact tant que l'utilisateur ajuste le cadre."""
    editor = st.session_state.editor
    height, width = image.shape[:2]
    # Seul l'affichage est réduit. L'homographie utilise la photo originale.
    scale = min(1, 1600 / max(height, width))
    photo = image
    if scale < 1:
        size = (max(1, round(width * scale)), max(1, round(height * scale)))
        photo = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
    _, encoded = cv2.imencode(".jpg", photo)
    data = {
        "photo": "data:image/jpeg;base64," + base64.b64encode(encoded).decode(),
        "width": width, "height": height,
        "points": editor.get("points", editor["initial"]),
    }
    st.markdown("**03 · Correction manuelle**")
    st.caption("Déplacez les poignées avec la loupe ×3. "
               "Au clavier, utilisez les flèches ou Maj + flèches pour avancer de 10 pixels.")
    selection = _editor(
        key=f"corners_{editor['key']}_{editor['revision']}",
        data=data, default={"points": data["points"]}, on_points_change=lambda: None,
    )
    editor["points"] = selection.points
    preview = None
    try:
        corners = validate_corners(image, selection.points)
        preview = process_document(image, corners, mode)
    except (ValueError, cv2.error):
        st.warning("Formez un quadrilatère sans côtés croisés, avec quatre coins distincts.")

    apply, reset, cancel = st.columns(3)
    if apply.button("Appliquer", type="primary", disabled=preview is None):
        return corners, preview
    if reset.button("Réinitialiser"):
        editor.pop("points", None)
        editor["revision"] += 1
        st.rerun()
    if cancel.button("Annuler"):
        st.session_state.pop("editor")
        st.rerun()
    if preview is not None:
        st.image(preview, channels="BGR" if preview.ndim == 3 else "RGB", caption="Aperçu du redressement", width="stretch")
    return None
