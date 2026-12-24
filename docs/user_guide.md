# DocuScan — Guide utilisateur

## Présentation

DocuScan est une application de numérisation automatique de documents utilisant des techniques classiques de vision par ordinateur.

## Lancement

Depuis le répertoire du projet, activer l'environnement virtuel :

```powershell
.\.venv\Scripts\Activate.ps1
```

Sous macOS ou Linux, utiliser `source .venv/bin/activate` à la place de la commande PowerShell.

Lancer l’application avec la commande suivante.

```powershell
python -m streamlit run app.py
```

## Utilisation

1. Accéder à l'espace Scanner.
2. Importer une photographie JPEG ou PNG, ou sélectionner **Caméra** et autoriser la capture.
3. Sélectionner le mode de numérisation.
4. Lancer le traitement.
5. Vérifier le résultat.
6. Télécharger le document numérisé.

## Vérifier la qualité de la caméra

DocuScan demande une capture en 1080p, indépendamment de la taille de l’aperçu.
Les dimensions affichées après la prise de vue correspondent à la photo reçue.
Le navigateur et la caméra peuvent fournir une résolution inférieure.
Si le texte est flou, éclairer la feuille de face, la stabiliser et remplir le
cadre en gardant les quatre coins visibles. Pour les très petits caractères,
essayer une photo prise avec un téléphone puis importée via **Fichier**.

## Ajuster le cadre

Choisir **Ajuster les coins** après la détection ou **Placer les coins manuellement**
dès l’importation. Si le détecteur échoue, un cadre apparaît automatiquement.
Glisser chaque poignée sur un sommet du papier. Pour un réglage précis, sélectionner
la poignée avec Tab puis utiliser les flèches. Maj + flèche déplace le point de dix pixels.

Une loupe ×3 apparaît pendant le déplacement. Le cadrage en couleur suit
le geste, à droite de l’original ou en dessous sur un écran étroit.
Au relâchement, le rendu OpenCV remplace l’aperçu et applique le filtre choisi. Si les côtés se croisent, déplacer les
poignées jusqu’à retrouver un cadre convexe. **Réinitialiser** restaure le cadre
du début de l’édition. **Annuler** conserve le dernier scan validé. **Appliquer**
valide les nouvelles positions pour tous les rendus.

La rotation modifie le fichier téléchargé. Le zoom agrandit seulement l’aperçu.
**Nouveau document** efface le scan en cours et permet un autre import.

## Comparer et enregistrer les mesures

Après **Appliquer**, ouvrir la vue **Auto / Manuel**. Les deux scans utilisent
le même filtre et la même rotation. La durée correspond à la dernière édition,
de l’ouverture à la validation, pauses et réinitialisations comprises.

Pour essayer la comparaison, importer le fichier original `D02_S3.jpg` du corpus
d’évaluation. L’application reconnaît les photos annotées par leur contenu.
Une version recompressée ne sera pas reconnue. Pour les autres photos,
le recouvrement entre cadres mesure leur ressemblance, sans indiquer lequel
est le meilleur. Si la détection échoue, la colonne automatique l’indique.

Cliquer sur **Exporter les mesures CSV** avant de changer de document pour
conserver la mesure de cet essai. Les trois boutons PNG, JPEG et PDF
téléchargent toujours le scan validé.

## Modes disponibles

- Couleur : conservation des couleurs originales.
- Niveaux de gris : amélioration du contraste par CLAHE.
- Noir et blanc : seuillage adaptatif gaussien.

## Formats d'exportation

- PNG
- JPEG
- PDF image

## Recommandations

Pour obtenir un résultat optimal :

- Photographier le document dans son intégralité.
- Maintenir les quatre sommets visibles.
- Utiliser un éclairage suffisant.
- Éviter les ombres importantes.
- Privilégier un arrière-plan contrasté.

## Limites

Le système peut rencontrer des difficultés lorsque les contours sont masqués, que le document est froissé ou que certains sommets sont hors du cadre.

DocuScan ne réalise pas de reconnaissance optique de caractères (OCR).

## Auteurs

Sofia Hazime et Kouchih Douae

Complément sur la correction manuelle et validation par Adam Biloul

EMSI — Intelligence Artificielle et Data

2026-2027.
