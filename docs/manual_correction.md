# Correction manuelle et validation de DocuScan

**Adam Biloul · EMSI · 2026–2027**

## Pourquoi laisser l’utilisateur déplacer les coins ?

Un contour à quatre sommets peut délimiter la table ou une partie du texte.
Sur les 48 vues positives du [corpus indépendant](evaluation.md), le détecteur
a proposé 46 contours. Seuls 18 redressements ont respecté les deux seuils
géométriques du protocole. L’éditeur permet de remplacer ces coordonnées
tout en gardant la même transformation pour comparer les deux parcours.

## Du geste au pixel

1. Dans [app.py](../app.py), la photo est décodée par OpenCV. Une empreinte
   SHA-256 identifie le contenu. Un changement de fichier efface le scan,
   la rotation et les points en cours pour éviter de réutiliser un ancien cadre.
2. [initial_corners](../src/manual_correction.py) reprend les sommets ordonnés
   du scan existant. Sans détection, la marge initiale vaut 5 % de chaque côté.
3. [Le composant Streamlit](../src/corner_editor.py) réduit uniquement la photo
   d’affichage, à 1 600 pixels au maximum sur le grand côté. Le navigateur
   superpose un polygone SVG et quatre boutons accessibles par tabulation.
4. [Le code JavaScript](../src/corner_editor.js) lit la position du pointeur
   par rapport au rectangle réellement affiché. Pour une photo originale
   de largeur W et de hauteur H, il utilise les coordonnées suivantes.

```text
x = (clientX - gauche) / largeur_affichée × (W - 1)
y = (clientY - haut)   / hauteur_affichée × (H - 1)
```

Les valeurs sont bornées à la photo. Sur une image de 2 000 × 1 500 pixels,
le centre correspond à (999,5 ; 749,5). Les coordonnées restent flottantes
jusqu’à la transformation. Le polygone se déplace localement. Le relâchement
du pointeur ou d’une touche transmet les quatre positions à Python.

## Validation et transformation

`validate_corners` vérifie la forme (4, 2), les valeurs finies, les limites
et la convexité **avant réordonnancement**. Trier immédiatement les points
pourrait masquer des côtés croisés. Le module de Sofia vérifie aussi les
doublons et les dimensions minimales. En cas d’erreur, la validation est bloquée.

```python
from src.manual_correction import validate_corners
from src.pipeline import process_document

corners = validate_corners(image, points)
preview = process_document(image, corners, mode="color")
```

L’homographie associe les quatre sommets à un rectangle. OpenCV applique
la transformation à la photo en pleine résolution. Le mode gris ajoute
un renforcement local du contraste par CLAHE. Le mode binaire applique
ensuite un seuillage adaptatif. Une page courbée ou une ombre persistante
peut encore nuire au résultat.

## État de la session et export

| Action | Effet |
|---|---|
| Ouvrir l’éditeur | Conserver le scan validé dans `scan` et le brouillon dans `editor` |
| Réinitialiser | Restaurer les positions initiales en changeant la clé du composant |
| Annuler | Supprimer le brouillon et conserver le résultat validé |
| Appliquer | Remplacer les coins, invalider les anciens rendus et remettre la rotation à zéro |
| Changer de filtre | Réutiliser les coins et mémoriser le nouveau rendu |
| Retirer la photo | Abandonner le brouillon, les rendus et la rotation |

La rotation s’applique avant l’[export](../src/export.py). Le zoom utilise
une découpe temporaire pour l’écran. La conversion BGR vers RGB préserve
les couleurs dans Pillow. Le PDF embarque une image sur une page, sans OCR.

## Mesurer une correction

Pendant le déplacement, la loupe grossit la photo affichée trois fois. Le module
[live_preview.js](../src/live_preview.js) projette un rectangle sur les quatre
points avec une homographie inverse et échantillonne la photo en couleur.
Le grand côté de cet aperçu est limité à 400 pixels. Au relâchement, Python
recalcule le scan avec OpenCV à pleine résolution et applique le filtre choisi.
Seule une copie de ce rendu est réduite pour l’affichage.

Le serveur utilise une horloge monotone de l’ouverture de l’éditeur au clic sur
Appliquer. Le navigateur affiche les secondes sans solliciter Python à chaque
seconde. Le temps inclut les pauses, les réinitialisations et les échanges
avec le serveur. Annuler abandonne cette mesure. Une nouvelle édition
validée remplace la durée précédente.

La [comparaison](../src/comparison.py) relance le détecteur sur l’original,
même si l’utilisateur a choisi le placement direct. Les deux rendus utilisent
le même mode. L’empreinte SHA-256 identifie la photo dans le manifeste.
Pour un document annoté, la variation d’IoU est l’IoU manuelle moins l’IoU
automatique, chacune mesurée contre la référence. Une valeur négative indique
une dégradation du cadrage. Les seuils suivent le [protocole](evaluation.md).
La surface est rapportée au rectangle délimité par les pixels extrêmes.

Le CSV contient une ligne par téléchargement, avec les points d’origine,
la durée en secondes, les surfaces en pourcentage, le recouvrement et les
mesures disponibles. Une donnée absente reste vide. En cas d’échec automatique,
le score manuel reste calculable si la photo est annotée. Exporter chaque
essai avant de changer de photo. Aucun essai n’est ajouté aux résultats publiés.

## Validation du 24 décembre 2026

Sous macOS arm64 avec Python 3.11.18, exécuter `python -m pytest tests/ -q`
depuis la racine. Les 130 tests ont réussi. Les tests de l’interface utilisent
Streamlit AppTest. Ils vérifient les changements d’état côté Python.
Les gestes JavaScript ont été testés séparément dans Chrome.

| Essai pratique | Observation |
|---|---|
| Import de `data/samples/document_sofia.jpg` | Scan automatique de 917 × 1 364 pixels |
| Déplacement, remise à zéro, annulation | Le cadre se déplace et le résultat précédent reste disponible après annulation |
| Image uniforme et contour croisé | Ouverture du cadre de secours et blocage du bouton Appliquer sur contour invalide |
| Webcam simulée de Chrome | Capture, correction au clavier et validation réussies |
| Rotation horaire puis trois filtres et trois formats | Neuf téléchargements rouverts à 1 364 × 917 pixels, une page par PDF |

La caméra physique, les gestes sur téléphone et le temps de correction
d’un utilisateur réel restent à tester. Les [mesures expérimentales](evaluation.md)
distinguent les coordonnées humaines rejouées et les sélections assistées par IA.

## Démonstration en soutenance

Après avoir préparé le corpus, ouvrir `data/evaluation/D02_S3.jpg`.
Montrer le fond retenu par le détecteur, puis placer les sommets sur la feuille.
Comparer les deux cadrages. Sur `D38_S3.jpg`, montrer comment récupérer la
page après un échec de détection et expliquer pourquoi l’ombre demeure.
