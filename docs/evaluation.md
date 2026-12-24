# Évaluation indépendante de DocuScan

Depuis la racine avec le venv du projet, exécuter `python -m src.prepare_evaluation`.
Les photos restent dans `data/evaluation` hors Git. La préparation vérifie leur
décodage, leurs dimensions pour les documents et les empreintes SHA-256 du manifeste.

## Sources et conditions de réutilisation

- [DocScanner, équipe Prj2-DocScanner, Université nationale du Vietnam à Hanoï, 2026](https://huggingface.co/datasets/Prj2-DocScanner/DocScanner/tree/7144ca19d790b8778bfbf90e53bf2e9111ffeaa5/test).
  Les 48 JPEG du lot test sont inchangés. Les annotations manuelles sont
  converties de JSONL en CSV. Photos et annotations sous
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), usage non commercial avec attribution.
  Le manifeste conserve les URL. Maintenir ces mentions avec les données dérivées.
- [scikit-image 0.26, skimage.data](https://scikit-image.org/docs/0.26.x/api/skimage.data.html),
  neuf témoins sans document copiés du paquet. CC0 pour camera (Lav Varshney),
  coffee (Rachel Michetti), chelsea (Stefan van der Walt), grass (linolafett),
  gravel et brick (CC0Textures). Domaine public indiqué par la bibliothèque pour
  astronaut et hubble_deep_field (NASA) et rocket (SpaceX). Ces photos incluent
  des textures déjà recadrées ou converties en gris par la bibliothèque.

Le corpus provient de sources distinctes de SmartDoc et exclut l'exemple de Sofia.
Les 48 vues représentent 12 documents, soit trois manuscrits, trois reçus, trois
pages de livre et trois feuilles A4 imprimées. Les observations d'une même feuille
sont corrélées. Les neuf témoins sont moins représentatifs qu'un bureau vide
photographié avec le même téléphone.

Chaque document apparaît une fois par niveau du fournisseur. S1 correspond à
une vue proche, S2 à une perspective oblique, S3 à une prise de vue prévue
à distance, S4 à des conditions difficiles. Les niveaux regroupent plusieurs
facteurs. Par exemple, D35 à D38 en S3 montrent de grandes ombres et des pages
proches. Les reçus S4 sont sombres. On observe aussi des fonds en bois, unis,
tressés ou encombrés. On ne peut pas attribuer causalement un échec à un seul facteur.

## Protocole quantitatif

Lancer `python -m src.evaluation`. Les résultats vont dans `results/independent`,
séparément des exports de Sofia. Le détecteur et ses paramètres sont inchangés.

- Présence prédite si quatre coins sont retournés, même si le contour est faux.
  Lignes de la matrice = vérité, colonnes = prédiction. Précision = VP/(VP+FP),
  rappel ou taux de détection = VP/(VP+FN), F1 = 2VP/(2VP+FP+FN).
  Les sous-groupes d'une seule classe ne permettent pas d'estimer la précision
  sur un mélange de positifs et de négatifs. Une valeur indéfinie reste vide.
- IoU = aire d'intersection des quadrilatères convexes divisée par leur union.
  Deux moyennes sont fournies, sur les positifs détectés et sur tous les positifs
  avec zéro en cas d'absence de détection.
- La réussite technique signifie qu'une image a été produite. Pour la réussite
  géométrique, on exige en plus une IoU ≥ 0,85 (seuil de bonne détection du
  README) et une distance maximale des coins de référence reprojetés aux
  coins de sortie ≤ 5 % de la diagonale de sortie. Cette seconde tolérance
  est un choix expérimental pour limiter les coins coupés. On accepte les
  rotations par quart de tour. Ce critère ne mesure ni OCR ni lisibilité.
- Les temps en ms sont mesurés une fois par photo avec perf_counter en mode
  couleur, hors lecture, notation et interface. Pour les points fournis, le
  temps comprend validation et transformation, sans temps de saisie humaine.
  Les résultats temporels varient entre exécutions.

## Comparaison des coins

Les 48 annotations humaines du fournisseur sont rejouées par validate_corners
et process_document. Six annotations dépassent le cadre. La saisie simulée
est bornée à la photo (colonne clipped), la vérité géométrique reste intacte.
On ne calcule pas d'IoU entre une référence et elle-même.

Pour une comparaison distincte, les 12 vues S4 ont fait l'objet d'un pointage
visuel par l'assistant IA sur des miniatures sans tracé de référence, avant
le calcul des performances. Les huit coordonnées de chaque ligne de
`data/annotations/assisted.csv` sont en pixels dans la miniature Pillow
inscrite dans 248 × 255 px, origine en haut à gauche. Le script les reporte
dans le repère original puis utilise le même chemin que la correction manuelle.
Il ne s'agit pas d'une session utilisateur ni d'une mesure du temps humain.
Les sélections dérivent des photos DocScanner, sous la même licence CC BY-NC 4.0.

## Relecture et graphiques

Exécuter `python -m src.evaluation_plots` après les mesures ou ouvrir directement
la section 18 de `notebooks/04_evaluation.ipynb`. Le tableau de relecture
`data/annotations/visual_review.csv` consigne les observations de l'assistant
sur les 48 paires de miniatures couleur (146 × 320 px maximum). Il ne remplace
pas le vote humain interactif des sections de Sofia. Les deux sorties absentes
en mode automatique sont conservées. Les fichiers `images.csv`, `metrics.csv`,
`confusion.csv` et `comparison.csv` contiennent respectivement les observations
automatiques, les agrégats, la matrice et les essais appariés. Les proportions
sont exprimées entre 0 et 1. Les résultats de référence ont été produits sur
macOS arm64, Python 3.11.18 et OpenCV 5.1.0.
