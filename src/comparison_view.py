"""Vue Streamlit des résultats appariés d'un même scan."""

import numpy as np
import streamlit as st

from src.comparison import compare, csv_record
from src.export import pil


def show_comparison(image, saved, mode, result, rotation):
    automatic, metrics = compare(image, saved, mode)
    left, right = st.columns(2)
    for col, label, prefix, scan in [
        (left, "Automatique", "auto", automatic),
        (right, "Manuel", "manual", result),
    ]:
        with col:
            st.markdown(f"**{label}**")
            if scan is None:
                st.info("Aucun scan automatique disponible pour cette photo.")
                continue
            if prefix == "auto":
                scan = np.rot90(scan, -rotation)
            st.image(pil(scan), width="stretch")
            area = metrics[f"{prefix}_area_pct"]
            st.caption(f"{scan.shape[1]} × {scan.shape[0]} px · {area:.1f} % de la photo")
            iou = metrics[f"{prefix}_iou"]
            if iou is not None:
                error = metrics[f"{prefix}_max_error_pct"]
                verdict = "Conforme" if metrics[f"{prefix}_success"] else "Hors seuil"
                st.markdown(f"**IoU {iou:.3f}** · {verdict}")
                st.caption(f"Erreur maximale des coins : {error:.2f} % de la diagonale.")

    if metrics["manual_iou"] is not None:
        if metrics["delta_iou"] is not None:
            st.markdown(f"**Variation de l’IoU après correction : {metrics['delta_iou']:+.3f}**")
        st.caption(f"Référence : {metrics['image']} · IoU ≥ 0,85 et erreur maximale ≤ 5 %. "
                   "Les coins sont évalués avant la rotation d’affichage.")
    elif metrics["image"]:
        st.info("Cette photo témoin est annotée sans document. Aucun contour de référence.")
    elif metrics["overlap_iou"] is not None:
        st.markdown(f"**Recouvrement des deux cadres : {metrics['overlap_iou']:.3f}**")
        st.caption("Sans annotation de référence, cette IoU indique l’accord entre les cadres. "
                   "Elle ne permet pas de dire lequel est le plus précis.")
    else:
        st.caption("Sans détection ni annotation de référence, aucune IoU n’est calculable.")
    st.download_button("Exporter les mesures CSV", csv_record(metrics),
                       file_name=f"comparaison_{saved['key'][:10]}.csv", mime="text/csv")
