# DocuScan — Contribution de Sofia Hazime

## Responsabilités

Développement du module de correction de perspective, d'amélioration visuelle, d'intégration et de restitution des documents numérisés.

## Fonctionnalités développées

- Ordonnancement des sommets.
- Calcul des dimensions cibles.
- Homographie.
- Transformation projective.
- Conversion en niveaux de gris.
- Amélioration du contraste CLAHE.
- Seuillage adaptatif gaussien.
- Pipeline de numérisation.
- Interface Streamlit.
- Exportation des documents.
- Tests automatisés.
- Évaluation expérimentale.

## Organisation des fichiers

```text
src/
    transformation.py
    enhancement.py
    pipeline.py

tests/
    test_transformation.py
    test_enhancement.py
    test_pipeline.py

notebooks/
    02_correction.ipynb
    03_integration.ipynb
    04_evaluation.ipynb

docs/
    correction_module.md
    user_guide.md

.streamlit/
    config.toml

app.py
```

## Validation technique

- 9 tests de transformation.
- 9 tests d'amélioration.
- 8 tests du pipeline.
- 26 tests associés à cette contribution.
- 88 tests réussis pour l'ensemble du projet lors de la validation du 16 décembre 2026.

## Exécution des tests

```bash
python -m pytest tests/ -q
```

## Lancement de l'application

```bash
python -m streamlit run app.py
```

## Documentation

- Documentation technique : `docs/correction_module.md`
- Guide utilisateur : `docs/user_guide.md`
- Évaluation : `notebooks/04_evaluation.ipynb`

## Technologies

Python, OpenCV, NumPy, Pandas, Matplotlib, Streamlit, Pillow, Pytest et Git.

## Auteur

Sofia Hazime — EMSI, Intelligence Artificielle et Data.