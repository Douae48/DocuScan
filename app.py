"""DocuScan — interface Streamlit."""
import hashlib
import time
import cv2
import numpy as np
import streamlit as st
from src.export import pil, export
from src.comparison_view import show_comparison
from src.detection import detect_document_final
from src.transformation import order_points
from src.pipeline import process_document
from src.corner_editor import start_edit, edit_document

st.set_page_config(page_title='DocuScan | Studio', page_icon='📄', layout='wide')
st.markdown('''<style>
.stApp {background:#f9f8fc;color:#25213e} .block-container{max-width:1200px;padding:2rem 2.5rem 3rem} header[data-testid="stHeader"]{background:transparent} #MainMenu,footer{visibility:hidden}
h1,h2,h3{letter-spacing:-.045em;color:#25213e} p{line-height:1.65} .brand{font-size:27px;font-weight:850;letter-spacing:-1.6px;color:#25213e}.brand span{color:#8064bc}.eyebrow{font-size:11px;letter-spacing:2px;font-weight:750;color:#8064bc;text-transform:uppercase}.hero{padding:40px 0 12px}.hero h1{font-size:clamp(38px,5vw,70px);line-height:1.04;margin:18px 0;color:#25213e}.hero p{font-size:18px;color:#716b81;max-width:480px}.feature{background:white;border:1px solid #e9e5f0;border-radius:20px;padding:24px;min-height:165px;transition:transform .2s}.feature:hover{transform:translateY(-4px)}.feature b{display:block;font-size:18px;margin:12px 0 5px}.feature p{font-size:14px;color:#716b81;margin:0}.num{color:#8064bc;font-weight:750;font-size:12px;letter-spacing:2px}.section{margin:20px 0 8px}.section h2{font-size:34px;margin:6px 0}.section p{color:#716b81}.foot{color:#817b90;font-size:12px;text-align:center;padding:20px}.stButton button,.stDownloadButton button{border-radius:12px;font-weight:650;min-height:42px;transition:all .2s}.stButton button[kind="primary"]{background:#30254c;border-color:#30254c;color:white}.stButton button:hover,.stDownloadButton button:hover{border-color:#8064bc;color:#8064bc}.stButton button[kind="primary"]:hover{background:#62488f;color:white}.stFileUploader section{background:#f3effa;border:1px dashed #b7a5d5;border-radius:16px;padding:24px} [data-testid="stMetric"]{background:#f4f1fa;border-radius:12px;padding:12px} [data-testid="stMetricValue"]{font-size:22px} [data-testid="stVerticalBlockBorderWrapper"]{border-color:#e8e3ef;border-radius:20px;background:white} [data-testid="stImage"] img{border-radius:8px} hr{border-color:#e9e5f0} @media(max-width:640px){.block-container{padding:1.5rem 1rem}.hero{padding-top:10px}.feature{min-height:0}}
</style>''',unsafe_allow_html=True)

MODES={'Couleur':'color','Gris':'grayscale','Noir & blanc':'binary'}

def go(page):
    st.session_state['page']=page

def clear_scan():
    st.session_state.pop("scan", None)
    st.session_state.pop("editor", None)
    st.session_state.rotation = 0


def reset():
    clear_scan()
    st.session_state['upload_version']=st.session_state.get('upload_version',0)+1

def section(k,title,desc):
    st.markdown(f'<div class="section"><div class="eyebrow">{k}</div><h2>{title}</h2><p>{desc}</p></div>',unsafe_allow_html=True)

def feature(n,title,desc):
    st.markdown(f'<div class="feature"><span class="num">{n}</span><b>{title}</b><p>{desc}</p></div>',unsafe_allow_html=True)

# Navigation persistante
if 'page' not in st.session_state: st.session_state.page='Accueil'
if 'upload_version' not in st.session_state: st.session_state.upload_version=0
if 'rotation' not in st.session_state: st.session_state.rotation=0
nav=st.columns([2,1,1,1.3,1])
with nav[0]: st.markdown('<div class="brand">docu<span>Scan.</span></div>',unsafe_allow_html=True)
for col,name in zip(nav[1:],['Accueil','Scanner','Fonctionnement','À propos']):
    with col: st.button(name,key='nav_'+name,type='primary' if st.session_state.page==name else 'secondary',width='stretch',on_click=go,args=(name,))
st.divider()
page=st.session_state.page

if page=='Accueil':
    left,right=st.columns([1.1,1],gap='large')
    with left:
        st.markdown('<div class="hero"><div class="eyebrow">Studio de numérisation · Computer vision</div><h1>Du papier au<br>numérique.<br><span style="color:#8064bc">En un instant.</span></h1><p>Un document bien cadré, un texte plus lisible, un fichier prêt à partager. Redonnez vie à vos documents papier.</p></div>',unsafe_allow_html=True)
        st.button('Commencer à scanner  →',type='primary',on_click=go,args=('Scanner',))
        st.caption('Traitement local · Sans compte · Trois formats d’export')
    with right:
        st.markdown('''<svg viewBox="0 0 460 430" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-height:440px"><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#eee8fa"/><stop offset="1" stop-color="#d9cceb"/></linearGradient><filter id="shadow"><feDropShadow dx="0" dy="12" stdDeviation="13" flood-opacity=".17"/></filter><pattern id="lines" width="150" height="16" patternUnits="userSpaceOnUse"><rect width="128" height="3" rx="1.5" fill="#b4afbf"/></pattern></defs><rect x="8" y="8" width="444" height="414" rx="34" fill="url(#bg)"/><circle cx="355" cy="88" r="62" fill="#fff" opacity=".25"/><g transform="translate(132 190) rotate(-16)" filter="url(#shadow)"><rect x="-87" y="-118" width="174" height="236" rx="9" fill="#a8988e"/><rect x="-72" y="-102" width="144" height="204" fill="#fffdf8"/><rect x="-57" y="-83" width="85" height="9" rx="3" fill="#534c60"/><rect x="-57" y="-57" width="114" height="140" fill="url(#lines)"/><rect x="-74" y="-104" width="148" height="208" fill="none" stroke="#8064bc" stroke-width="3" stroke-dasharray="8 5"/></g><g transform="translate(305 238) rotate(8)" filter="url(#shadow)"><rect x="-85" y="-120" width="170" height="240" rx="7" fill="white"/><rect x="-65" y="-95" width="100" height="11" rx="3" fill="#30254c"/><rect x="-65" y="-65" width="130" height="160" fill="url(#lines)"/></g><circle cx="386" cy="353" r="27" fill="#30254c"/><path d="M373 353l9 9 17-19" fill="none" stroke="white" stroke-width="4" stroke-linecap="round"/><text x="28" y="390" font-size="12" font-family="sans-serif" fill="#67567e">PHOTO → DOCUMENT</text></svg>''',unsafe_allow_html=True)
        st.caption('Illustration du principe de numérisation')
    st.divider()
    for col,args in zip(st.columns(3),[('01 / CAPTURE','Détection automatique','Identifiez les contours du papier sans saisir les coordonnées.'),('02 / RESTAURATION','Une image plus nette','Redressement, contraste local et trois rendus adaptés.'),('03 / EXPORT','Prêt à partager','Enregistrez votre document en PNG, JPEG ou PDF.')]):
        with col: feature(*args)

elif page=='Scanner':
    section('Studio / 01','Votre espace de numérisation','Importez une photo, choisissez votre rendu et exportez le résultat.')
    control,workspace=st.columns([1,2.5],gap='large')
    with control:
        with st.container(border=True):
            st.markdown('**01 · Source**')
            source=st.radio('Source',['Fichier','Caméra'],horizontal=True,label_visibility='collapsed')
            version=st.session_state.upload_version
            if source == "Fichier":
                uploaded = st.file_uploader(
                    "Déposez votre image", type=["jpg", "jpeg", "png"], key=f"file_{version}"
                )
            else:
                # Sans résolution explicite, Streamlit limite la capture à la taille du widget.
                uploaded = st.camera_input(
                    "Prendre une photo", key=f"camera_{version}", resolution="1080p"
                )
            st.markdown('**02 · Rendu**')
            label=st.radio('Rendu',list(MODES),label_visibility='collapsed')
            mode=MODES[label]
            run=st.button('Numériser le document',type='primary',width='stretch',disabled=uploaded is None)
            st.button('Nouveau document',width='stretch',on_click=reset)
        st.caption('Conseil : gardez les quatre coins visibles et évitez les ombres fortes.')
    with workspace:
        if uploaded is None:
            clear_scan()
            with st.container(border=True):
                st.markdown('<div style="text-align:center;padding:95px 15px;color:#716b81"><div style="font-size:48px;color:#8064bc">▧</div><h3>Votre document apparaît ici</h3><p>Importez une photographie pour commencer.</p></div>',unsafe_allow_html=True)
        else:
            raw = uploaded.getvalue()
            key = hashlib.sha256(raw).hexdigest()
            if st.session_state.get("photo_key") != key:
                clear_scan()
                st.session_state.photo_key = key
            try:
                image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR) if raw else None
            except cv2.error:
                image = None
            if image is None:
                st.error("Image illisible. Essayez un fichier JPEG ou PNG.")
                st.stop()
            if min(image.shape[:2]) < 3:
                st.error("Image trop petite pour placer les coins.")
                st.stop()
            if source == "Caméra":
                height, width = image.shape[:2]
                st.caption(f"Capture caméra · {width} × {height} px")
                if height < 720:
                    st.info("Résolution faible. Pour les petits caractères, importez une photo "
                            "prise avec votre téléphone en choisissant « Fichier ».")
            saved = st.session_state.get("scan")
            if run:
                clear_scan()
                saved = None
                with st.spinner('Détection et correction du document…'):
                    try:
                        start=time.perf_counter(); corners=detect_document_final(image)
                        if corners is None: raise ValueError('Aucun document détecté. Vérifiez que les quatre coins sont visibles.')
                        result=process_document(image,corners,mode)
                        saved={'key':key,'corners':corners,'results':{mode:result},'detection_time':None,'times':{mode:time.perf_counter()-start}}
                        st.session_state.scan=saved
                    except (ValueError, cv2.error):
                        start_edit(image, key)
                        st.session_state.editor["fallback"] = True
            if "editor" not in st.session_state:
                if st.button("Ajuster les coins" if saved else "Placer les coins manuellement"):
                    start_edit(image, key, saved["corners"] if saved else None)
                    st.rerun()
            else:
                with st.container(border=True):
                    if st.session_state.editor.get("fallback"):
                        st.info("Numérisation automatique impossible. Placez les coins sur le document.")
                    correction = edit_document(image, mode)
                if correction is None:
                    st.stop()
                corners, result, seconds = correction
                st.session_state.scan = {
                    "key": key, "corners": corners, "manual": True, "seconds": seconds,
                    "results": {mode: result}, "times": {},
                }
                st.session_state.rotation = 0
                st.session_state.pop("editor")
                st.rerun()
            if saved and mode not in saved['results']:
                with st.spinner('Application du filtre…'):
                    try:
                        start=time.perf_counter(); saved['results'][mode]=process_document(image,saved['corners'],mode); saved['times'][mode]=time.perf_counter()-start
                    except (ValueError,cv2.error) as exc: st.error(str(exc))
            if not saved or mode not in saved['results']:
                with st.container(border=True): st.image(pil(image),caption='Document original',width='stretch')
            else:
                with st.container(border=True):
                    st.markdown('**03 · Aperçu du document**')
                    st.caption('Contour manuel · Résultat disponible' if saved.get('manual') else 'Contour détecté · Résultat disponible')
                    a,b,c=st.columns(3)
                    with a:
                        if st.button('↶ Rotation'): st.session_state.rotation=(st.session_state.rotation-1)%4
                    with b:
                        if st.button('Rotation ↷'): st.session_state.rotation=(st.session_state.rotation+1)%4
                    views = ["Avant / Après", "Résultat seul", "Original seul"]
                    if saved.get("manual"):
                        views.insert(0, "Auto / Manuel")
                    with c:
                        view = st.selectbox("Vue", views, label_visibility="collapsed",
                                            key="manual_view" if saved.get("manual") else "auto_view")
                    result=np.ascontiguousarray(np.rot90(saved['results'][mode],-st.session_state.rotation))
                    if view == "Auto / Manuel":
                        show_comparison(image, saved, mode, result, st.session_state.rotation)
                    else:
                        original = image.copy()
                        if view != "Résultat seul" and st.checkbox("Afficher les quatre coins", value=True):
                            pts = order_points(saved["corners"]).astype(np.int32)
                            cv2.polylines(original, [pts], True, (180, 100, 120), max(2, image.shape[1] // 350))
                            for x, y in pts:
                                cv2.circle(original, (int(x), int(y)), max(5, image.shape[1] // 200), (180, 100, 120), -1)
                        if view == "Avant / Après":
                            left, right = st.columns(2)
                            left.caption("ORIGINAL")
                            left.image(pil(original), width="stretch")
                            right.caption("SCAN FINAL")
                            right.image(pil(result), width="stretch")
                        else:
                            st.image(pil(result if view == "Résultat seul" else original), width="stretch")
                    zoom=st.slider('Zoom du résultat (%)',100,200,100,25)
                    if zoom>100:
                        h,w=result.shape[:2]; zh,zw=max(1,int(h*100/zoom)),max(1,int(w*100/zoom)); y,x=(h-zh)//2,(w-zw)//2
                        st.image(pil(result[y:y+zh,x:x+zw]),caption='Zoom centré — export inchangé',width='stretch')
                m1,m2,m3=st.columns(3)
                if saved.get("manual"):
                    m1.metric("Correction manuelle", f"{saved['seconds']:.1f} s")
                else:
                    m1.metric('Traitement',f"{saved['times'][mode]:.3f} s")
                m2.metric('Original',f'{image.shape[1]} × {image.shape[0]}')
                m3.metric('Scan final',f'{result.shape[1]} × {result.shape[0]}')
                if saved.get('manual'):
                    st.caption('Durée de la dernière édition, de l’ouverture à la validation, pauses comprises.')
                else:
                    st.caption('Premier rendu : détection + correction. Autres filtres : correction et amélioration avec coins mémorisés.')
                st.markdown('**04 · Exporter votre document**')
                for col,fmt,ext,mime in zip(st.columns(3),['PNG','JPEG','PDF'],['png','jpg','pdf'],['image/png','image/jpeg','application/pdf']):
                    with col: st.download_button(f'Télécharger {fmt}',export(result,fmt),f'docuscan.{ext}',mime,width='stretch')

elif page=='Fonctionnement':
    section('Technologie','De la capture au scan','Une chaîne de vision par ordinateur classique, sans entraînement de modèle.')
    for col,args in zip(st.columns(3),[('01','Détecter','Prétraitement, contours et estimation des quatre sommets.'),('02','Redresser','Ordonnancement des coins, homographie et transformation de perspective.'),('03','Améliorer','CLAHE pour le contraste et seuillage adaptatif pour le noir et blanc.')]):
        with col: feature(*args)
    st.caption("Si le cadre est incorrect, choisissez « Ajuster les coins ». En cas d’échec, placez les quatre poignées sur le papier puis validez l’aperçu.")
    st.info('Les documents dont les coins sont hors cadre peuvent être mal redressés. Le PDF exporté contient une image, sans OCR.')
else:
    section('À propos','Conçu pour le papier réel.','DocuScan est un projet académique de Computer Vision à l’EMSI.')
    a,b,c=st.columns(3)
    with a: feature('DÉTECTION','Kouchih Douae','Prétraitement et détection automatique des contours.')
    with b: feature('CORRECTION & STUDIO','Sofia Hazime','Transformation géométrique, amélioration visuelle et interface.')
    with c: feature('ÉVALUATION & VALIDATION','Adam Biloul','Correction manuelle des coins, évaluation expérimentale et validation finale.')
    st.markdown('**Technologies** · Python · OpenCV · NumPy · Streamlit · Pillow')
st.divider()
st.markdown('<div class="foot">docuScan. &nbsp; / &nbsp; Computer Vision Studio &nbsp; · &nbsp; EMSI 2026–2027</div>',unsafe_allow_html=True)
