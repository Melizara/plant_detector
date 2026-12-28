# Évaluation du modèle

Échantillon : 760 images PlantVillage (20 par classe, graine 42), pipeline identique à l'API. Produit par `python scripts/evaluate.py`.

> Le modèle a été récupéré déjà entraîné : on ne sait pas si ces images faisaient partie de son jeu d'entraînement. Le score peut donc être optimiste.

- **Précision (top-1) : 91.4 %**
- Précision top-3 : 98.6 %

| Classe | Plante | État | Bonnes réponses | Confondue le plus souvent avec |
|---|---|---|---|---|
| `apple apple scab` | Pommier | Tavelure | 18/20 | cherry including sour powdery mildew (1) |
| `apple black rot` | Pommier | Pourriture noire | 19/20 | cherry including sour healthy (1) |
| `apple cedar apple rust` | Pommier | Rouille du genévrier et du pommier | 19/20 | tomato bacterial spot (1) |
| `apple healthy` | Pommier | saine | 20/20 | — |
| `blueberry healthy` | Myrtillier | saine | 20/20 | — |
| `cherry including sour powdery mildew` | Cerisier | Oïdium | 20/20 | — |
| `cherry including sour healthy` | Cerisier | saine | 19/20 | soybean healthy (1) |
| `corn maize cercospora leaf spot gray leaf spot` | Maïs | Cercosporiose (tache grise) | 17/20 | corn maize northern leaf blight (3) |
| `corn maize common rust` | Maïs | Rouille commune | 20/20 | — |
| `corn maize northern leaf blight` | Maïs | Helminthosporiose | 16/20 | corn maize cercospora leaf spot gray leaf spot (4) |
| `corn maize healthy` | Maïs | saine | 20/20 | — |
| `grape black rot` | Vigne | Black-rot | 20/20 | — |
| `grape esca black measles` | Vigne | Esca | 20/20 | — |
| `grape leaf blight isariopsis leaf spot` | Vigne | Brûlure des feuilles (Isariopsis) | 20/20 | — |
| `grape healthy` | Vigne | saine | 16/20 | apple black rot (1) |
| `orange haunglongbing citrus greening` | Oranger | Huanglongbing (verdissement des agrumes) | 20/20 | — |
| `peach bacterial spot` | Pêcher | Tache bactérienne | 19/20 | pepper bell bacterial spot (1) |
| `peach healthy` | Pêcher | saine | 19/20 | pepper bell healthy (1) |
| `pepper bell bacterial spot` | Poivron | Tache bactérienne | 17/20 | pepper bell healthy (3) |
| `pepper bell healthy` | Poivron | saine | 20/20 | — |
| `potato early blight` | Pomme de terre | Alternariose | 19/20 | potato late blight (1) |
| `potato late blight` | Pomme de terre | Mildiou | 19/20 | tomato spider mites two spotted spider mite (1) |
| `potato healthy` | Pomme de terre | saine | 15/20 | potato late blight (3) |
| `raspberry healthy` | Framboisier | saine | 20/20 | — |
| `soybean healthy` | Soja | saine | 19/20 | pepper bell healthy (1) |
| `squash powdery mildew` | Courge | Oïdium | 19/20 | apple apple scab (1) |
| `strawberry leaf scorch` | Fraisier | Brûlure des feuilles | 18/20 | apple apple scab (1) |
| `strawberry healthy` | Fraisier | saine | 20/20 | — |
| `tomato bacterial spot` | Tomate | Tache bactérienne | 19/20 | tomato tomato yellow leaf curl virus (1) |
| `tomato early blight` | Tomate | Alternariose | 13/20 | tomato leaf mold (2) |
| `tomato late blight` | Tomate | Mildiou | 19/20 | pepper bell bacterial spot (1) |
| `tomato leaf mold` | Tomate | Cladosporiose | 19/20 | tomato late blight (1) |
| `tomato septoria leaf spot` | Tomate | Septoriose | 11/20 | tomato leaf mold (3) |
| `tomato spider mites two spotted spider mite` | Tomate | Acariens (tétranyque à deux points) | 20/20 | — |
| `tomato target spot` | Tomate | Corynesporiose (tache cible) | 13/20 | tomato spider mites two spotted spider mite (4) |
| `tomato tomato yellow leaf curl virus` | Tomate | Virus de l'enroulement jaune (TYLCV) | 20/20 | — |
| `tomato tomato mosaic virus` | Tomate | Virus de la mosaïque de la tomate | 15/20 | tomato leaf mold (3) |
| `tomato healthy` | Tomate | saine | 18/20 | apple healthy (1) |
