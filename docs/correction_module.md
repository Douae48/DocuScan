# DocuScan — Correction de perspective et amélioration des documents

**Responsable du module :** Sofia Hazime  
**Projet :** DocuScan  
**Établissement :** EMSI  
**Spécialité :** Intelligence Artificielle et Data  
**Année universitaire :** 2026-2027

## 1. Présentation du module

Le module de correction de perspective constitue la deuxième partie du pipeline de numérisation DocuScan.

Son objectif est de transformer une photographie de document présentant des déformations géométriques en une image rectangulaire, redressée et lisible.

Le module exploite les quatre sommets fournis par le système de détection automatique et applique des transformations géométriques ainsi que des techniques d'amélioration d'image.

L'approche repose sur des méthodes classiques de vision par ordinateur, sans entraînement de modèle de Deep Learning.

## 2. Objectifs

- Ordonner les quatre sommets du document.
- Calculer les dimensions de l'image cible.
- Construire la matrice d'homographie.
- Corriger les déformations de perspective.
- Améliorer le contraste et la lisibilité.
- Proposer trois modes de numérisation.
- Intégrer les traitements dans une application interactive.
- Évaluer les performances du pipeline complet.

## 3. Architecture logicielle

| Fichier | Responsabilité |
|---|---|
| `src/transformation.py` | Correction géométrique |
| `src/enhancement.py` | Amélioration des images |
| `src/pipeline.py` | Orchestration des traitements |
| `app.py` | Interface utilisateur Streamlit |
| `.streamlit/config.toml` | Configuration visuelle |
| `tests/test_transformation.py` | Tests de transformation |
| `tests/test_enhancement.py` | Tests d'amélioration |
| `tests/test_pipeline.py` | Tests d'intégration du pipeline |
| `notebooks/02_correction.ipynb` | Expérimentation algorithmique |
| `notebooks/03_integration.ipynb` | Intégration avec la détection |
| `notebooks/04_evaluation.ipynb` | Évaluation expérimentale |

## 4. Pipeline de traitement

Le fonctionnement global du système repose sur les étapes suivantes :

1. Acquisition de l'image.
2. Détection automatique du document.
3. Extraction des quatre sommets.
4. Ordonnancement des sommets.
5. Calcul des dimensions cibles.
6. Construction de la matrice d'homographie.
7. Correction de perspective.
8. Amélioration visuelle selon le mode sélectionné.
9. Restitution et exportation du document.

## 5. Correction de perspective

### 5.1. Ordonnancement des sommets

La fonction `order_points()` organise les quatre sommets détectés selon un ordre cohérent :

- TL : Top Left.
- TR : Top Right.
- BR : Bottom Right.
- BL : Bottom Left.

L'algorithme utilise le centroïde des points et leur position angulaire pour établir un ordre cyclique.

Des vérifications permettent de détecter les coordonnées invalides, les points dupliqués et les quadrilatères non convexes.

L'orientation retenue repose sur une heuristique géométrique et ne garantit pas systématiquement l'orientation sémantique du texte.

### 5.2. Calcul des dimensions

La fonction `compute_dimensions()` calcule les distances euclidiennes entre les sommets.

La largeur cible correspond à la plus grande longueur entre les deux côtés horizontaux.

La hauteur cible correspond à la plus grande longueur entre les deux côtés verticaux.

Cette approche permet de déterminer les dimensions de l'image rectangulaire de destination.

### 5.3. Calcul de l'homographie

La fonction `compute_homography()` construit une matrice de transformation projective de dimension 3 × 3.

Cette matrice établit une correspondance entre les quatre sommets du document photographié et les quatre sommets du rectangle cible.

L'implémentation utilise la fonction OpenCV `cv2.getPerspectiveTransform()`.

### 5.4. Transformation projective

La fonction `correct_perspective()` applique la transformation à l'image originale à l'aide de `cv2.warpPerspective()`.

Le résultat est une représentation rectangulaire du document dans laquelle les principales déformations de perspective sont corrigées.

## 6. Amélioration visuelle

### 6.1. Conversion en niveaux de gris

La fonction `to_grayscale()` convertit une image couleur en une représentation monochrome.

Cette opération prépare l'image aux traitements d'amélioration du contraste et de binarisation.

### 6.2. CLAHE

La fonction `enhance_contrast()` applique la méthode Contrast Limited Adaptive Histogram Equalization.

Contrairement à une égalisation globale de l'histogramme, CLAHE améliore localement le contraste de différentes régions de l'image.

Les paramètres par défaut sont :

- Clip limit : 2.0.
- Tile grid size : 8 × 8.

### 6.3. Seuillage adaptatif

La fonction `adaptive_binarization()` transforme l'image en niveaux de gris en une image binaire.

Le seuil est calculé localement à partir du voisinage des pixels.

L'implémentation utilise un seuillage adaptatif gaussien.

Les paramètres par défaut sont :

- Block size : 31.
- Constante C : 10.
- Valeurs de sortie : 0 et 255.

## 7. Modes de numérisation

| Mode | Traitement |
|---|---|
| `color` | Correction de perspective avec conservation des couleurs |
| `grayscale` | Correction, conversion en niveaux de gris et CLAHE |
| `binary` | Correction, CLAHE et seuillage adaptatif |

## 8. Interface de programmation

### Correction géométrique

```python
from src.transformation import correct_perspective

corrected = correct_perspective(image, corners)
```

### Traitement avec sommets connus

```python
from src.pipeline import process_document

result = process_document(
    image,
    corners,
    mode="grayscale"
)
```

### Numérisation automatique

```python
from src.pipeline import scan_document

result = scan_document(
    image,
    mode="binary"
)
```

La fonction `scan_document()` assure l'intégration entre le module de détection et le module de correction.

## 9. Interface utilisateur

L'application DocuScan repose sur Streamlit.

Elle permet notamment :

- L'importation d'une photographie.
- La détection automatique du document.
- La prévisualisation du résultat.
- La sélection du mode de numérisation.
- La comparaison avant et après traitement.
- L'exportation du document en PNG, JPEG ou PDF.

Le PDF généré contient une représentation image du document numérisé et ne repose pas sur un système OCR.

## 10. Tests et validation

Le module est accompagné de tests automatisés utilisant Pytest.

| Catégorie | Tests réussis |
|---|---:|
| Transformation géométrique | 9 |
| Amélioration visuelle | 9 |
| Pipeline | 8 |
| Total du module | 26 |
| Total du projet | 88 |

Lors de la validation du 16 décembre 2026, les 88 tests du projet ont été exécutés avec succès en 1,23 seconde.

Commande de validation :

```bash
python -m pytest tests/ -q
```

Ces résultats valident les comportements couverts par les tests automatisés. Ils ne constituent pas une mesure de la précision globale du scanner sur des photographies réelles.

## 11. Évaluation expérimentale

Le notebook `04_evaluation.ipynb` est consacré à l'évaluation du pipeline complet.

Les indicateurs étudiés comprennent :

- Le taux de détection.
- Le taux de correction technique.
- Le taux de redressement visuellement satisfaisant.
- Le taux de fausses détections.
- Le temps moyen de traitement.
- La comparaison des modes de numérisation.
- L'analyse des cas d'échec.

Les conclusions quantitatives définitives nécessitent un jeu de données indépendant suffisamment représentatif.

## 12. Limites

Le système peut rencontrer des difficultés dans les situations suivantes :

- Documents partiellement hors du cadre.
- Sommets insuffisamment visibles.
- Arrière-plans complexes.
- Faible contraste entre le document et son environnement.
- Ombres importantes.
- Documents courbés ou froissés.
- Orientation ambiguë du document.

L'homographie repose sur l'hypothèse d'un document approximativement plan.

## 13. Perspectives d'amélioration

- Correction manuelle des sommets.
- Détection automatique de l'orientation du texte.
- Intégration d'un moteur OCR.
- Numérisation de plusieurs pages.
- Exportation de PDF multipages.
- Correction des ombres.
- Optimisation des performances.
- Évaluation sur un dataset plus diversifié.

## 14. Technologies utilisées

- Python 3.11.
- OpenCV.
- NumPy.
- Pandas.
- Matplotlib.
- Jupyter Notebook.
- Streamlit.
- Pillow.
- Pytest.
- Git et GitHub.

## 15. Conclusion

Le module de correction de perspective et d'amélioration visuelle constitue une composante essentielle de DocuScan.

L'association des transformations projectives et des techniques classiques de traitement d'image permet de construire un système de numérisation modulaire, exploitable localement et ne nécessitant pas de GPU.

L'intégration avec le module de détection permet d'obtenir un pipeline automatisé allant de l'acquisition de la photographie à la restitution du document numérique.
