# DocuScan — Contribution d’Adam Biloul

**Correction manuelle interactive, évaluation expérimentale et validation finale**
EMSI · 5e année d’ingénierie informatique, IA et Big Data · 2026–2027

## Correction manuelle des quatre coins

Le détecteur de Kouchih Douae peut trouver un quadrilatère qui englobe la table
ou manquer la feuille. J’ai intégré un éditeur qui permet de corriger le cadre
dans Streamlit. Les points validés passent par la même fonction
[`process_document()`](src/pipeline.py) que les points automatiques, avec
l’homographie et les filtres développés par [Sofia Hazime](README_SOFIA.md).

1. Dans **Scanner**, importer [la photo d’exemple](data/samples/document_sofia.jpg)
   et choisir **Numériser le document**, puis **Ajuster les coins**.
2. Déplacer les poignées sur les sommets du papier. Les flèches déplacent le point
   actif d’un pixel et **Maj + flèche** de dix pixels.
3. Vérifier l’aperçu, puis choisir **Appliquer**. **Réinitialiser** restaure le cadre
   de départ et **Annuler** conserve le dernier scan validé.

En cas d’échec de la détection, l’éditeur s’ouvre avec un cadre à 5 % des bords.
Le bouton **Placer les coins manuellement** permet aussi de démarrer sans détection.

La loupe ×3 et l’aperçu en direct facilitent le placement. Après validation,
la vue **Auto / Manuel** compare les deux rendus. **Exporter les mesures CSV**
enregistre la dernière durée et les coordonnées. Voir le [protocole de mesure](docs/manual_correction.md#mesurer-une-correction).

## Organisation des fichiers

| Fichiers | Contribution |
|---|---|
| [manual_correction.py](src/manual_correction.py) | Initialisation des sommets et contrôle des coordonnées et de la convexité avant le tri des points. |
| [corner_editor.js](src/corner_editor.js) et [corner_editor.py](src/corner_editor.py) | Loupe ×3, déplacement des poignées et chronométrage. |
| [live_preview.js](src/live_preview.js) | Redressement provisoire dans le navigateur pendant le déplacement. |
| [comparison.py](src/comparison.py) et [comparison_view.py](src/comparison_view.py) | Comparaison des scans, recherche de la référence par empreinte et export CSV. |
| [app.py](app.py) et [export.py](src/export.py) | Intégration de l’éditeur, gestion du changement de photo et isolation du code d’export existant pour le tester. |
| [prepare_evaluation.py](src/prepare_evaluation.py) | Préparation du corpus et vérification des empreintes des images. |
| [evaluation.py](src/evaluation.py) et [evaluation_plots.py](src/evaluation_plots.py) | Calcul des métriques, comparaison des cadrages, exports CSV et graphiques. |
| [04_evaluation.ipynb](notebooks/04_evaluation.ipynb) | Ajout de la section 18 au notebook existant pour consulter ou reproduire l’étude indépendante. |

## Évaluation expérimentale

Le corpus réunit **48 photos de 12 documents** du lot de test DocScanner
et **9 photos sans document** de scikit-image. Les quatre vues de chaque
document sont corrélées. Le [protocole](docs/evaluation.md) détaille les
conditions de prise de vue, les sources et les licences, dont la licence
CC BY-NC 4.0 des photos et annotations DocScanner.

| Indicateur | Résultat archivé |
|---|---:|
| Présence du document | 46 vrais positifs, 7 vrais négatifs, 2 faux positifs, 2 faux négatifs |
| Précision, rappel et F1 | 95,83 % chacun |
| IoU moyenne sur les 46 documents détectés | 0,7387 |
| IoU moyenne sur les 48 documents, avec zéro pour les deux absences | 0,7079 |
| Cadrage avec une IoU ≥ 0,85 | 24/48 (50 %) |
| Redressement géométrique réussi | 18/48 (37,50 %) |
| Durée moyenne du traitement couleur sur 57 photos, hors lecture et affichage | 28,93 ms |

**Pourquoi 46 détections et seulement 18 redressements réussis ?** Tout contour
à quatre sommets compte comme une prédiction de présence. Pour valider la
géométrie, le scan doit être produit, son intersection sur union (IoU) avec la
référence doit atteindre 0,85 et l’erreur maximale de reprojection des coins
doit rester inférieure ou égale à 5 % de la diagonale de sortie.

Sur les 12 vues difficiles S4, le pointage visuel assisté par IA a donné
12 scans conformes contre 6 en automatique. Un essai distinct a rejoué les
annotations humaines du fournisseur sur les 48 vues positives. Ces expériences
ne mesurent ni le temps de correction ni la réussite d’un utilisateur réel.

[Résultats par image](results/independent/images.csv) · [Métriques](results/independent/metrics.csv) · [Matrice de confusion](results/independent/detection.png) · [Comparaison S4](results/independent/comparison.png)

## Tests et validation

J’ai ajouté **44 tests** aux 88 tests existants. La suite complète compte
**132 tests réussis** sous macOS avec Python 3.11.

| Domaine | Tests ajoutés |
|---|---:|
| [Géométrie et correction manuelle](tests/test_manual_correction.py) | 14 |
| [Parcours Streamlit](tests/test_corner_editor.py) | 15 |
| [Comparaison et CSV](tests/test_comparison.py) | 5 |
| [Calcul des métriques](tests/test_evaluation.py) | 4 |
| [Formats, couleurs et dimensions des exports](tests/test_export.py) | 6 |

Dans Chrome, les neuf combinaisons de rendu et de format ont été téléchargées
et rouvertes. La capture a été vérifiée avec une caméra simulée. La caméra
physique et les gestes tactiles restent à tester.

## Reproduire les vérifications

Après l’[installation](README.md#installation), exécuter ces commandes depuis
la racine du dépôt avec l’environnement virtuel actif.

```bash
python -m pytest tests/ -q
python -m streamlit run app.py
```

Dans un second terminal avec le même environnement, les commandes suivantes
téléchargent les photos dans `data/evaluation/`, puis régénèrent les CSV et
les graphiques de `results/independent/`. Les durées mesurées peuvent varier.

```bash
python -m src.prepare_evaluation
python -m src.evaluation
python -m src.evaluation_plots
```

Pour la démonstration, utiliser `D02_S3.jpg` pour reprendre un contour qui
englobe la table, puis `D38_S3.jpg` pour montrer le placement des coins après
un échec de détection.

## Documentation et historique GitHub

- [Fonctionnement de l’éditeur et validation finale](docs/manual_correction.md)
- [Guide utilisateur](docs/user_guide.md)
- [Pull Request nº 4 et ses huit commits](https://github.com/Douae48/DocuScan/pull/4/commits) sur la branche `feature/evaluation-manual-correction`
