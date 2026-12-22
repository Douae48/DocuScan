# DocuScan — Guide utilisateur

## Présentation

DocuScan est une application de numérisation automatique de documents utilisant des techniques classiques de vision par ordinateur.

## Lancement

Depuis le répertoire du projet, activer l'environnement virtuel :

```powershell
.\.venv\Scripts\Activate.ps1
```

Lancer l'application :

```powershell
python -m streamlit run app.py
```

## Utilisation

1. Accéder à l'espace Scanner.
2. Importer une photographie de document.
3. Sélectionner le mode de numérisation.
4. Lancer le traitement.
5. Vérifier le résultat.
6. Télécharger le document numérisé.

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

EMSI — Intelligence Artificielle et Data

2026-2027.Get-Item README_SOFIA.md, docs/correction_module.md, docs/user_guide.md, notebooks/04_evaluation.ipynb | Select-Object Name, Length