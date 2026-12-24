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
