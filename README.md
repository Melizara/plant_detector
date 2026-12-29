# 🌱 Plant Detector

Diagnostic des maladies des plantes à partir de la photo d'une feuille. Le modèle reconnaît 14 plantes
(tomate, pomme de terre, maïs, vigne, pommier…) et 26 maladies, soit 38 classes du jeu PlantVillage. Pour
chaque diagnostic, il donne la maladie en français et des conseils d'entretien.

| Livrable | Où |
|---|---|
| Déploiement final | **https://huggingface.co/spaces/Melizara/plant-detector** (inférence dans le navigateur) |
| Endpoint API | [`main.py`](main.py) : `POST /predict`, `GET /health`, `/docs`, lancé avec Docker ou `uvicorn` ([voir plus bas](#api)) |
| Pipeline (capture) | [`docs/pipeline.png`](docs/pipeline.png) |
| Code de l'IA | [`plant_ai/`](plant_ai/) (prétraitement, inférence, diagnostic), [`scripts/evaluate.py`](scripts/evaluate.py) |

> **Pourquoi le Space est statique.** Le Space Docker (API + Gradio) ne démarre pas : Hugging Face répond
> « Quota exceeded for flavor cpu-basic, limit=0 », le compte n'a pas droit au CPU gratuit. La version en ligne
> fait donc tourner le même modèle `.tflite` dans le navigateur, sans serveur. Elle donne le même résultat que
> l'API sur les 4 photos d'exemple. L'API reste complète dans ce dépôt, et
> `MODE=docker bash scripts/deploy_space.sh` la remet sur le Space dès que le quota le permet.

## Pipeline

![Pipeline complet](docs/pipeline.png)

1. **Modèle** : MobileNetV2 (TensorFlow Hub, pré-entraîné sur ImageNet), puis deux couches denses entraînées
   sur PlantVillage, exporté en TensorFlow Lite (`assets/plant_disease_model.tflite`, 11,6 Mo). Le modèle a été
   **récupéré déjà entraîné** : ce dépôt ne contient pas le code d'entraînement.
2. **Prétraitement** ([`plant_ai/model.py`](plant_ai/model.py)) : orientation EXIF, RGB, 224×224, puis pixels
   divisés par 255. La première opération du modèle calcule `x * 2 - 1`, il attend donc des valeurs **entre 0 et 1**.
3. **Inférence** : LiteRT (`ai-edge-litert`, le successeur de `tf.lite`), soit quelques Mo au lieu des ~500 Mo
   de TensorFlow. On obtient 38 probabilités.
4. **Post-traitement** ([`plant_ai/knowledge.py`](plant_ai/knowledge.py)) : les classes les plus probables, le
   nom de la plante, la maladie, la catégorie et les conseils (soleil, sol, arrosage, traitement).
5. **Déploiement**, trois façons d'utiliser le même modèle :
   - **A. Space Hugging Face statique (lien final)** ([`space_static/`](space_static/)) : la page charge le
     `.tflite` et le fait tourner dans le navigateur (tfjs-tflite, WebAssembly). Prétraitement identique, réécrit
     en JavaScript ; les fiches viennent de `plant_data.json`, généré depuis `knowledge.py` par
     [`scripts/build_static.py`](scripts/build_static.py). La photo n'est envoyée à aucun serveur.
   - **B. API** : une seule application `uvicorn` sert FastAPI (`/predict`, `/health`, `/docs`) et l'interface
     Gradio (`/`), dans un conteneur Docker.
6. **Mobile** : l'app Flutter (`lib/`) embarque le même modèle et fait l'inférence sur le téléphone, sans réseau.

## Résultats

Mesuré par [`scripts/evaluate.py`](scripts/evaluate.py) sur 760 images PlantVillage (20 par classe), avec le
même code que l'API :

| Mesure | Score |
|---|---|
| Précision top-1 | **91,4 %** |
| Précision top-3 | 98,6 % |
| Classes les plus difficiles | tomate septoriose (11/20), alternariose et corynesporiose de la tomate (13/20) |

On ne sait pas si ces images ont servi à entraîner le modèle, puisqu'il a été récupéré déjà entraîné. Le
score peut donc être optimiste.

Correction du prétraitement : l'ancienne API envoyait les pixels entre 0 et 255, et l'app Flutter entre -1 et 1.
Sur 8 photos de test, l'ancienne API trouvait 1 bonne réponse, Flutter 4, la version actuelle 8.

Détail par classe : [`docs/evaluation.md`](docs/evaluation.md) · matrice de confusion : [`docs/confusion.csv`](docs/confusion.csv).

## API

L'API se lance en local (voir [Lancer en local](#lancer-en-local)), puis :

```bash
curl -F "file=@samples/tomate_mildiou.jpg" "http://localhost:7860/predict?top_k=3"
```

```json
{
  "prediction": "tomato late blight",
  "confidence": 0.925,
  "class_index": 30,
  "diagnostic": {
    "label": "tomato late blight", "plante": "Tomate", "categorie": "Alimentaire",
    "saine": false, "maladie": "Mildiou",
    "ensoleillement": "Plein soleil", "sol": "Sol bien drainé",
    "arrosage": "Arrosage modéré", "entretien": "Traitements antifongiques"
  },
  "top": [
    { "label": "tomato late blight", "plante": "Tomate", "saine": false, "maladie": "Mildiou", "confidence": 0.925 },
    { "label": "potato late blight", "plante": "Pomme de terre", "saine": false, "maladie": "Mildiou", "confidence": 0.0468 },
    { "label": "tomato early blight", "plante": "Tomate", "saine": false, "maladie": "Alternariose", "confidence": 0.0281 }
  ]
}
```

| Route | Rôle | Erreurs |
|---|---|---|
| `POST /predict` | diagnostic ; champ multipart `file`, paramètre `top_k` (1 à 10, 3 par défaut) | `400` fichier vide ou pas une image · `413` plus de 10 Mo · `422` champ manquant ou `top_k` invalide |
| `GET /health` | état du service : `{"status": "online", "classes": 38, "input_size": [224, 224]}` | — |
| `GET /docs` | documentation Swagger | — |
| `/` | interface Gradio | — |

En Python :

```python
import requests
r = requests.post("http://localhost:7860/predict", files={"file": open("feuille.jpg", "rb")})
print(r.json()["diagnostic"])
```

## Lancer en local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn main:app --port 7860          # http://localhost:7860 (interface) et /docs (API)
pytest                                # 15 tests
python scripts/evaluate.py            # évaluation sur PlantVillage
```

Ou avec Docker, comme sur Hugging Face :

```bash
docker build -t plant-detector .
docker run --rm -p 7860:7860 plant-detector
```

## Structure

```
plant_ai/            le cœur IA, partagé par l'API et l'interface
  model.py           prétraitement + inférence LiteRT
  knowledge.py       nom FR, maladie, catégorie, conseils pour les 38 classes
main.py              API FastAPI + montage de l'interface Gradio
app.py               interface Gradio (lancement seul possible : python app.py)
assets/              modèle .tflite et ses 38 libellés
scripts/evaluate.py  évaluation sur un échantillon PlantVillage
tests/               tests de l'API (pytest)
samples/             photos d'exemple (PlantVillage)
docs/                schéma du pipeline, résultats d'évaluation
space_static/        version en ligne : page web, inférence dans le navigateur (sdk: static)
space/README.md      configuration du Space en version Docker (sdk: docker)
scripts/             évaluation, génération de plant_data.json, déploiement du Space
Dockerfile           image du Space
lib/                 application mobile Flutter
```

## Limites

- Le modèle a appris sur PlantVillage : des feuilles seules, sur fond uni, en studio. Sur une photo prise au
  champ (plusieurs feuilles, fond chargé), il se trompe davantage.
- Il ne connaît que 38 classes. Une autre plante sera quand même rangée dans l'une d'elles : l'interface
  prévient quand la confiance est sous 50 %.
- Les conseils d'entretien sont indicatifs et ne remplacent pas l'avis d'un agronome.

## Crédits

Images d'exemple et d'évaluation : jeu PlantVillage (Hughes & Salathé, 2015,
[spMohanty/PlantVillage-Dataset](https://github.com/spMohanty/PlantVillage-Dataset)).
